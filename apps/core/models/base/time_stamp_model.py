from django.db import models
from django.utils.translation import gettext_lazy as _

from .base import BaseModel

class TimeStampedModel(BaseModel):
    created_at = models.DateTimeField(_("created at"), auto_now_add=False)
    modified_at = models.DateTimeField(auto_now=True, verbose_name=_("updated at"))

    class Meta:
        ordering = ['-modified_at']
        get_latest_by = "modified_at"
        abstract = True

    def save(self, **kwargs):
        super().save(**kwargs)
