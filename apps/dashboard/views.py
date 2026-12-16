from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone
from apps.notices.services import get_public_notices

User = get_user_model()


@login_required
def index(request):
    public_notices = get_public_notices()
    today = timezone.localdate()
    context = {
        "total_notices": public_notices.count(),
        "total_users": User.objects.count(),
        "today_notices": public_notices.filter(created_at__date=today).count(),
        "notices": public_notices[:5],
    }
    return render(request, "dashboard/index.html", context)
