from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class RedirectsConfig(AppConfig):
    """
    Django app configuration for redirects module.

    Examples:
        This is automatically loaded when the app is added to INSTALLED_APPS.
    """

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.core.plugins.redirects"
    verbose_name = _("URL Redirects")
