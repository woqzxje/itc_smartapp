from django.db import models


class Notice(models.Model):
    title = models.CharField("Tiêu đề", max_length=200)
    content = models.TextField("Nội dung")
    is_published = models.BooleanField("Công khai", default=True)
    created_at = models.DateTimeField("Ngày tạo", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Thông báo"
        verbose_name_plural = "Thông báo"

    def __str__(self):
        return self.title
