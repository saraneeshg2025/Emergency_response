from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('', views.role_portal, name='role_portal'),
    path('login/', views.role_portal, name='login'),
    path('login/admin/', views.admin_login_view, name='admin_login'),
    path('login/responder/', views.responder_login_view, name='responder_login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Incidents
    path('incidents/',              views.incident_list,   name='incident_list'),
    path('incidents/new/',          views.incident_create, name='incident_create'),
    path('incidents/<int:pk>/',     views.incident_detail, name='incident_detail'),
    path('incidents/<int:pk>/edit/',views.incident_edit,   name='incident_edit'),
    path('incidents/<int:pk>/delete/', views.incident_delete, name='incident_delete'),

    # Alerts
    path('alerts/', views.alert_list, name='alert_list'),

    # Resources
    path('resources/',              views.resource_list,   name='resource_list'),
    path('resources/new/',          views.resource_create, name='resource_create'),
    path('resources/<int:pk>/edit/',views.resource_edit,   name='resource_edit'),
    path('resources/<int:pk>/delete/', views.resource_delete, name='resource_delete'),

    # Responders
    path('responders/', views.responder_list, name='responder_list'),

    # API
    path('api/incidents/', views.api_incidents, name='api_incidents'),
    path('api/stats/',     views.api_stats,     name='api_stats'),
]
