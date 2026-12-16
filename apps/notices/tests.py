from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from apps.notices.models import Notice
from apps.notices.models.notice import cover_path
from apps.notices.validators import validate_max_size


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

    def test_cover_path_uses_uuid_and_preserves_extension(self):
        path = cover_path(self.published, "my-secret-photo.PNG")
        self.assertTrue(path.startswith("notices/"))
        self.assertTrue(path.endswith(".png"))
        self.assertNotIn("my-secret-photo", path)

    def test_validate_max_size_rejects_over_2mb(self):
        big_file = SimpleUploadedFile("big.jpg", b"x" * (2 * 1024 * 1024 + 1))
        with self.assertRaises(ValidationError):
            validate_max_size(big_file)
