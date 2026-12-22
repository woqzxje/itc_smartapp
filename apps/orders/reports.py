"""Doanh thu chỉ tính đơn đã thanh toán. Đơn giá lấy từ dòng đơn hàng."""
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db.models import Avg, Case, Count, F, OuterRef, Subquery, Sum, Value, When
from django.db.models.functions import Coalesce, TruncMonth
from apps.catalog.models import Category, Product
from .models import Order, OrderItem


def paid_items():
    return OrderItem.objects.filter(order__status=Order.Status.PAID)


def amount(prefix=""):
    return F(prefix + "unit_price") * F(prefix + "quantity")


def category_counts():
    # SELECT category.id, COUNT(product.id) ... LEFT JOIN ... GROUP BY category.id
    return Category.objects.annotate(product_count=Count("products")).order_by("pk")


def category_revenue():
    # SELECT category_id, SUM(unit_price * quantity) ... GROUP BY category_id
    return paid_items().values("product__category_id", "product__category__name").annotate(
        revenue=Sum(amount())
    ).order_by("-revenue")


def top_customers():
    # SELECT user.id, SUM(...), (SELECT id ... ORDER BY created_at DESC LIMIT 1) ...
    latest = Order.objects.filter(user=OuterRef("pk")).order_by("-created_at", "-pk")
    return get_user_model().objects.filter(orders__status="paid").annotate(
        spent=Sum(amount("orders__items__")),
        last_order_id=Subquery(latest.values("pk")[:1]),
    ).order_by("-spent", "pk")[:5]


def stock_levels():
    # SELECT CASE WHEN stock=0 THEN ... WHEN stock<5 THEN ... ELSE ... END
    return Product.objects.annotate(level=Case(
        When(stock=0, then=Value("Hết")), When(stock__lt=5, then=Value("Sắp hết")),
        default=Value("Còn"),
    ))


def monthly_revenue():
    # SELECT date_trunc('month', created_at), COALESCE(SUM(...), 0) ... GROUP BY 1
    return paid_items().annotate(month=TruncMonth("order__created_at")).values("month").annotate(
        revenue=Coalesce(Sum(amount()), Decimal(0))
    ).order_by("month")


def best_sellers():
    # SELECT product_id, SUM(quantity) ... GROUP BY product_id ORDER BY 2 DESC LIMIT 10
    return paid_items().values("product_id", "product__name").annotate(
        sold=Sum("quantity")
    ).order_by("-sold", "product_id")[:10]


def average_ratings():
    # SELECT product.id, AVG(review.rating) ... LEFT JOIN ... GROUP BY product.id
    return Product.objects.annotate(avg_rating=Avg("reviews__rating"))


def discounted_revenue():
    # SELECT SUM(gross), SUM(gross * (100-discount_percent) * 0.01) ...
    net = amount() * (100 - F("order__discount_percent")) * Decimal("0.01")
    return paid_items().aggregate(gross=Sum(amount(), default=0), net=Sum(net, default=0))
