from django.db import models
from apps.core.models import TimeStampedModel


class Notice(TimeStampedModel):
    title = models.CharField("Tiêu đề", max_length=200)
    content = models.TextField("Nội dung")
    is_published = models.BooleanField("Công khai", default=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Thông báo"
        verbose_name_plural = "Thông báo"

    def __str__(self):
        return self.title
