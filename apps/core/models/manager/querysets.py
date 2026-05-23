from django.db import models
from django.http import Http404
from django.db.models.functions import Random
from django.utils.translation import gettext_lazy as _


class BaseQuerySet(models.QuerySet):
    """Core queryset with convenience methods shared across all models.

    Attributes:
        model: The Django model class this queryset operates on.

    Example:
        qs = Product.objects.pluck("name")
        obj = Product.objects.get_or_none(slug="widget")
    """

    def pluck(self, field: str) -> list:
        """Return a flat list of values for a single field.

        Args:
            field: The model field name to extract.

        Returns:
            A list of values for the given field.

        Example:
            names = Product.objects.pluck("name")
            # ["Widget", "Gadget", ...]
        """
        return list(self.values_list(field, flat=True))

    def get_or_none(self, **filters):
        """Fetch a single object or return ``None`` if not found.

        Args:
            **filters: Lookup kwargs passed to ``QuerySet.get()``.

        Returns:
            The matched model instance, or ``None``.

        Example:
            product = Product.objects.get_or_none(slug="widget")
        """
        try:
            return self.get(**filters)
        except self.model.DoesNotExist:
            return None

    def get_or_404(self, message: str = None, **filters):
        """Fetch a single object or raise ``Http404`` if not found.

        Args:
            message: Optional custom message for the 404 response.
            **filters: Lookup kwargs passed to ``QuerySet.get()``.

        Returns:
            The matched model instance.

        Raises:
            Http404: If no object matches the given filters.

        Example:
            product = Product.objects.get_or_404(slug="widget")
        """
        try:
            return self.get(**filters)
        except self.model.DoesNotExist:
            raise Http404(message or _("Object not found."))

    def latest_first(self, field: str = "id"):
        """Order queryset descending by ``field``.

        Args:
            field: Field name to sort by. Defaults to ``"id"``.

        Returns:
            Ordered QuerySet.

        Example:
            Product.objects.latest_first("created_at")
        """
        return self.order_by(f"-{field}")

    def oldest_first(self, field: str = "id"):
        """Order queryset ascending by ``field``.

        Args:
            field: Field name to sort by. Defaults to ``"id"``.

        Returns:
            Ordered QuerySet.

        Example:
            Product.objects.oldest_first("created_at")
        """
        return self.order_by(field)

    def random(self, count: int = 0):
        """Return records in random order, optionally limited to ``count``.

        Args:
            count: Number of records to return. ``0`` returns all records
                in random order.

        Returns:
            QuerySet ordered randomly, sliced if ``count > 0``.

        Example:
            Product.objects.random(5)   # 5 random products
            Product.objects.random()    # all products, shuffled
        """
        qs = self.order_by(Random())
        return qs[:count] if count else qs

    def related(self, *fields):
        """Apply ``select_related`` for the given fields.

        Args:
            *fields: Field names to pass to ``select_related``.

        Returns:
            QuerySet with select_related applied.

        Example:
            Product.objects.related("category", "brand")
        """
        return self.select_related(*fields)

    def prefetched(self, *fields):
        """Apply ``prefetch_related`` for the given fields.

        Args:
            *fields: Field names to pass to ``prefetch_related``.

        Returns:
            QuerySet with prefetch_related applied.

        Example:
            Product.objects.prefetched("tags", "images")
        """
        return self.prefetch_related(*fields)
