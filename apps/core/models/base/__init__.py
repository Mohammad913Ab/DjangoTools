"""Model layer for the ``core`` application.

Provides a set of abstract base models that standardise common patterns
across the project.  Concrete models should compose these mixins rather
than inheriting from ``django.db.models.Model`` directly.

Modules:
    base: ``BaseModel`` — attaches the custom ``BaseManager`` to every model.
    uuid_model: ``UUIDModel`` — swaps the default PK for a UUID field.
    time_stamp_model: ``TimeStampedModel`` — adds ``created_at`` /
        ``modified_at`` audit timestamps.

Typical usage::

    from core.models import UUIDModel, TimeStampedModel

    class Article(UUIDModel, TimeStampedModel):
        title = models.CharField(max_length=200)
"""

from .base import BaseModel
from .uuid_model import UUIDModel
from .time_stamp_model import TimeStampedModel

__all__ = [
    "BaseModel",
    "UUIDModel",
    "TimeStampedModel",
]
