from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AccountAuthenticationTests(TestCase):
    def test_registration_assigns_free_group(self):
        url = reverse("accounts:account-register")
        response = self.client.post(
            url,
            data={
                "username": "new_user",
                "email": "new_user@example.com",
                "phone_number": "",
                "password1": "StrongTestPass123!",
                "password2": "StrongTestPass123!",
            },
        )
        self.assertRedirects(response, reverse("accounts:account-login"))
        user = get_user_model().objects.get(
            username="new_user",
        )
        self.assertEqual(user.email, "new_user@example.com")
        self.assertTrue(user.check_password("StrongTestPass123!"))
        self.assertTrue(user.groups.filter(name="Free").exists())
        self.assertFalse(user.groups.filter(name="VIP").exists())
        self.assertFalse(user.is_superuser)

    def test_user_can_login(self):
        user = get_user_model().objects.create_user(
            username="test_user",
            email="test_user@example.com",
            password="StrongTestPass123!",
        )
        url = reverse("accounts:account-login")
        response = self.client.post(
            url,
            data={
                "username": "test_user",
                "password": "StrongTestPass123!",
            },
        )
        self.assertRedirects(response, reverse("accounts:account-dashboard"))
        self.assertEqual(self.client.session["_auth_user_id"], str(user.pk))

    def test_user_can_logout(self):
        user = get_user_model().objects.create_user(
            username="test_user",
            email="test_user@example.com",
            password="StrongTestPass123!",
        )
        self.client.force_login(user)
        url = reverse("accounts:account-logout")
        response = self.client.post(url)
        self.assertRedirects(response, reverse("accounts:account-login"))
        self.assertNotIn("_auth_user_id", self.client.session)
