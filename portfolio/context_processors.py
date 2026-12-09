from django.conf import settings


def site_contact(request):
    """Make public contact details (email, LinkedIn) available in every template."""
    return {"site_contact": settings.SITE_CONTACT}
