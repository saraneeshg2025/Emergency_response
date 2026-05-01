from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from .forms import (
    AlertForm,
    IncidentForm,
    IncidentStatusForm,
    IncidentUpdateForm,
    RegisterForm,
    ResourceForm,
)
from .models import Alert, DisasterIncident, IncidentUpdate, Responder, Resource


def broadcast(event_type: str, payload: dict):
    """Push a message to all WebSocket clients."""
    channel_layer = get_channel_layer()
    payload["type"] = event_type
    async_to_sync(channel_layer.group_send)("emergency_alerts", payload)


def is_admin_user(user):
    return user.is_staff or user.is_superuser


def role_portal(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "emergency_app/role_portal.html")


def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.first_name}! Account created.")
            return redirect("dashboard")
    else:
        form = RegisterForm()
    return render(request, "emergency_app/register.html", {"form": form})


def login_view(request, portal="responder"):
    if request.user.is_authenticated:
        return redirect("dashboard")

    portal_config = {
        "admin": {
            "title": "Admin Login",
            "subtitle": "For command center administrators",
            "icon": "fa-user-shield",
            "button_label": "Login as Admin",
            "alternate_label": "Responder Login",
            "alternate_url": "responder_login",
            "show_register": False,
        },
        "responder": {
            "title": "Responder Login",
            "subtitle": "For field officers and response teams",
            "icon": "fa-users",
            "button_label": "Login as Responder",
            "alternate_label": "Admin Login",
            "alternate_url": "admin_login",
            "show_register": True,
        },
    }
    config = portal_config[portal]

    if request.method == "POST":
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            user_is_admin = is_admin_user(user)

            if portal == "admin" and not user_is_admin:
                form.add_error(None, "This account is not allowed in the admin portal.")
            elif portal == "responder" and user_is_admin:
                form.add_error(None, "Admin accounts must use the admin login page.")
            else:
                login(request, user)
                return redirect("dashboard")
    else:
        form = AuthenticationForm()

    return render(
        request,
        "emergency_app/login.html",
        {
            "form": form,
            "portal": portal,
            "portal_title": config["title"],
            "portal_subtitle": config["subtitle"],
            "portal_icon": config["icon"],
            "button_label": config["button_label"],
            "alternate_label": config["alternate_label"],
            "alternate_url": config["alternate_url"],
            "show_register": config["show_register"],
        },
    )


def admin_login_view(request):
    return login_view(request, portal="admin")


def responder_login_view(request):
    return login_view(request, portal="responder")


def logout_view(request):
    logout(request)
    return redirect("role_portal")


@login_required
def dashboard(request):
    incidents = DisasterIncident.objects.all()
    active = incidents.filter(status__in=["reported", "active", "responding"])
    resolved = incidents.filter(status="resolved")
    recent_alerts = Alert.objects.select_related("incident").order_by("-created_at")[:10]
    resources = Resource.objects.all()

    stats = {
        "total_incidents": incidents.count(),
        "active_incidents": active.count(),
        "resolved_incidents": resolved.count(),
        "total_alerts": Alert.objects.count(),
        "available_resources": resources.filter(status="available").count(),
        "deployed_resources": resources.filter(status="deployed").count(),
        "by_type": list(
            incidents.values("disaster_type").annotate(count=Count("id")).order_by("-count")
        ),
        "by_severity": {
            "critical": incidents.filter(severity="critical").count(),
            "high": incidents.filter(severity="high").count(),
            "moderate": incidents.filter(severity="moderate").count(),
            "low": incidents.filter(severity="low").count(),
        },
    }

    return render(
        request,
        "emergency_app/dashboard.html",
        {
            "active_incidents": active[:5],
            "recent_alerts": recent_alerts,
            "stats": stats,
            "resources": resources[:6],
        },
    )


@login_required
def incident_list(request):
    q = request.GET.get("q", "")
    dtype = request.GET.get("type", "")
    severity = request.GET.get("severity", "")
    status = request.GET.get("status", "")

    incidents = DisasterIncident.objects.all()
    if q:
        incidents = incidents.filter(Q(title__icontains=q) | Q(location__icontains=q))
    if dtype:
        incidents = incidents.filter(disaster_type=dtype)
    if severity:
        incidents = incidents.filter(severity=severity)
    if status:
        incidents = incidents.filter(status=status)

    return render(
        request,
        "emergency_app/incident_list.html",
        {
            "incidents": incidents,
            "filters": {"q": q, "type": dtype, "severity": severity, "status": status},
            "disaster_types": DisasterIncident._meta.get_field("disaster_type").choices,
            "severity_levels": DisasterIncident._meta.get_field("severity").choices,
            "status_choices": DisasterIncident._meta.get_field("status").choices,
        },
    )


@login_required
def incident_create(request):
    if request.method == "POST":
        form = IncidentForm(request.POST)
        if form.is_valid():
            incident = form.save(commit=False)
            incident.reported_by = request.user
            incident.save()

            broadcast(
                "new_incident",
                {
                    "incident_id": incident.id,
                    "title": incident.title,
                    "disaster_type": incident.get_disaster_type_display(),
                    "severity": incident.severity,
                    "location": incident.location,
                    "timestamp": timezone.now().isoformat(),
                },
            )

            messages.success(request, f'Incident "{incident.title}" reported successfully.')
            return redirect("incident_detail", pk=incident.pk)
    else:
        form = IncidentForm()
    return render(request, "emergency_app/incident_form.html", {"form": form, "action": "Report"})


@login_required
def incident_detail(request, pk):
    incident = get_object_or_404(DisasterIncident, pk=pk)
    alerts = incident.alerts.order_by("-created_at")
    updates = incident.updates.order_by("-created_at")
    resources = incident.resources.all()
    update_form = IncidentUpdateForm()
    alert_form = AlertForm()
    status_form = IncidentStatusForm(instance=incident)

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "post_update":
            update_form = IncidentUpdateForm(request.POST)
            if update_form.is_valid():
                upd = update_form.save(commit=False)
                upd.incident = incident
                upd.posted_by = request.user
                upd.save()
                broadcast(
                    "incident_update",
                    {
                        "incident_id": incident.id,
                        "title": incident.title,
                        "status": incident.status,
                        "severity": incident.severity,
                        "message": upd.message,
                        "timestamp": timezone.now().isoformat(),
                    },
                )
                messages.success(request, "Update posted.")
                return redirect("incident_detail", pk=pk)

        elif action == "send_alert":
            alert_form = AlertForm(request.POST)
            if alert_form.is_valid():
                alert = alert_form.save(commit=False)
                alert.incident = incident
                alert.sent_by = request.user
                alert.save()
                broadcast(
                    "new_alert",
                    {
                        "alert_id": alert.id,
                        "alert_type": alert.get_alert_type_display(),
                        "message": alert.message,
                        "incident": incident.title,
                        "severity": incident.severity,
                        "location": incident.location,
                        "sent_by": request.user.get_full_name() or request.user.username,
                        "timestamp": timezone.now().isoformat(),
                    },
                )
                messages.success(request, "Alert broadcast successfully.")
                return redirect("incident_detail", pk=pk)

        elif action == "update_status":
            status_form = IncidentStatusForm(request.POST, instance=incident)
            if status_form.is_valid():
                status_form.save()
                broadcast(
                    "incident_update",
                    {
                        "incident_id": incident.id,
                        "title": incident.title,
                        "status": incident.status,
                        "severity": incident.severity,
                        "message": f"Status changed to {incident.get_status_display()}",
                        "timestamp": timezone.now().isoformat(),
                    },
                )
                messages.success(request, "Status updated.")
                return redirect("incident_detail", pk=pk)

    return render(
        request,
        "emergency_app/incident_detail.html",
        {
            "incident": incident,
            "alerts": alerts,
            "updates": updates,
            "resources": resources,
            "update_form": update_form,
            "alert_form": alert_form,
            "status_form": status_form,
        },
    )


@login_required
def incident_edit(request, pk):
    incident = get_object_or_404(DisasterIncident, pk=pk)
    if request.method == "POST":
        form = IncidentForm(request.POST, instance=incident)
        if form.is_valid():
            form.save()
            messages.success(request, "Incident updated.")
            return redirect("incident_detail", pk=pk)
    else:
        form = IncidentForm(instance=incident)
    return render(
        request,
        "emergency_app/incident_form.html",
        {"form": form, "action": "Edit", "incident": incident},
    )


@login_required
def incident_delete(request, pk):
    incident = get_object_or_404(DisasterIncident, pk=pk)
    if request.method == "POST":
        incident.delete()
        messages.success(request, "Incident deleted.")
        return redirect("incident_list")
    return render(request, "emergency_app/confirm_delete.html", {"object": incident, "type": "Incident"})


@login_required
def alert_list(request):
    alerts = Alert.objects.select_related("incident", "sent_by").order_by("-created_at")
    return render(request, "emergency_app/alert_list.html", {"alerts": alerts})


@login_required
def resource_list(request):
    resources = Resource.objects.all()
    return render(request, "emergency_app/resource_list.html", {"resources": resources})


@login_required
def resource_create(request):
    if request.method == "POST":
        form = ResourceForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Resource added.")
            return redirect("resource_list")
    else:
        form = ResourceForm()
    return render(request, "emergency_app/resource_form.html", {"form": form, "action": "Add"})


@login_required
def resource_edit(request, pk):
    resource = get_object_or_404(Resource, pk=pk)
    if request.method == "POST":
        form = ResourceForm(request.POST, instance=resource)
        if form.is_valid():
            form.save()
            messages.success(request, "Resource updated.")
            return redirect("resource_list")
    else:
        form = ResourceForm(instance=resource)
    return render(
        request,
        "emergency_app/resource_form.html",
        {"form": form, "action": "Edit", "resource": resource},
    )


@login_required
def resource_delete(request, pk):
    resource = get_object_or_404(Resource, pk=pk)
    if request.method == "POST":
        resource.delete()
        messages.success(request, "Resource removed.")
        return redirect("resource_list")
    return render(request, "emergency_app/confirm_delete.html", {"object": resource, "type": "Resource"})


@login_required
def responder_list(request):
    responders = Responder.objects.select_related("user").all()
    return render(request, "emergency_app/responder_list.html", {"responders": responders})


@login_required
def api_incidents(request):
    data = list(
        DisasterIncident.objects.values(
            "id",
            "title",
            "disaster_type",
            "severity",
            "status",
            "location",
            "latitude",
            "longitude",
            "affected_people",
            "created_at",
        )
    )
    return JsonResponse({"incidents": data})


@login_required
def api_stats(request):
    incidents = DisasterIncident.objects.all()
    return JsonResponse(
        {
            "total": incidents.count(),
            "active": incidents.filter(status__in=["reported", "active", "responding"]).count(),
            "resolved": incidents.filter(status="resolved").count(),
            "critical": incidents.filter(severity="critical").count(),
            "alerts": Alert.objects.count(),
        }
    )
