from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class OwnershipModel(models.Model):
    owner = models.ForeignKey(
        _("user"),
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="%(class)s_set"
    )

    class Meta:
        abstract = True
