from django.contrib.admin import SimpleListFilter
from django.utils.translation import gettext_lazy as _


class InputFilter(SimpleListFilter): 
    """
    Usage:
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
        raise NotImplementedError


class NumberRangeFilter(InputFilter):
    """
    Usage:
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
    """
    Usage:
        list_filter = (
            ("published_at", NullOrEmptyFilter),
        )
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
                **{
                    f"{self.parameter_name}__isnull": True
                }
            ) | queryset.filter(
                **{
                    self.parameter_name: ""
                }
            )

        if value == "no":
            return queryset.exclude(
                **{
                    f"{self.parameter_name}__isnull": True
                }
            ).exclude(
                **{
                    self.parameter_name: ""
                }
            )

        return queryset
