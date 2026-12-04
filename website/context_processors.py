from .models import SiteSettings, WebsitePhoto


def public_site_settings(request):
    try:
        settings = SiteSettings.objects.first()
    except Exception:
        # Site and Django admin should still load during initial migrations.
        settings = None
    from django.db import OperationalError, ProgrammingError
    try:
        photos = {photo.slot: photo for photo in WebsitePhoto.objects.exclude(image="")}
    except (OperationalError, ProgrammingError):
        photos = {}
    return {"site_options": settings, "site_photos": photos}
