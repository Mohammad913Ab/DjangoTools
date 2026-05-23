from django.contrib.admin import SimpleListFilter
from django.utils.translation import gettext_lazy as _


class InputFilter(SimpleListFilter):
    """A text-input filter for the Django admin changelist.

    Subclass this and implement ``filter_queryset`` to apply custom filtering
    logic based on free-text input. The filter renders via
    ``core/admin/filters/input_filter.html``.

    Attributes:
        parameter_name (str): URL query parameter and field lookup key.
        title (str): Human-readable label shown in the sidebar.

    Example:
        class EmailFilter(InputFilter):
            parameter_name = "email"
            title = _("email")

            def filter_queryset(self, request, queryset, value):
                return queryset.filter(email__icontains=value)
    """

    template = "core/admin/filters/input_filter.html"

    def lookups(self, request, model_admin):
        return ()

    def choices(self, changelist):
        return []

    def queryset(self, request, queryset):
        value = self.value()
        if value:
            return self.filter_queryset(request, queryset, value)
        return queryset

    def filter_queryset(self, request, queryset, value):
        """Apply the filter logic. Must be implemented by subclasses.

        Args:
            request (HttpRequest): The current request.
            queryset (QuerySet): The queryset to filter.
            value (str): The non-empty string entered by the user.

        Returns:
            QuerySet: The filtered queryset.

        Raises:
            NotImplementedError: If not overridden in a subclass.
        """
        raise NotImplementedError


class NumberRangeFilter(InputFilter):
    """A numeric range filter with ``_from`` / ``_to`` inputs.

    Reads ``<parameter_name>_from`` and ``<parameter_name>_to`` from the
    request's GET params and applies ``__gte`` / ``__lte`` lookups against
    ``parameter_name``. Renders via
    ``core/admin/filters/range_filter.html``.

    Attributes:
        parameter_name (str): Field name used for both URL params and ORM
            lookups.
        title (str): Human-readable label shown in the sidebar.

    Example:
        class PriceFilter(NumberRangeFilter):
            title = _("price")
            parameter_name = "price"
    """

    template = "core/admin/filters/range_filter.html"

    def queryset(self, request, queryset):
        start = request.GET.get(f"{self.parameter_name}_from")
        end = request.GET.get(f"{self.parameter_name}_to")

        if start:
            queryset = queryset.filter(**{f"{self.parameter_name}__gte": start})
        if end:
            queryset = queryset.filter(**{f"{self.parameter_name}__lte": end})

        return queryset


class NullOrEmptyFilter(SimpleListFilter):
    """A sidebar filter that separates records with null/empty values from
    those with a populated value.

    Designed to be used as a tuple entry in ``list_filter`` alongside the
    target field name. Filters on both ``__isnull=True`` and ``== ""``.

    Attributes:
        parameter_name (str): The field name to inspect. Set automatically
            by Django when used as ``(field_name, NullOrEmptyFilter)``.

    Example:
        class ArticleAdmin(admin.ModelAdmin):
            list_filter = [
                ("published_at", NullOrEmptyFilter),
            ]
    """

    title = _("empty")
    parameter_name = "empty"

    def lookups(self, request, model_admin):
        return (
            ("yes", _("Empty")),
            ("no", _("Not Empty")),
        )

    def queryset(self, request, queryset):
        value = self.value()

        if value == "yes":
            return queryset.filter(
                **{f"{self.parameter_name}__isnull": True}
            ) | queryset.filter(
                **{self.parameter_name: ""}
            )

        if value == "no":
            return queryset.exclude(
                **{f"{self.parameter_name}__isnull": True}
            ).exclude(
                **{self.parameter_name: ""}
            )

        return queryset
