"""
Management command to seed the database with sample disaster data.
Usage: python manage.py seed_data
"""

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from emergency_app.models import Alert, DisasterIncident, Responder, Resource


class Command(BaseCommand):
    help = "Seed database with sample emergency response data"

    def handle(self, *args, **kwargs):
        if not User.objects.filter(username="admin").exists():
            admin = User.objects.create_superuser("admin", "admin@ers.com", "admin123")
            admin.first_name = "Admin"
            admin.last_name = "User"
            admin.save()
            Responder.objects.create(user=admin, role="admin", department="NDRF HQ")
            self.stdout.write(self.style.SUCCESS("Superuser created: admin / admin123"))

        if not User.objects.filter(username="responder1").exists():
            responder = User.objects.create_user("responder1", "r1@ers.com", "pass1234")
            responder.first_name = "Ravi"
            responder.last_name = "Kumar"
            responder.save()
            Responder.objects.create(
                user=responder,
                role="field_officer",
                department="SDRF Tamil Nadu",
                phone="+91-9876543210",
            )
            self.stdout.write(self.style.SUCCESS("Responder created: responder1 / pass1234"))

        admin = User.objects.get(username="admin")

        incidents_data = [
            {
                "title": "Cauvery River Flash Flood",
                "disaster_type": "flood",
                "severity": "critical",
                "status": "active",
                "description": "Flash flooding in Cauvery delta region. Multiple villages submerged.",
                "location": "Thanjavur, Tamil Nadu",
                "latitude": 10.7870,
                "longitude": 79.1378,
                "affected_people": 5000,
            },
            {
                "title": "Nilgiris Forest Fire",
                "disaster_type": "fire",
                "severity": "high",
                "status": "responding",
                "description": "Wildfire spreading across 200 hectares in Nilgiris hills.",
                "location": "Ooty, Nilgiris, Tamil Nadu",
                "latitude": 11.4102,
                "longitude": 76.6950,
                "affected_people": 200,
            },
            {
                "title": "Cyclone Warning - Bay of Bengal",
                "disaster_type": "cyclone",
                "severity": "high",
                "status": "reported",
                "description": "Cyclonic storm forming. Coastal alert issued.",
                "location": "Chennai Coastal, Tamil Nadu",
                "latitude": 13.0827,
                "longitude": 80.2707,
                "affected_people": 15000,
            },
            {
                "title": "Earthquake - Coimbatore Region",
                "disaster_type": "earthquake",
                "severity": "moderate",
                "status": "contained",
                "description": "Magnitude 4.2 tremors. Minor structural damage reported.",
                "location": "Coimbatore, Tamil Nadu",
                "latitude": 11.0168,
                "longitude": 76.9558,
                "affected_people": 300,
            },
        ]

        for data in incidents_data:
            if not DisasterIncident.objects.filter(title=data["title"]).exists():
                incident = DisasterIncident.objects.create(reported_by=admin, **data)
                Alert.objects.create(
                    incident=incident,
                    alert_type="warning",
                    message=f"Alert: {incident.title} - Immediate action required in affected areas.",
                    target_area=incident.location,
                    sent_by=admin,
                )
                self.stdout.write(self.style.SUCCESS(f"Incident created: {incident.title}"))

        resources_data = [
            ("NDRF Team Alpha", "rescue_team", "deployed", 1, "Thanjavur"),
            ("Army Medical Unit", "medical", "deployed", 2, "Chennai"),
            ("Fire Brigade #7", "fire_brigade", "available", 3, "Ooty"),
            ("Relief Supplies", "supplies", "available", 500, "Madurai Depot"),
            ("Helicopter Unit", "vehicle", "standby", 2, "Chennai Airport"),
            ("Emergency Shelter", "shelter", "available", 10, "Thanjavur"),
        ]

        for name, resource_type, status, quantity, location in resources_data:
            if not Resource.objects.filter(name=name).exists():
                Resource.objects.create(
                    name=name,
                    resource_type=resource_type,
                    status=status,
                    quantity=quantity,
                    location=location,
                )
                self.stdout.write(self.style.SUCCESS(f"Resource created: {name}"))

        self.stdout.write(self.style.SUCCESS("\nDatabase seeded successfully."))
        self.stdout.write("Login: admin / admin123")
