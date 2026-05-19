from django.db import models
from django.utils.translation import gettext_lazy as _

class FeaturedModel(models.Model):
    is_featured = models.BooleanField(_("featured"), default=False)

    class Meta:
        abstract = True
