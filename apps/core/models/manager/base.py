from .querysets import BaseQuerySet
from .mixins import (
    ActiveQuerySetMixin,
    FeaturedQuerySetMixin,
    OwnershipQuerySetMixin,
    SoftDeleteQuerySetMixin,
    PublishableQuerySetMixin,
    CreatorUpdaterQuerySetMixin,
)


class BaseManager(
    ActiveQuerySetMixin,
    FeaturedQuerySetMixin,
    OwnershipQuerySetMixin,
    SoftDeleteQuerySetMixin,
    PublishableQuerySetMixin,
    CreatorUpdaterQuerySetMixin,
    BaseQuerySet,
):
    """Unified manager composing all queryset mixins.

    Combines every domain-specific mixin with ``BaseQuerySet`` so any model
    using ``BaseModel`` gets the full method surface out of the box.

    Mixins included:
        - ``ActiveQuerySetMixin``: ``active()``, ``inactive()``
        - ``FeaturedQuerySetMixin``: ``featured()``
        - ``OwnershipQuerySetMixin``: ``by_owner()``
        - ``SoftDeleteQuerySetMixin``: ``alive()``, ``deleted()``
        - ``PublishableQuerySetMixin``: ``published()``, ``search_scheduled()``
        - ``CreatorUpdaterQuerySetMixin``: ``by_creator()``, ``by_updater()``
        - ``BaseQuerySet``: ``pluck()``, ``get_or_none()``, ``get_or_404()``,
          ``latest_first()``, ``oldest_first()``, ``random()``,
          ``related()``, ``prefetched()``

    Example:
        class Article(PublishableModel, SoftDeleteModel, UUIDModel):
            ...

        Article.objects.published().alive().latest_first("published_at")
    """
