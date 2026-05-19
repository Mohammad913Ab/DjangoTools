from django.db import models
from django.utils import timezone
from django.db.models import Q


class OwnershipQuerySetMixin:
    def by_owner(self, user):
        return self.filter(owner=user)

class CreatorUpdaterQuerySetMixin:
    def by_creator(self, user):
        return self.filter(created_by=user)

    def by_updater(self, user):
        return self.filter(updated_by=user)


class ActiveQuerySetMixin:
    def _has_expiry_fields(self):
        field_names = {f.name for f in self.model._meta.get_fields()}
        return {"active_from", "active_to"}.issubset(field_names)

    def active(self):
        qs = self.filter(status=self.model.Status.ACTIVE)
        if not self._has_expiry_fields():
            return qs
        now = timezone.now()
        return qs.filter(
            Q(active_from__isnull=True) | Q(active_from__lte=now),
            Q(active_to__isnull=True) | Q(active_to__gt=now),
        )

    def inactive(self):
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
    def alive(self):
        return self.filter(is_deleted=False)

    def deleted(self):
        return self.filter(is_deleted=True)

class PublishableQuerySetMixin:
    def published(self):
        now = timezone.now()
        return self.filter(
            is_published=True
        ).filter(
            Q(published_at__isnull=True) | Q(published_at__lte=now)
        )

    def search_scheduled(self):
        now = timezone.now()
        return self.filter(is_published=True, published_at__gt=now)

class FeaturedQuerySetMixin:
    def featured(self):
        return self.filter(is_featured=True)

