from django.contrib import admin
from django.http import HttpResponse, HttpResponseRedirect
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.conf import settings
from django.urls import reverse
from django.db.models import Q

from io import BytesIO
import csv
import qrcode
import jdatetime
import pytz

from .filters import InputFilter

class DateTimeMixin:
    """Adds Jalali (Shamsi) formatted columns for datetime fields in list display.

    Attributes:
        datetime_fields (list): Field names to render as Jalali strings.
        datetime_format (str): strftime format. Default: ``"%Y/%m/%d - %H:%M"``.

    Example:
        class ArticleAdmin(DateTimeMixin, admin.ModelAdmin):
            datetime_fields = ["created_at", "published_at"]
    """
    datetime_fields = []
    datetime_format = "%Y/%m/%d - %H:%M"

    def get_project_timezone(self):
        tz = getattr(settings, "TIME_ZONE", "UTC")
        return pytz.timezone(tz)

    def _to_jalali(self, value):
        if not value:
            return "-"

        if timezone.is_naive(value):
            value = timezone.make_aware(value, self.get_project_timezone())

        value = timezone.localtime(value, self.get_project_timezone())

        jalali = jdatetime.datetime.fromgregorian(datetime=value)
        return jalali.strftime(self.datetime_format)

    def get_list_display(self, request):
        list_display = list(super().get_list_display(request))

        for field in self.datetime_fields:
            method_name = f"get_jalali_{field}"

            if not hasattr(self, method_name):

                def _formatter(obj, field_name=field):
                    value = getattr(obj, field_name, None)
                    return self._to_jalali(value)

                _formatter.short_description = _(field.replace("_", " ").title())
                _formatter.admin_order_field = field

                setattr(self, method_name, _formatter)

            if method_name not in list_display:
                list_display.append(method_name)

        return list_display


class ImagePreviewMixin:
    """Injects ``<field>_preview`` readonly fields that render image thumbnails.

    Attributes:
        image_preview_fields (list): Field names to preview.
        image_preview_width (int): Thumbnail width in pixels. Default: ``100``.

    Example:
        class ProductAdmin(ImagePreviewMixin, admin.ModelAdmin):
            image_preview_fields = ["cover", "thumbnail"]
    """
    image_preview_fields = []
    image_preview_width = 100

    def get_readonly_fields(self, request, obj=None):
        readonly_fields = list(super().get_readonly_fields(request, obj))

        for field in self.image_preview_fields:
            preview_field = f"{field}_preview"

            if preview_field not in readonly_fields:
                readonly_fields.append(preview_field)

        return readonly_fields

    def __getattr__(self, item):
        if item.endswith("_preview"):
            field_name = item.replace("_preview", "")

            def _preview(obj):
                if not obj:
                    return "-"

                image = getattr(obj, field_name, None)

                if not image:
                    return "-"

                return format_html(
                    """
                    <div style="display:flex;flex-direction:column;gap:10px;">
                        <img src="{}" width="{}"
                             style="border-radius:8px;border:1px solid #ddd;" />
                    </div>
                    """,
                    image.url,
                    self.image_preview_width,
                )

            _preview.short_description = _(field_name)
            return _preview

        raise AttributeError


class AbsoluteUrlMixin:
    """Adds an ``object_link`` readonly field linking to ``get_absolute_url()``.

    The model must implement ``get_absolute_url()``. Falls back to ``"-"``
    if the method is absent.

    Example:
        class PostAdmin(AbsoluteUrlMixin, admin.ModelAdmin):
            readonly_fields = ["object_link"]
    """
    absolute_url_field = "absolute_url"

    def object_link(self, obj):
        if not hasattr(obj, "get_absolute_url"):
            return "-"

        url = obj.get_absolute_url()

        return format_html(
            '<a href="{}" target="_blank">{}</a>',
            url,
            _("Open"),
        )

    object_link.short_description = _("link")

    def get_readonly_fields(self, request, obj=None):
        readonly_fields = list(super().get_readonly_fields(request, obj))

        if "object_link" not in readonly_fields:
            readonly_fields.append("object_link")

        return readonly_fields


class QRCodeMixin:
    """Adds a ``qrcode_preview`` readonly field with an inline QR image and download link.

    Generates a QR code from ``get_absolute_url()``. The model must implement
    that method.

    Attributes:
        qrcode_size (int): Box size passed to ``qrcode.make``. Default: ``5``.

    Example:
        class EventAdmin(QRCodeMixin, admin.ModelAdmin):
            readonly_fields = ["qrcode_preview"]
    """

    qrcode_field_name = "qrcode_preview"
    qrcode_size = 5

    def qrcode_preview(self, obj):
        if not obj or not hasattr(obj, "get_absolute_url"):
            return "-"

        url = obj.get_absolute_url()

        qr = qrcode.make(url)

        buffer = BytesIO()
        qr.save(buffer, format="PNG")

        import base64

        encoded = base64.b64encode(buffer.getvalue()).decode()

        return format_html(
            """
            <div style="display:flex;flex-direction:column;gap:10px;">
                <img src="data:image/png;base64,{}" width="150" />
                <a href="data:image/png;base64,{}"
                   download="qrcode.png"
                   class="button">
                   {}
                </a>
            </div>
            """,
            encoded,
            encoded,
            _("Download QRCode"),
        )

    qrcode_preview.short_description = _("QRCode")

    def get_readonly_fields(self, request, obj=None):
        readonly_fields = list(super().get_readonly_fields(request, obj))

        if self.qrcode_field_name not in readonly_fields:
            readonly_fields.append(self.qrcode_field_name)

        return readonly_fields


class ExportCSVMixin:
    """Adds an ``Export selected items as CSV`` bulk action.

    Attributes:
        export_csv_fields (list): Fields to include. Falls back to all model
            fields when empty.

    Example:
        class OrderAdmin(ExportCSVMixin, admin.ModelAdmin):
            export_csv_fields = ["id", "status", "total", "created_at"]
    """

    export_csv_fields = []

    @admin.action(description=_("Export selected items as CSV"))
    def export_as_csv(self, request, queryset):
        meta = self.model._meta

        field_names = (
            self.export_csv_fields
            if self.export_csv_fields
            else [field.name for field in meta.fields]
        )

        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = (
            f'attachment; filename="{meta.model_name}.csv"'
        )

        writer = csv.writer(response)

        writer.writerow(field_names)

        for obj in queryset:
            row = [getattr(obj, field, "") for field in field_names]
            writer.writerow(row)

        return response

    def get_actions(self, request):
        actions = super().get_actions(request)

        actions["export_as_csv"] = (
            self.export_as_csv,
            "export_as_csv",
            _("Export selected items as CSV"),
        )

        return actions


class ReadonlyOnUpdateMixin:
    """Makes specified fields readonly when editing an existing object.

    Attributes:
        readonly_on_update_fields (list): Fields to lock after creation.

    Example:
        class InvoiceAdmin(ReadonlyOnUpdateMixin, admin.ModelAdmin):
            readonly_on_update_fields = ["invoice_number", "created_by"]
    """

    readonly_on_update_fields = []

    def get_readonly_fields(self, request, obj=None):
        readonly_fields = list(super().get_readonly_fields(request, obj))

        if obj:
            readonly_fields.extend(self.readonly_on_update_fields)

        return readonly_fields


class SingletonAdminMixin:
    """Enforces a single instance: blocks add, disables delete, and redirects
    the changelist directly to the change form.

    Example:
        class SiteSettingsAdmin(SingletonAdminMixin, admin.ModelAdmin):
            pass
    """
    def has_add_permission(self, request):
        if self.model.objects.exists():
            return False
        return super().has_add_permission(request)
    
    def has_delete_permission(self, request, obj = ...):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = self.model.objects.first()

        if obj:
            url = reverse(
                f"admin:{self.model._meta.app_label}_{self.model._meta.model_name}_change",
                args=[obj.pk],
            )
            return HttpResponseRedirect(url)

        return super().changelist_view(request, extra_context)

