from django.shortcuts import get_object_or_404, render
from django.views.generic import ListView
from apps.core.mixins import PageTitleMixin
from ..models import Notice
from ..services import get_public_notices


class NoticeListView(PageTitleMixin, ListView):
    model = Notice
    template_name = "notices/notice_list.html"
    context_object_name = "notices"
    page_title = "Danh sách thông báo"

    def get_queryset(self):
        return get_public_notices()


def notice_detail(request, pk):
    notice = get_object_or_404(Notice, pk=pk, is_published=True)
    return render(request, "notices/notice_detail.html", {"notice": notice})
