from django.db.models import Q

class SearchMixin:
    search_param = "search"

    search_fields = []

    min_search_length = 2

    def apply_search(self, queryset):
        search = self.request.GET.get(self.search_param)

        if not search or not self.search_fields:
            return queryset

        search = search.strip()

        if len(search) < self.min_search_length:
            return queryset

        query = Q()

        for field in self.search_fields:
            query |= Q(**{f"{field}__icontains": search})

        return queryset.filter(query)


class OrderingMixin:
    ordering_param = "ordering"

    ordering_fields = []

    def apply_ordering(self, queryset):
        ordering = self.request.GET.get(self.ordering_param)

        if not ordering:
            return queryset

        clean_ordering = ordering.removeprefix("-")

        if clean_ordering not in self.ordering_fields:
            return queryset

        return queryset.order_by(ordering)


class FilterFieldsMixin:
    filterset_fields = []

    def apply_filters(self, queryset):
        for field in self.filterset_fields:

            value = self.request.GET.get(field)

            if value in (None, ""):
                continue

            queryset = queryset.filter(**{field: value})

        return queryset


class MultiValueFilterMixin:
    multi_value_filter_fields = []

    max_filter_values = 20

    def apply_multi_value_filters(self, queryset):

        for field in self.multi_value_filter_fields:

            value = self.request.GET.get(field)

            if not value:
                continue

            values = [
                item.strip()
                for item in value.split(",")
                if item.strip()
            ]

            values = values[:self.max_filter_values]

            if not values:
                continue

            queryset = queryset.filter(
                **{f"{field}__in": values}
            )

        return queryset


class RangeFilterMixin:
    range_filter_fields = []

    def apply_range_filters(self, queryset):

        for field in self.range_filter_fields:

            min_value = self.request.GET.get(f"{field}_min")
            max_value = self.request.GET.get(f"{field}_max")

            try:

                if min_value not in (None, ""):
                    queryset = queryset.filter(
                        **{f"{field}__gte": float(min_value)}
                    )

                if max_value not in (None, ""):
                    queryset = queryset.filter(
                        **{f"{field}__lte": float(max_value)}
                    )

            except (TypeError, ValueError):
                continue

        return queryset


class BooleanFilterMixin:
    boolean_filter_fields = []

    TRUE_VALUES = ["true", "1", "yes"]

    FALSE_VALUES = ["false", "0", "no"]

    def apply_boolean_filters(self, queryset):

        for field in self.boolean_filter_fields:

            value = self.request.GET.get(field)

            if not value:
                continue

            value = value.lower()

            if value in self.TRUE_VALUES:
                queryset = queryset.filter(**{field: True})

            elif value in self.FALSE_VALUES:
                queryset = queryset.filter(**{field: False})

        return queryset


class LookupKwargsMixin:
    lookup_url_kwargs = {}

    def apply_lookup_filters(self, queryset):

        for url_kwarg, lookup in self.lookup_url_kwargs.items():

            value = self.kwargs.get(url_kwarg)

            if value in (None, ""):
                continue

            queryset = queryset.filter(**{lookup: value})

        return queryset


class AttributeFilterMixin:

    attribute_param_prefix = "attr_"

    attribute_slug_lookup = None
    attribute_value_lookup = None

    max_attribute_filters = 10
    max_attribute_values = 20

    def apply_attribute_filters(self, queryset):

        if not self.attribute_slug_lookup or not self.attribute_value_lookup:
            return queryset

        params = self.request.GET

        count = 0

        for param, value in params.items():

            if not param.startswith(self.attribute_param_prefix):
                continue

            if count >= self.max_attribute_filters:
                break

            attribute_slug = param[len(self.attribute_param_prefix):]

            values = [
                v.strip()
                for v in value.split(",")
                if v.strip()
            ][:self.max_attribute_values]

            if not values:
                continue

            queryset = queryset.filter(
                **{
                    self.attribute_slug_lookup: attribute_slug,
                    f"{self.attribute_value_lookup}__in": values,
                }
            )

            count += 1

        return queryset


class SelectRelatedMixin:
    select_related_fields = []

    def apply_select_related(self, queryset):
        if self.select_related_fields:
            return queryset.related(*self.select_related_fields)
        return queryset


class PrefetchRelatedMixin:
    prefetch_related_fields = []

    def apply_prefetch_related(self, queryset):
        if self.prefetch_related_fields:
            return queryset.prefetched(*self.prefetch_related_fields)
        return queryset


class FilterMixin(
    LookupKwargsMixin,
    FilterFieldsMixin,
    MultiValueFilterMixin,
    RangeFilterMixin,
    BooleanFilterMixin,
    SearchMixin,
    OrderingMixin,
    AttributeFilterMixin,
    SelectRelatedMixin,
    PrefetchRelatedMixin
):
    use_distinct = False

    def filter_queryset(self, queryset):

        queryset = self.apply_lookup_filters(queryset)

        queryset = self.apply_filters(queryset)

        queryset = self.apply_multi_value_filters(queryset)

        queryset = self.apply_range_filters(queryset)

        queryset = self.apply_boolean_filters(queryset)

        queryset = self.apply_search(queryset)

        queryset = self.apply_ordering(queryset)

        queryset = self.apply_attribute_filters(queryset)

        queryset = self.apply_select_related(queryset)
        
        queryset = self.apply_prefetch_related(queryset)
        
        if self.use_distinct:
            queryset = queryset.distinct()

        return queryset
