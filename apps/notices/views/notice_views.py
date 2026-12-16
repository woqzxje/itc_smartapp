import logging
from django.shortcuts import get_object_or_404, render
from ..models import Notice
from ..services import get_public_notices

logger = logging.getLogger(__name__)


def notice_list(request):
    notices = get_public_notices()
    logger.info("Đang tải %s thông báo công khai", notices.count())
    return render(request, "notices/notice_list.html", {"notices": notices})


def notice_detail(request, pk):
    notice = get_object_or_404(Notice, pk=pk, is_published=True)
    return render(request, "notices/notice_detail.html", {"notice": notice})
