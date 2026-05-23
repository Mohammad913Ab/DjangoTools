from django.db import models
from django.utils.translation import gettext_lazy as _


class FeaturedModel(models.Model):
    """Abstract mixin that adds a boolean ``is_featured`` flag.

    Attributes:
        is_featured (BooleanField): Defaults to ``False``.

    Example:
        class Product(FeaturedModel, TitleModel, UUIDModel):
            ...
    """

    is_featured = models.BooleanField(_("featured"), default=False)

    class Meta:
        abstract = True
