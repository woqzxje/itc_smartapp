from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render
from .models import Order


@login_required
def order_list(request):
    orders = Order.objects.for_display()
    if not request.user.is_staff:
        orders = orders.filter(user=request.user)
    page = Paginator(orders, 20).get_page(request.GET.get("page"))
    return render(request, "orders/list.html", {"page": page})
