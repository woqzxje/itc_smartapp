from .models import Notice


def get_public_notices(limit=None):
    qs = Notice.objects.filter(is_published=True)
    return qs[:limit] if limit else qs

