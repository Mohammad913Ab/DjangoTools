from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class OwnershipModel(models.Model):
    """Abstract mixin that assigns a mandatory owner to a record.

    Unlike ``CreatorUpdaterModel``, ownership is a hard relationship —
    deleting the owner cascades to all owned records.

    Attributes:
        owner: The user who owns this record. Deleting the user removes
            all records they own.

    Example:
        class Document(OwnershipModel, UUIDModel):
            title = models.CharField(max_length=200)

        doc = Document.objects.create(title="My Doc", owner=request.user)
        Document.objects.by_owner(request.user)
    """

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="%(class)s_set",
        verbose_name=_("owner"),
    )

    class Meta:
        abstract = True
