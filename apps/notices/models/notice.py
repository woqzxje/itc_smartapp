from pathlib import Path
from uuid import uuid4
from django.db import models
from apps.core.models import TimeStampedModel
from ..validators import validate_max_size


def cover_path(instance, filename):
    ext = Path(filename).suffix.lower()
    return f"notices/{uuid4().hex}{ext}"


class Notice(TimeStampedModel):
    title = models.CharField("Tiêu đề", max_length=200)
    content = models.TextField("Nội dung")
    cover_image = models.ImageField(
        "Ảnh bìa",
        upload_to=cover_path,
        blank=True,
        validators=[validate_max_size],
    )
    is_published = models.BooleanField("Công khai", default=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Thông báo"
        verbose_name_plural = "Thông báo"

    def __str__(self):
        return self.title
