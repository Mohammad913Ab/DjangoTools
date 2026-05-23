"""Manager and queryset layer for all project models.

Exports:
    BaseManager: Unified manager composing all queryset mixins.
    BaseQuerySet: Core queryset with shared convenience methods.

Mixins (not exported directly — consumed by BaseManager):
    ActiveQuerySetMixin       – active() / inactive()
    FeaturedQuerySetMixin     – featured()
    OwnershipQuerySetMixin    – by_owner()
    SoftDeleteQuerySetMixin   – alive() / deleted()
    PublishableQuerySetMixin  – published() / search_scheduled()
    CreatorUpdaterQuerySetMixin – by_creator() / by_updater()

Example:
    class Article(PublishableModel, SoftDeleteModel, UUIDModel):
        ...

    Article.objects.published().alive().latest_first("published_at")
    Article.objects.get_or_404(slug="hello-world")
"""

from .base import BaseManager
from .querysets import BaseQuerySet

__all__ = ["BaseManager", "BaseQuerySet"]
