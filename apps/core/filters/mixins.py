# core/filters/mixins/mixin.py
"""Filter mixins for Django views and viewsets.

This module provides a collection of reusable mixin classes for filtering,
ordering, and optimizing querysets in Django-based views. Each mixin handles
a specific filtering concern and can be composed together via FilterMixin.

Typical usage example::

    class ProductListView(FilterMixin, ListAPIView):
        search_fields = ["name", "description"]
        ordering_fields = ["price", "created_at"]
        filterset_fields = ["category", "status"]
        range_filter_fields = ["price"]
        boolean_filter_fields = ["is_active"]
        serializer_class = ProductSerializer
        queryset = Product.objects.all()
"""

from django.db.models import Q

from apps.core.admin.filters import filter_queryset


class SearchMixin:
    """Adds full-text search filtering via a query parameter.

    Filters the queryset using case-insensitive containment (``icontains``)
    across all fields listed in ``search_fields``. Short or empty queries
    are ignored.

    Attributes:
        search_param (str): Query parameter name. Defaults to ``"search"``.
        search_fields (list[str]): Model fields to search against.
        min_search_length (int): Minimum characters required to trigger search.
            Defaults to ``2``.

    Example::

        class ArticleListView(SearchMixin, ListAPIView):
            search_fields = ["title", "body"]
            min_search_length = 3

        # GET /articles/?search=django  →  filters by title or body
    """

    search_param = "search"
    search_fields = []
    min_search_length = 2

    def apply_search(self, queryset):
        """Apply search filtering to the queryset.

        Args:
            queryset: The Django queryset to filter.

        Returns:
            QuerySet: Filtered queryset if a valid search term is present,
            otherwise the original queryset unchanged.

        Example::

            queryset = self.apply_search(Product.objects.all())
        """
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
    """Adds dynamic queryset ordering via a query parameter.

    Only fields explicitly listed in ``ordering_fields`` are accepted.
    Prefix the field name with ``-`` for descending order.

    Attributes:
        ordering_param (str): Query parameter name. Defaults to ``"ordering"``.
        ordering_fields (list[str]): Allowed fields for ordering.

    Example::

        class ProductListView(OrderingMixin, ListAPIView):
            ordering_fields = ["price", "name"]

        # GET /products/?ordering=-price  →  order by price descending
        # GET /products/?ordering=unknown →  ignored, returns unordered
    """

    ordering_param = "ordering"
    ordering_fields = []

    def apply_ordering(self, queryset):
        """Apply ordering to the queryset.

        Args:
            queryset: The Django queryset to order.

        Returns:
            QuerySet: Ordered queryset if a valid ordering field is provided,
            otherwise the original queryset unchanged.

        Example::

            queryset = self.apply_ordering(Product.objects.all())
        """
        ordering = self.request.GET.get(self.ordering_param)

        if not ordering:
            return queryset

        clean_ordering = ordering.removeprefix("-")

        if clean_ordering not in self.ordering_fields:
            return queryset

        return queryset.order_by(ordering)


class FilterFieldsMixin:
    """Adds exact-match filtering for specified fields.

    Each field in ``filterset_fields`` is matched against its corresponding
    query parameter using an exact lookup.

    Attributes:
        filterset_fields (list[str]): Model fields to filter by exact value.

    Example::

        class OrderListView(FilterFieldsMixin, ListAPIView):
            filterset_fields = ["status", "user"]

        # GET /orders/?status=pending  →  filters orders with status="pending"
    """

    filterset_fields = []

    def apply_filters(self, queryset):
        """Apply exact-match filters to the queryset.

        Args:
            queryset: The Django queryset to filter.

        Returns:
            QuerySet: Filtered queryset based on provided field values.

        Example::

            queryset = self.apply_filters(Order.objects.all())
        """
        for field in self.filterset_fields:
            value = self.request.GET.get(field)

            if value in (None, ""):
                continue

            queryset = queryset.filter(**{field: value})

        return queryset


class MultiValueFilterMixin:
    """Adds comma-separated multi-value filtering (``__in`` lookup).

    Parses a comma-separated query parameter and filters using ``field__in``.
    The number of values is capped by ``max_filter_values``.

    Attributes:
        multi_value_filter_fields (list[str]): Fields that accept multiple values.
        max_filter_values (int): Maximum number of values per field. Defaults to ``20``.

    Example::

        class ProductListView(MultiValueFilterMixin, ListAPIView):
            multi_value_filter_fields = ["category_id", "tag"]

        # GET /products/?category_id=1,2,3  →  filters by category_id IN [1, 2, 3]
    """

    multi_value_filter_fields = []
    max_filter_values = 20

    def apply_multi_value_filters(self, queryset):
        """Apply multi-value ``__in`` filters to the queryset.

        Args:
            queryset: The Django queryset to filter.

        Returns:
            QuerySet: Filtered queryset with ``__in`` lookups applied.

        Example::

            queryset = self.apply_multi_value_filters(Product.objects.all())
        """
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

            queryset = queryset.filter(**{f"{field}__in": values})

        return queryset


class RangeFilterMixin:
    """Adds numeric range filtering using ``_min`` / ``_max`` suffixed parameters.

    For each field in ``range_filter_fields``, reads ``{field}_min`` and
    ``{field}_max`` from query params and applies ``__gte`` / ``__lte`` lookups.
    Invalid (non-numeric) values are silently skipped.

    Attributes:
        range_filter_fields (list[str]): Fields that support range filtering.

    Example::

        class ProductListView(RangeFilterMixin, ListAPIView):
            range_filter_fields = ["price", "stock"]

        # GET /products/?price_min=10&price_max=100
        # →  filters products with 10 <= price <= 100
    """

    range_filter_fields = []

    def apply_range_filters(self, queryset):
        """Apply range filters to the queryset.

        Args:
            queryset: The Django queryset to filter.

        Returns:
            QuerySet: Filtered queryset with range lookups applied.
            Fields with invalid values are skipped without raising errors.

        Example::

            queryset = self.apply_range_filters(Product.objects.all())
        """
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
    """Adds boolean filtering with flexible truthy/falsy string parsing.

    Accepts common string representations of ``True`` and ``False`` from
    query parameters.

    Attributes:
        boolean_filter_fields (list[str]): Fields to apply boolean filtering on.
        TRUE_VALUES (list[str]): Strings interpreted as ``True``.
            Defaults to ``["true", "1", "yes"]``.
        FALSE_VALUES (list[str]): Strings interpreted as ``False``.
            Defaults to ``["false", "0", "no"]``.

    Example::

        class ProductListView(BooleanFilterMixin, ListAPIView):
            boolean_filter_fields = ["is_active", "in_stock"]

        # GET /products/?is_active=true   →  filters is_active=True
        # GET /products/?in_stock=0       →  filters in_stock=False
    """

    boolean_filter_fields = []
    TRUE_VALUES = ["true", "1", "yes"]
    FALSE_VALUES = ["false", "0", "no"]

    def apply_boolean_filters(self, queryset):
        """Apply boolean filters to the queryset.

        Args:
            queryset: The Django queryset to filter.

        Returns:
            QuerySet: Filtered queryset with boolean lookups applied.
            Unrecognized values are ignored.

        Example::

            queryset = self.apply_boolean_filters(Product.objects.all())
        """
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
    """Filters the queryset using URL path kwargs.

    Maps URL keyword arguments to ORM lookup expressions, useful for
    nested routes (e.g., ``/users/<user_id>/orders/``).

    Attributes:
        lookup_url_kwargs (dict[str, str]): Mapping of URL kwarg names to
            ORM lookup strings.

    Example::

        class UserOrderListView(LookupKwargsMixin, ListAPIView):
            lookup_url_kwargs = {"user_id": "user__id"}

        # URL: /users/42/orders/  →  filters queryset by user__id=42
    """

    lookup_url_kwargs = {}

    def apply_lookup_filters(self, queryset):
        """Apply URL kwarg-based filters to the queryset.

        Args:
            queryset: The Django queryset to filter.

        Returns:
            QuerySet: Filtered queryset based on URL kwargs.

        Example::

            queryset = self.apply_lookup_filters(Order.objects.all())
        """
        for url_kwarg, lookup in self.lookup_url_kwargs.items():
            value = self.kwargs.get(url_kwarg)

            if value in (None, ""):
                continue

            queryset = queryset.filter(**{lookup: value})

        return queryset


class AttributeFilterMixin:
    """Filters by dynamic EAV-style attributes using prefixed query parameters.

    Reads query parameters prefixed with ``attribute_param_prefix`` and
    applies filters using configurable slug and value lookups. Supports
    comma-separated values per attribute.

    Attributes:
        attribute_param_prefix (str): Prefix for attribute query params.
            Defaults to ``"attr_"``.
        attribute_slug_lookup (str | None): ORM lookup for the attribute slug.
        attribute_value_lookup (str | None): ORM lookup for the attribute value.
        max_attribute_filters (int): Max number of attribute filters per request.
            Defaults to ``10``.
        max_attribute_values (int): Max values per attribute filter.
            Defaults to ``20``.

    Example::

        class ProductListView(AttributeFilterMixin, ListAPIView):
            attribute_slug_lookup = "attributes__slug"
            attribute_value_lookup = "attributes__value"

        # GET /products/?attr_color=red,blue&attr_size=xl
        # →  filters products where attributes match color IN [red, blue]
        #    AND size IN [xl]
    """

    attribute_param_prefix = "attr_"
    attribute_slug_lookup = None
    attribute_value_lookup = None
    max_attribute_filters = 10
    max_attribute_values = 20

    def apply_attribute_filters(self, queryset):
        """Apply dynamic attribute filters to the queryset.

        Skips silently if ``attribute_slug_lookup`` or
        ``attribute_value_lookup`` are not configured.

        Args:
            queryset: The Django queryset to filter.

        Returns:
            QuerySet: Filtered queryset with attribute lookups applied.

        Example::

            queryset = self.apply_attribute_filters(Product.objects.all())
        """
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
    """Optimizes queryset by applying ``select_related`` for FK/OneToOne fields.

    Attributes:
        select_related_fields (list[str]): Related fields to select in a
            single SQL JOIN.

    Example::

        class OrderListView(SelectRelatedMixin, ListAPIView):
            select_related_fields = ["user", "shipping_address"]
    """

    select_related_fields = []

    def apply_select_related(self, queryset):
        """Apply ``select_related`` to the queryset.

        Args:
            queryset: The Django queryset to optimize.

        Returns:
            QuerySet: Queryset with ``select_related`` applied if fields
            are configured, otherwise unchanged.

        Example::

            queryset = self.apply_select_related(Order.objects.all())
        """
        if self.select_related_fields:
            return queryset.select_related(*self.select_related_fields)
        return queryset


class PrefetchRelatedMixin:
    """Optimizes queryset by applying ``prefetch_related`` for M2M/reverse FK fields.

    Attributes:
        prefetch_related_fields (list[str]): Related fields to prefetch
            in separate queries.

    Example::

        class ProductListView(PrefetchRelatedMixin, ListAPIView):
            prefetch_related_fields = ["tags", "images"]
    """

    prefetch_related_fields = []

    def apply_prefetch_related(self, queryset):
        """Apply ``prefetch_related`` to the queryset.

        Args:
            queryset: The Django queryset to optimize.

        Returns:
            QuerySet: Queryset with ``prefetch_related`` applied if fields
            are configured, otherwise unchanged.

        Example::

            queryset = self.apply_prefetch_related(Product.objects.all())
        """
        if self.prefetch_related_fields:
            return queryset.prefetch_related(*self.prefetch_related_fields)
        return queryset


class RelatedMixin(SelectRelatedMixin, PrefetchRelatedMixin):
    """Combines select_related and prefetch_related optimizations.

    Applies both ``select_related`` and ``prefetch_related`` in a single
    ``filter_queryset`` call. Intended to be used alongside other filter
    mixins.

    Example::

        class OrderListView(RelatedMixin, FilterMixin, ListAPIView):
            select_related_fields = ["user"]
            prefetch_related_fields = ["items", "tags"]
    """

    def filter_queryset(self, queryset):
        """Apply select_related and prefetch_related optimizations.

        Args:
            queryset: The Django queryset to optimize.

        Returns:
            QuerySet: Optimized queryset with both relation strategies applied.

        Example::

            queryset = self.filter_queryset(Order.objects.all())
        """
        queryset = self.apply_select_related(queryset)
        queryset = self.apply_prefetch_related(queryset)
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
):
    """Composite mixin that combines all filter behaviors into one class.

    Applies filters in the following order:

    1. URL kwarg filters (``apply_lookup_filters``)
    2. Exact field filters (``apply_filters``)
    3. Multi-value ``__in`` filters (``apply_multi_value_filters``)
    4. Range filters (``apply_range_filters``)
    5. Boolean filters (``apply_boolean_filters``)
    6. Full-text search (``apply_search``)
    7. Ordering (``apply_ordering``)
    8. Attribute filters (``apply_attribute_filters``)
    9. Optional ``distinct()`` (if ``use_distinct=True``)

    Attributes:
        use_distinct (bool): Whether to apply ``distinct()`` at the end.
            Defaults to ``False``.

    Example::

        class ProductListView(FilterMixin, ListAPIView):
            search_fields = ["name", "description"]
            ordering_fields = ["price", "created_at"]
            filterset_fields = ["category", "status"]
            range_filter_fields = ["price"]
            boolean_filter_fields = ["is_active"]
            multi_value_filter_fields = ["tag"]
            lookup_url_kwargs = {"shop_id": "shop__id"}
            attribute_slug_lookup = "attributes__slug"
            attribute_value_lookup = "attributes__value"
            use_distinct = True
            serializer_class = ProductSerializer
            queryset = Product.objects.all()

        # GET /shops/5/products/?search=shoe&price_min=20&is_active=true
        #     &tag=sale,new&ordering=-price&attr_color=red
    """

    use_distinct = False

    def filter_queryset(self, queryset):
        """Apply all registered filters to the queryset in sequence.

        Args:
            queryset: The base Django queryset to filter.

        Returns:
            QuerySet: Fully filtered and optionally distinct queryset.

        Example::

            queryset = self.filter_queryset(Product.objects.all())
        """
        queryset = super().filter_queryset(queryset)

        queryset = self.apply_lookup_filters(queryset)
        queryset = self.apply_filters(queryset)
        queryset = self.apply_multi_value_filters(queryset)
        queryset = self.apply_range_filters(queryset)
        queryset = self.apply_boolean_filters(queryset)
        queryset = self.apply_search(queryset)
        queryset = self.apply_ordering(queryset)
        queryset = self.apply_attribute_filters(queryset)

        if self.use_distinct:
            queryset = queryset.distinct()

        return queryset
