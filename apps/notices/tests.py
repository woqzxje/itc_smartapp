from django.test import TestCase
from django.urls import reverse
from .models import Notice


class NoticeFlowTests(TestCase):
    def setUp(self):
        self.published = Notice.objects.create(
            title="Thông báo công khai",
            content="Nội dung thông báo công khai.",
            is_published=True,
        )
        self.hidden = Notice.objects.create(
            title="Thông báo ẩn",
            content="Nội dung nháp chưa công khai.",
            is_published=False,
        )

    def test_notice_list_shows_only_published(self):
        response = self.client.get(reverse("notices:list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.published.title)
        self.assertNotContains(response, self.hidden.title)

    def test_notice_detail_published_returns_200(self):
        response = self.client.get(reverse("notices:detail", kwargs={"pk": self.published.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.published.title)

    def test_notice_detail_hidden_returns_404(self):
        response = self.client.get(reverse("notices:detail", kwargs={"pk": self.hidden.pk}))
        self.assertEqual(response.status_code, 404)

    def test_notice_detail_missing_returns_404(self):
        response = self.client.get(reverse("notices:detail", kwargs={"pk": 999}))
        self.assertEqual(response.status_code, 404)
