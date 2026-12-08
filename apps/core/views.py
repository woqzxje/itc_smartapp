from django.shortcuts import render
from apps.notices.models import Notice


def home(request):
    latest_notices = Notice.objects.filter(is_published=True)[:3]
    return render(request, "core/home.html", {"latest_notices": latest_notices})
