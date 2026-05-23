"""Lifecycle state mixins for controlling record visibility and deletion.

Exports:
    ActiveModel:         Binary active/inactive status via ``Status`` enum.
    ActiveExpiredModel:  Extends ``ActiveModel`` with ``active_from`` /
                         ``active_to`` time-bounded windows.
    PublishableModel:    Draft → published lifecycle with optional scheduled
                         publishing via ``published_at``.
    SoftDeleteModel:     Soft-delete via ``is_deleted`` / ``deleted_at``
                         instead of hard DB deletes.

Each mixin pairs with a corresponding queryset mixin in
``core/models/manager/``:

    ActiveModel / ActiveExpiredModel  →  ActiveQuerySetMixin
        .active()  /  .inactive()

    PublishableModel                  →  PublishableQuerySetMixin
        .published()  /  .unpublished()

    SoftDeleteModel                   →  SoftDeleteQuerySetMixin
        .alive()  /  .dead()

Example:
    class Article(
        SoftDeleteModel,
        PublishableModel,
        ActiveExpiredModel,
        UUIDModel,
    ):
        title = models.CharField(max_length=200)

    Article.objects.alive().published().active()
"""

from .active_model import ActiveModel, ActiveExpiredModel
from .published_model import PublishableModel
from .soft_delete_model import SoftDeleteModel

__all__ = [
    "ActiveModel",
    "ActiveExpiredModel",
    "PublishableModel",
    "SoftDeleteModel",
]
