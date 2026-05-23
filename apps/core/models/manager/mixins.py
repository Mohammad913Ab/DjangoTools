from django.db.models import Q
from django.utils import timezone


class OwnershipQuerySetMixin:
    """Filter records by their ``owner`` field.

    Example:
        Product.objects.by_owner(request.user)
    """

    def by_owner(self, user):
        """Return records owned by ``user``.

        Args:
            user: A user instance to filter on ``owner``.

        Returns:
            Filtered QuerySet.
        """
        return self.filter(owner=user)


class CreatorUpdaterQuerySetMixin:
    """Filter records by ``created_by`` or ``updated_by`` fields.

    Example:
        Product.objects.by_creator(request.user)
        Product.objects.by_updater(request.user)
    """

    def by_creator(self, user):
        """Return records created by ``user``.

        Args:
            user: A user instance to filter on ``created_by``.

        Returns:
            Filtered QuerySet.
        """
        return self.filter(created_by=user)

    def by_updater(self, user):
        """Return records last updated by ``user``.

        Args:
            user: A user instance to filter on ``updated_by``.

        Returns:
            Filtered QuerySet.
        """
        return self.filter(updated_by=user)


class ActiveQuerySetMixin:
    """Filter records by ``status`` and optional date-range fields.

    Checks for ``active_from`` / ``active_to`` fields at runtime.
    If present, ``active()`` additionally enforces the date window.

    Example:
        Product.objects.active()
        Product.objects.inactive()
    """

    def _has_expiry_fields(self) -> bool:
        """Return ``True`` if the model has both ``active_from`` and ``active_to``."""
        field_names = {f.name for f in self.model._meta.get_fields()}
        return {"active_from", "active_to"}.issubset(field_names)

    def active(self):
        """Return records with ``Status.ACTIVE``, respecting the date window.

        Returns:
            QuerySet of active records. If the model exposes ``active_from``
            and ``active_to``, records outside the current window are excluded.
        """
        qs = self.filter(status=self.model.Status.ACTIVE)
        if not self._has_expiry_fields():
            return qs
        now = timezone.now()
        return qs.filter(
            Q(active_from__isnull=True) | Q(active_from__lte=now),
            Q(active_to__isnull=True) | Q(active_to__gt=now),
        )

    def inactive(self):
        """Return records that are not currently active.

        Returns:
            QuerySet of inactive records.
        """
        qs = self.exclude(status=self.model.Status.ACTIVE)
        if not self._has_expiry_fields():
            return qs
        now = timezone.now()
        return self.exclude(
            status=self.model.Status.ACTIVE,
            active_from__lte=now,
        ).exclude(
            active_to__isnull=False,
            active_to__gt=now,
        )


class SoftDeleteQuerySetMixin:
    """Filter records by the ``is_deleted`` soft-delete flag.

    Example:
        Product.objects.alive()
        Product.objects.deleted()
    """

    def alive(self):
        """Return records that have not been soft-deleted.

        Returns:
            QuerySet where ``is_deleted=False``.
        """
        return self.filter(is_deleted=False)

    def deleted(self):
        """Return records that have been soft-deleted.

        Returns:
            QuerySet where ``is_deleted=True``.
        """
        return self.filter(is_deleted=True)


class PublishableQuerySetMixin:
    """Filter records by publish state and scheduled publish date.

    Example:
        Article.objects.published()
        Article.objects.search_scheduled()
    """

    def published(self):
        """Return published records whose ``published_at`` is in the past.

        A record is considered published when ``is_published=True`` and
        either ``published_at`` is ``None`` or it is on/before ``now``.

        Returns:
            QuerySet of currently visible published records.
        """
        now = timezone.now()
        return self.filter(is_published=True).filter(
            Q(published_at__isnull=True) | Q(published_at__lte=now)
        )

    def search_scheduled(self):
        """Return published records whose ``published_at`` is in the future.

        Returns:
            QuerySet of records scheduled but not yet visible.
        """
        now = timezone.now()
        return self.filter(is_published=True, published_at__gt=now)


class FeaturedQuerySetMixin:
    """Filter records by the ``is_featured`` flag.

    Example:
        Product.objects.featured()
    """

    def featured(self):
        """Return records marked as featured.

        Returns:
            QuerySet where ``is_featured=True``.
        """
        return self.filter(is_featured=True)
