from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


# ─── Disaster Types ────────────────────────────────────────────────────────────
DISASTER_TYPES = [
    ('flood',      '🌊 Flood'),
    ('earthquake', '🌍 Earthquake'),
    ('fire',       '🔥 Fire'),
    ('cyclone',    '🌀 Cyclone'),
    ('landslide',  '⛰️ Landslide'),
    ('tsunami',    '🌊 Tsunami'),
    ('drought',    '☀️ Drought'),
    ('other',      '⚠️ Other'),
]

SEVERITY_LEVELS = [
    ('low',      'Low'),
    ('moderate', 'Moderate'),
    ('high',     'High'),
    ('critical', 'Critical'),
]

STATUS_CHOICES = [
    ('reported',    'Reported'),
    ('active',      'Active'),
    ('responding',  'Responding'),
    ('contained',   'Contained'),
    ('resolved',    'Resolved'),
]

ALERT_TYPES = [
    ('warning',   'Warning'),
    ('evacuation','Evacuation'),
    ('update',    'Update'),
    ('all_clear', 'All Clear'),
]


class DisasterIncident(models.Model):
    """Core model — a reported disaster event."""
    title           = models.CharField(max_length=200)
    disaster_type   = models.CharField(max_length=20, choices=DISASTER_TYPES)
    severity        = models.CharField(max_length=20, choices=SEVERITY_LEVELS, default='moderate')
    status          = models.CharField(max_length=20, choices=STATUS_CHOICES, default='reported')
    description     = models.TextField()
    location        = models.CharField(max_length=300)
    latitude        = models.FloatField(null=True, blank=True)
    longitude       = models.FloatField(null=True, blank=True)
    affected_people = models.IntegerField(default=0)
    reported_by     = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='reported_incidents')
    assigned_to     = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_incidents')
    created_at      = models.DateTimeField(default=timezone.now)
    updated_at      = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.get_severity_display()}] {self.title} @ {self.location}"

    @property
    def severity_color(self):
        return {'low': 'success', 'moderate': 'warning', 'high': 'danger', 'critical': 'dark'}.get(self.severity, 'secondary')

    @property
    def status_color(self):
        return {'reported': 'info', 'active': 'danger', 'responding': 'warning', 'contained': 'primary', 'resolved': 'success'}.get(self.status, 'secondary')


class Alert(models.Model):
    """Real-time broadcast alert linked to an incident."""
    incident    = models.ForeignKey(DisasterIncident, on_delete=models.CASCADE, related_name='alerts')
    alert_type  = models.CharField(max_length=20, choices=ALERT_TYPES)
    message     = models.TextField()
    target_area = models.CharField(max_length=300)
    sent_by     = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    is_active   = models.BooleanField(default=True)
    created_at  = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_alert_type_display()} — {self.incident.title}"


class Resource(models.Model):
    """Emergency resource (teams, vehicles, supplies)."""
    RESOURCE_TYPES = [
        ('rescue_team',  '🚁 Rescue Team'),
        ('medical',      '🏥 Medical Unit'),
        ('fire_brigade', '🚒 Fire Brigade'),
        ('police',       '👮 Police'),
        ('supplies',     '📦 Supplies'),
        ('vehicle',      '🚐 Vehicle'),
        ('shelter',      '🏕️ Shelter'),
    ]
    STATUS = [
        ('available',  'Available'),
        ('deployed',   'Deployed'),
        ('standby',    'Stand-by'),
        ('unavailable','Unavailable'),
    ]

    name         = models.CharField(max_length=200)
    resource_type= models.CharField(max_length=20, choices=RESOURCE_TYPES)
    status       = models.CharField(max_length=20, choices=STATUS, default='available')
    quantity     = models.IntegerField(default=1)
    location     = models.CharField(max_length=300)
    contact      = models.CharField(max_length=100, blank=True)
    incident     = models.ForeignKey(DisasterIncident, on_delete=models.SET_NULL, null=True, blank=True, related_name='resources')
    created_at   = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.name} ({self.get_status_display()})"


class IncidentUpdate(models.Model):
    """Timeline updates posted on an incident."""
    incident   = models.ForeignKey(DisasterIncident, on_delete=models.CASCADE, related_name='updates')
    message    = models.TextField()
    posted_by  = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Update on {self.incident.title} at {self.created_at:%Y-%m-%d %H:%M}"


class Responder(models.Model):
    """Profile extension for emergency responders."""
    ROLES = [
        ('coordinator', 'Coordinator'),
        ('field_officer','Field Officer'),
        ('medic',       'Medic'),
        ('volunteer',   'Volunteer'),
        ('admin',       'Admin'),
    ]
    user         = models.OneToOneField(User, on_delete=models.CASCADE)
    role         = models.CharField(max_length=20, choices=ROLES, default='volunteer')
    phone        = models.CharField(max_length=20, blank=True)
    department   = models.CharField(max_length=100, blank=True)
    is_available = models.BooleanField(default=True)
    created_at   = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} — {self.get_role_display()}"
