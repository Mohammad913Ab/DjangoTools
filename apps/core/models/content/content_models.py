from django.db import models, utils
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from ...utils import unique_slug

class TitleModel(models.Model):
    title = models.CharField(
        _("title"),
        max_length=255,
    )

    class Meta:
        abstract = True


class TitleDescriptionModel(TitleModel):
    description = models.TextField(
        _("description")
    )

    class Meta:
        abstract = True


class TitleSlugModel(TitleModel):
    slug = models.SlugField(
        _("slug"),
        max_length=255,
        unique=True,
        blank=True,
        allow_unicode=True
    )

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.title)
        super().save(*args, **kwargs)

    class Meta:
        abstract = True


class TitleSlugDescriptionModel(TitleSlugModel, TitleDescriptionModel):
    class Meta:
        abstract = True
        

