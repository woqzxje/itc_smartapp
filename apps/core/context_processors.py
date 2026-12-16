from django.conf import settings


def site_info(request):
    return {
        "SITE_NAME": "ITC SmartApp",
        "SUPPORT_EMAIL": settings.SUPPORT_EMAIL,
    }

