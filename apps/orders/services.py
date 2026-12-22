from django.db import transaction
from apps.catalog.models import Product
from apps.catalog.services import decrease_stock
from .models import Coupon, Order, OrderItem


@transaction.atomic
def place_order(user, cart, coupon_code=None):
    if not cart:
        raise ValueError("Giỏ hàng trống.")
    coupon = None
    if coupon_code:
        coupon = Coupon.objects.select_for_update().filter(code=coupon_code, active=True).first()
        if not coupon:
            raise ValueError("Mã giảm giá không hợp lệ.")
    order = Order.objects.create(user=user, coupon=coupon, discount_percent=coupon.percent if coupon else 0)
    for pk, qty in sorted(cart.items()):
        product = Product.objects.active().select_for_update().filter(pk=pk).first()
        if not product:
            raise ValueError("Sản phẩm không còn bán.")
        decrease_stock(pk, qty)
        OrderItem.objects.create(order=order, product=product, quantity=qty, unit_price=product.price)
    return order
