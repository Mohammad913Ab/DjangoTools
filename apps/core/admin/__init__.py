"""Admin utilities for Django's ModelAdmin.

Mixins
------
DateTimeMixin:          Jalali columns for datetime fields.
ImagePreviewMixin:      Inline image thumbnails for file fields.
AbsoluteUrlMixin:       Clickable link via ``get_absolute_url()``.
QRCodeMixin:            Inline QR code with download button.
ExportCSVMixin:         Bulk CSV export action.
ReadonlyOnUpdateMixin:  Lock fields after object creation.
SingletonAdminMixin:    Enforce a single model instance.

Filters
-------
InputFilter:            Free-text input filter base class.
NumberRangeFilter:      Numeric range filter (from / to inputs).
NullOrEmptyFilter:      Sidebar toggle for null-or-empty vs populated fields.

Helpers
-------
colored_text:           Styled <span> with color and optional bold.
badge:                  Pill-shaped badge with background color.
boolean_icon:           Checkmark or cross icon for boolean values.
truncate:               Shorten a string with a trailing suffix.
link:                   Anchor tag with optional new-tab behavior.

Example:
    class ProductAdmin(
        DateTimeMixin,
        ImagePreviewMixin,
        ExportCSVMixin,
        admin.ModelAdmin,
    ):
        datetime_fields = ["created_at"]
        image_preview_fields = ["cover"]
        export_csv_fields = ["name", "price", "created_at"]
        list_filter = [
            ("price", NumberRangeFilter),
            ("description", NullOrEmptyFilter),
        ]
"""

from .mixins import (
    DateTimeMixin,
    ImagePreviewMixin,
    AbsoluteUrlMixin,
    QRCodeMixin,
    ExportCSVMixin,
    ReadonlyOnUpdateMixin,
    SingletonAdminMixin,
)
from .filters import (
    InputFilter,
    NumberRangeFilter,
    NullOrEmptyFilter,
)
from .helpers import (
    colored_text,
    badge,
    boolean_icon,
    link
)

__all__ = [
    # mixins
    "DateTimeMixin",
    "ImagePreviewMixin",
    "AbsoluteUrlMixin",
    "QRCodeMixin",
    "ExportCSVMixin",
    "ReadonlyOnUpdateMixin",
    "SingletonAdminMixin",
    # filters
    "InputFilter",
    "NumberRangeFilter",
    "NullOrEmptyFilter",
    # helpers
    "colored_text",
    "badge",
    "boolean_icon",
    "link"
]
