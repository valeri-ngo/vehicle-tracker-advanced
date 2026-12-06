from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from vehicles.models import Vehicle

from .models import VehicleDocument


class VehicleDocumentPermissionTests(TestCase):
    def test_free_user_cannot_customize_reminder_days(self):
        user = get_user_model().objects.create_user(
            username="test_user",
            password="test_pass_123",
        )
        user.groups.add(Group.objects.get(name="Free"))
        self.client.force_login(user)
        vehicle = Vehicle.objects.create(
            owner=user,
            brand="BMW",
            model="320d",
            year=2018,
            current_mileage=150_000,
        )
        url = reverse("documents:vehicle-document-create", kwargs={"pk": vehicle.pk})
        response = self.client.post(
            url,
            data={
                "document_type": "vehicle_insurance",
                "expires_on": timezone.localdate() + timedelta(days=60),
                "reminder_days_before": 30,
                "notifications_enabled": True,
                "notes": "Test document",
            },
        )
        self.assertEqual(response.status_code, 302)
        document = VehicleDocument.objects.get(vehicle=vehicle)
        self.assertEqual(document.reminder_days_before, 7)
        self.assertEqual(document.notes, "Test document")
        self.assertTrue(document.notifications_enabled)
