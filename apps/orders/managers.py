from django.db import models
from django.db.models import F, Sum


class OrderQuerySet(models.QuerySet):
    def with_total(self):
        return self.annotate(total=Sum(F("items__quantity") * F("items__unit_price"), default=0))

    def for_display(self):
        from .models import OrderItem
        return self.select_related("user").prefetch_related(
            models.Prefetch("items", queryset=OrderItem.objects.select_related("product"))
        )
