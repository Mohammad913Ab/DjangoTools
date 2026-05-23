# apps/core/plugins/redirects/__init__.py
"""
Redirect plugin for Django projects.

Provides URL redirect management with support for permanent (301) and
temporary (302) redirects, time-based activation, and full/relative URL matching.

Components:
    - Redirect: Model for storing redirect rules.
    - RedirectMiddleware: Middleware for intercepting and processing redirects.
    - RedirectAdmin: Admin class for managing redirects (manual registration required).

Setup:
    1. Add to INSTALLED_APPS in settings.py:
        INSTALLED_APPS = [
            ...
            'apps.core.plugins.redirects',
        ]

    2. Add to MIDDLEWARE in settings.py:
        MIDDLEWARE = [
            ...
            'apps.core.plugins.redirects.middleware.RedirectMiddleware',
        ]

    3. Register admin in your project's admin.py:
        from django.contrib import admin
        from apps.core.plugins.redirects.models import Redirect
        from apps.core.plugins.redirects.admin import RedirectAdmin

        admin.site.register(Redirect, RedirectAdmin)

    4. Run migrations:
        python manage.py makemigrations
        python manage.py migrate

Examples:
    Import the model directly:
        >>> from apps.core.plugins.redirects.models import Redirect

    Create a permanent redirect:
        >>> Redirect.objects.create(
        ...     old_path='/old-page/',
        ...     new_path='/new-page/',
        ...     redirect_type=Redirect.RedirectType.PERMANENT,
        ... )

    Create a cross-domain redirect:
        >>> Redirect.objects.create(
        ...     old_path='/shop/',
        ...     new_path='https://shop.example.com/',
        ...     redirect_type=Redirect.RedirectType.PERMANENT,
        ... )
"""

from .models import Redirect
from .admin import RedirectAdmin

__all__ = ["Redirect", "RedirectAdmin"]
