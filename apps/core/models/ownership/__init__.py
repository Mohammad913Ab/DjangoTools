"""Ownership and authorship mixins for tracking record provenance.

Exports:
    OwnershipModel: Adds a mandatory ``owner`` FK; cascades on user delete.
    CreatorUpdaterModel: Adds nullable ``created_by`` / ``updated_by`` FKs;
        nullifies on user delete.

Note:
    These mixins pair with ``OwnershipQuerySetMixin`` and
    ``CreatorUpdaterQuerySetMixin`` in ``core/models/manager/`` to expose
    ``by_owner()``, ``by_creator()``, and ``by_updater()`` on the queryset.

Example:
    class Document(OwnershipModel, CreatorUpdaterModel, UUIDModel):
        title = models.CharField(max_length=200)

    Document.objects.by_owner(request.user)
    Document.objects.by_creator(request.user)
"""

from .ownership_model import OwnershipModel
from .creator_updater_model import CreatorUpdaterModel

__all__ = ["OwnershipModel", "CreatorUpdaterModel"]
