from django.contrib import admin
from .models import Coupon, Order, OrderItem


class ItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    autocomplete_fields = ("product",)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "status", "created_at", "discount_percent")
    list_filter = ("status",)
    search_fields = ("user__username",)
    inlines = (ItemInline,)
    readonly_fields = ("discount_percent",)

    def save_model(self, request, obj, form, change):
        if "coupon" in form.changed_data:
            obj.discount_percent = obj.coupon.percent if obj.coupon else 0
        super().save_model(request, obj, form, change)


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("order", "product", "quantity", "unit_price")
    search_fields = ("product__name",)


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ("code", "percent", "active")
    search_fields = ("code",)
