from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from ...constants import Color
from ...admin import colored_text, boolean_icon, badge
from .models import Redirect


class RedirectAdmin(admin.ModelAdmin):
    """
    Admin class for Redirect model. Not registered by default.

    Register manually in your project's admin.py:

    Examples:
        Register in your project:
            >>> from django.contrib import admin
            >>> from apps.core.plugins.redirects.models import Redirect
            >>> from apps.core.plugins.redirects.admin import RedirectAdmin
            >>> admin.site.register(Redirect, RedirectAdmin)
    """

    list_display = (
        "old_path",
        "new_path",
        "redirect_type_display",
        "status_display",
        "hit_count",
        "active_from",
        "active_to",
        "is_currently_active",
    )

    list_filter = (
        "status",
        "redirect_type",
        "created_at",
        # TODO: Add icontains at old_path and new_path fields
    )

    search_fields = ("old_path", "new_path")

    readonly_fields = ("hit_count", "created_at", "updated_at", "is_currently_active")

    fieldsets = (
        (
            _("Redirect Configuration"),
            {
                "fields": (
                    "old_path",
                    "new_path",
                    "redirect_type",
                )
            },
        ),
        (
            _("Status & Scheduling"),
            {
                "fields": (
                    "status",
                    "active_from",
                    "active_to",
                )
            },
        ),
        (
            _("Statistics"),
            {
                "fields": (
                    "hit_count",
                    "is_currently_active",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )
    
    def redirect_type_display(self, obj):
        bg = Color.GREEN if Redirect.RedirectType.PERMANENT else Color.YELLOW
        return badge(obj.get_redirect_type_display(), bg)


    redirect_type_display.short_description = _("Type")

    def status_display(self, obj):
        if obj.status == Redirect.Status.ACTIVE:
            return colored_text(f"✓ {obj.get_status_display()}", Color.GREEN)
        return colored_text(f"✗ {obj.get_status_display()}", Color.RED)

    status_display.short_description = _("Status")

    def is_currently_active(self, obj):
        return boolean_icon(obj.is_active)
    is_currently_active.short_description = _("Currently Active")
