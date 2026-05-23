from django.db import models
from django.utils.translation import gettext_lazy as _

from .base import BaseModel


class TimeStampedModel(BaseModel):
    """Abstract model that adds ``created_at`` and ``modified_at`` timestamps.

    ``modified_at`` is updated automatically on every save via ``auto_now``.
    ``created_at`` is intentionally set to ``auto_now_add=False`` so callers
    can supply an explicit creation time when needed.

    The default ordering is newest-modified-first and ``get_latest_by``
    is wired to ``modified_at``.

    Attributes:
        created_at (DateTimeField): Timestamp recording when the instance
            was created. Must be set explicitly on creation.
        modified_at (DateTimeField): Timestamp updated automatically on
            every ``save()`` call.

    Example:
        >>> class Post(TimeStampedModel):
        ...     body = models.TextField()
        ...
        >>> post = Post.objects.latest()   # uses modified_at
        >>> post.modified_at              # always reflects last save
    """

    created_at = models.DateTimeField(_("created at"), auto_now_add=False)
    modified_at = models.DateTimeField(auto_now=True, verbose_name=_("updated at"))

    class Meta:
        ordering = ["-modified_at"]
        get_latest_by = "modified_at"
        abstract = True

    def save(self, **kwargs):
        """Persist the instance and delegate to the parent save chain.

        Args:
            **kwargs: Keyword arguments forwarded to ``BaseModel.save()``.
        """
        super().save(**kwargs)
