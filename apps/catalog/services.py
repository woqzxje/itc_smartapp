from django.db.models import F, Q
from django.utils import timezone
from .models import Product


def search_products(keyword=None, category=None, min_price=None, max_price=None):
    filters = Q()
    if keyword:
        filters &= Q(name__icontains=keyword) | Q(note__icontains=keyword)
    if category:
        filters &= Q(category=category)
    if min_price not in ("", None):
        filters &= Q(price__gte=min_price)
    if max_price not in ("", None):
        filters &= Q(price__lte=max_price)
    return Product.objects.active().with_category().filter(filters)


def decrease_stock(product_id, qty):
    if type(qty) is not int or qty <= 0:
        raise ValueError("Số lượng phải là số nguyên dương.")
    changed = Product.objects.active().filter(pk=product_id, stock__gte=qty).update(
        stock=F("stock") - qty, updated_at=timezone.now()
    )
    if not changed:
        raise ValueError("Sản phẩm không còn bán hoặc không đủ hàng.")
