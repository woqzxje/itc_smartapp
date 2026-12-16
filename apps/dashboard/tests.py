from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from apps.notices.models import Notice

User = get_user_model()


class DashboardTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="staff", password="Password@123")
        Notice.objects.create(title="Thông báo A", content="Nội dung A", is_published=True)

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard:index"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response.url)

    def test_dashboard_authenticated_shows_stats_and_notices(self):
        self.client.login(username="staff", password="Password@123")
        response = self.client.get(reverse("dashboard:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Thông báo A")
        self.assertContains(response, "dashboard/dashboard.css")
