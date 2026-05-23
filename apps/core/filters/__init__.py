# core/filters/mixins/__init__.py
"""Public API for core.filters.mixins.

Exports all filter mixin classes for use in Django views and viewsets.
Import directly from this package rather than from the internal module.

Available mixins:

- ``SearchMixin`` — full-text search via ``icontains``
- ``OrderingMixin`` — dynamic field ordering
- ``FilterFieldsMixin`` — exact-match field filtering
- ``MultiValueFilterMixin`` — comma-separated ``__in`` filtering
- ``RangeFilterMixin`` — numeric range filtering (``_min`` / ``_max``)
- ``BooleanFilterMixin`` — boolean field filtering
- ``LookupKwargsMixin`` — URL path kwarg filtering
- ``AttributeFilterMixin`` — dynamic EAV-style attribute filtering
- ``SelectRelatedMixin`` — ``select_related`` optimization
- ``PrefetchRelatedMixin`` — ``prefetch_related`` optimization
- ``RelatedMixin`` — combined select + prefetch optimization
- ``FilterMixin`` — composite mixin combining all of the above

Example::

    from core.filters.mixins import FilterMixin, SearchMixin

    class ProductListView(FilterMixin, ListAPIView):
        search_fields = ["name"]
        ordering_fields = ["price"]
        queryset = Product.objects.all()
        serializer_class = ProductSerializer
"""

from .mixins import (
    AttributeFilterMixin,
    BooleanFilterMixin,
    FilterFieldsMixin,
    FilterMixin,
    LookupKwargsMixin,
    MultiValueFilterMixin,
    OrderingMixin,
    PrefetchRelatedMixin,
    RangeFilterMixin,
    RelatedMixin,
    SearchMixin,
    SelectRelatedMixin,
)

__all__ = [
    "SearchMixin",
    "OrderingMixin",
    "FilterFieldsMixin",
    "MultiValueFilterMixin",
    "RangeFilterMixin",
    "BooleanFilterMixin",
    "LookupKwargsMixin",
    "AttributeFilterMixin",
    "SelectRelatedMixin",
    "PrefetchRelatedMixin",
    "RelatedMixin",
    "FilterMixin",
]
