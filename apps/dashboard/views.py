from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from apps.notices.services import get_public_notices


@login_required
def index(request):
    notices = get_public_notices(limit=5)
    return render(request, "dashboard/index.html", {"notices": notices})
