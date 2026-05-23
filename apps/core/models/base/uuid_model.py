from django.db import models
from django.utils.translation import gettext_lazy as _

import uuid

from .base import BaseModel


class UUIDModel(BaseModel):
    """Abstract model that replaces the default integer primary key with a UUID.

    Inherits from ``BaseModel`` so the custom manager is also available.
    The ``id`` field is auto-generated via ``uuid.uuid4`` and is not
    editable through forms or the admin.

    Attributes:
        id (UUIDField): UUID primary key, auto-generated, non-editable.

    Example:
        >>> class Article(UUIDModel):
        ...     title = models.CharField(max_length=200)
        ...
        >>> article = Article(title="Hello")
        >>> isinstance(article.id, uuid.UUID)  # True after save
    """

    id = models.UUIDField(
        _("ID"),
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    class Meta:
        abstract = True
