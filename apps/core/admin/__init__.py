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
]
