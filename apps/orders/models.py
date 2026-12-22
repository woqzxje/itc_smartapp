from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from apps.core.models import TimeStampedModel
from .managers import OrderQuerySet


class Coupon(TimeStampedModel):
    code = models.CharField(max_length=30, unique=True)
    percent = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(100)])
    active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(percent__range=(1, 100)), name="valid_coupon_percent")
        ]

    def __str__(self):
        return self.code


class Order(TimeStampedModel):
    class Status(models.TextChoices):
        NEW = "new", "Mới"
        PAID = "paid", "Đã thanh toán"
        CANCELLED = "cancelled", "Đã hủy"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.NEW)
    products = models.ManyToManyField("catalog.Product", through="OrderItem", related_name="orders")
    coupon = models.ForeignKey(Coupon, null=True, blank=True, on_delete=models.PROTECT, related_name="orders")
    discount_percent = models.PositiveSmallIntegerField(default=0, editable=False)
    objects = OrderQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-pk"]
        indexes = [models.Index(fields=["status", "created_at"])]
        constraints = [
            models.CheckConstraint(condition=models.Q(discount_percent__lte=100), name="discount_lte_100")
        ]

    def __str__(self):
        return f"Đơn #{self.pk}"

    @property
    def payable(self):
        gross = self.total if hasattr(self, "total") else sum(i.subtotal for i in self.items.all())
        return gross * (100 - self.discount_percent) / 100


class OrderItem(TimeStampedModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey("catalog.Product", on_delete=models.PROTECT, related_name="order_items")
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=12, decimal_places=0, validators=[MinValueValidator(0)])

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(quantity__gt=0), name="quantity_gt_0"),
            models.CheckConstraint(condition=models.Q(unit_price__gte=0), name="unit_price_gte_0"),
            models.UniqueConstraint(fields=["order", "product"], name="unique_order_product"),
        ]

    @property
    def subtotal(self):
        return self.quantity * self.unit_price

    def __str__(self):
        return f"{self.product} × {self.quantity}"
