from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from vehicles.models import Vehicle


class VehicleAPIPermissionTests(APITestCase):
    def test_anonymous_user_cannot_access_api(self):
        url = reverse("api:vehicle-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_free_user_cannot_access_api(self):
        user = get_user_model().objects.create_user(
            username="free_user",
            password="test_pass_123",
        )
        free_group = Group.objects.get(name="Free")
        user.groups.add(free_group)
        self.client.force_authenticate(user=user)
        url = reverse("api:vehicle-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(
            response.data["detail"], "API access requires a VIP subscription."
        )

    def test_vip_user_can_access_own_vehicle(self):
        user = get_user_model().objects.create_user(
            username="vip_user",
            password="test_pass_123",
        )
        vip_group = Group.objects.get(name="VIP")
        user.groups.add(vip_group)
        self.client.force_authenticate(user=user)
        vehicle = Vehicle.objects.create(
            owner=user,
            brand="BMW",
            model="320d",
            year=2018,
            current_mileage=150_000,
        )
        url = reverse("api:vehicle-detail", kwargs={"pk": vehicle.pk})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], vehicle.pk)
        self.assertEqual(response.data["brand"], vehicle.brand)
        self.assertEqual(response.data["model"], vehicle.model)
        self.assertEqual(response.data["year"], vehicle.year)
        self.assertEqual(response.data["current_mileage"], vehicle.current_mileage)

    def test_vip_user_cannot_access_foreign_vehicle(self):
        user = get_user_model().objects.create_user(
            username="vip_user",
            password="test_pass_123",
        )
        other_user = get_user_model().objects.create_user(
            username="other_user",
            password="test_pass_123",
        )

        vip_group = Group.objects.get(name="VIP")
        user.groups.add(vip_group)
        self.client.force_authenticate(user=user)
        vehicle = Vehicle.objects.create(
            owner=other_user,
            brand="Audi",
            model="A6",
            year=2018,
            current_mileage=150_000,
        )
        url = reverse("api:vehicle-detail", kwargs={"pk": vehicle.pk})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
