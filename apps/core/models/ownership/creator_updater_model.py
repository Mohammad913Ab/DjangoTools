from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class CreatorUpdaterModel(models.Model):
    """Abstract mixin that tracks which user created and last updated a record.

    Both fields are nullable so records can exist without an associated user
    (e.g. created via management commands or data migrations).

    Attributes:
        created_by: The user who created this record. Set to ``NULL`` if the
            user is deleted.
        updated_by: The user who last updated this record. Set to ``NULL`` if
            the user is deleted.

    Example:
        class Article(CreatorUpdaterModel, UUIDModel):
            title = models.CharField(max_length=200)

        article = Article.objects.create(title="Hello", created_by=request.user)
        Article.objects.by_creator(request.user)
        Article.objects.by_updater(request.user)
    """

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="created_%(class)s_set",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_("created by"),
    )

    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="updated_%(class)s_set",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_("updated by"),
    )

    class Meta:
        abstract = True
