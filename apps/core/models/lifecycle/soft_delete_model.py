from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class SoftDeleteModel(models.Model):
    """Abstract mixin that replaces hard deletes with a soft-delete flag.

    Records are never removed from the database. Instead, ``soft_delete()``
    marks them as deleted and stamps the time. ``restore()`` reverses this.
    Both methods use ``update_fields`` to avoid overwriting unrelated changes.

    Pair with ``SoftDeleteQuerySetMixin`` to filter deleted records out of
    default querysets automatically.

    Attributes:
        is_deleted: ``True`` when the record has been soft-deleted.
        deleted_at: Datetime of soft deletion. ``NULL`` on live records.

    Methods:
        soft_delete(): Mark as deleted and stamp ``deleted_at``.
        restore(): Clear the deleted flag and ``deleted_at``.

    Example:
        class Order(SoftDeleteModel, UUIDModel):
            reference = models.CharField(max_length=50)

        order.soft_delete()     # is_deleted=True, deleted_at=now
        order.restore()         # is_deleted=False, deleted_at=None

        Order.objects.alive()   # excludes soft-deleted records
        Order.objects.dead()    # only soft-deleted records
    """

    is_deleted = models.BooleanField(_("is deleted"), default=False)
    deleted_at = models.DateTimeField(_("deleted at"), null=True, blank=True)

    class Meta:
        abstract = True

    def soft_delete(self):
        """Mark this record as deleted and record the deletion time."""
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save(update_fields=["is_deleted", "deleted_at"])

    def restore(self):
        """Restore a soft-deleted record, clearing the deletion timestamp."""
        self.is_deleted = False
        self.deleted_at = None
        self.save(update_fields=["is_deleted", "deleted_at"])
