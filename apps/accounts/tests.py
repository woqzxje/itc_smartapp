from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AccountsAuthTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="tester", password="Password@123")

    def test_login_page_returns_200(self):
        response = self.client.get(reverse("accounts:login"))
        self.assertEqual(response.status_code, 200)

    def test_login_and_logout_post(self):
        login_res = self.client.post(
            reverse("accounts:login"),
            {"username": "tester", "password": "Password@123"},
        )
        self.assertRedirects(login_res, reverse("dashboard:index"))
        logout_res = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(logout_res, reverse("core:home"))
