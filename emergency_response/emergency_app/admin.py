from django.contrib import admin
from .models import DisasterIncident, Alert, Resource, IncidentUpdate, Responder


@admin.register(DisasterIncident)
class DisasterIncidentAdmin(admin.ModelAdmin):
    list_display  = ['title', 'disaster_type', 'severity', 'status', 'location', 'created_at']
    list_filter   = ['disaster_type', 'severity', 'status']
    search_fields = ['title', 'location', 'description']
    ordering      = ['-created_at']


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ['incident', 'alert_type', 'target_area', 'is_active', 'created_at']
    list_filter  = ['alert_type', 'is_active']


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display  = ['name', 'resource_type', 'status', 'quantity', 'location']
    list_filter   = ['resource_type', 'status']


@admin.register(IncidentUpdate)
class IncidentUpdateAdmin(admin.ModelAdmin):
    list_display = ['incident', 'posted_by', 'created_at']


@admin.register(Responder)
class ResponderAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'department', 'phone', 'is_available']
    list_filter  = ['role', 'is_available']
