from .querysets import BaseQuerySet
from .mixins import (
    ActiveQuerySetMixin,
    FeaturedQuerySetMixin,
    OwnershipQuerySetMixin,
    SoftDeleteQuerySetMixin,
    PublishableQuerySetMixin,
    CreatorUpdaterQuerySetMixin
)

class BaseManager(
    ActiveQuerySetMixin,
    FeaturedQuerySetMixin,
    OwnershipQuerySetMixin,
    SoftDeleteQuerySetMixin,
    PublishableQuerySetMixin,
    CreatorUpdaterQuerySetMixin,
    BaseQuerySet
):
    ...
