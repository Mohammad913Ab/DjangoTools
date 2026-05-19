from django.db import models
from django.utils.translation import gettext_lazy as _

import uuid

from .base import BaseModel

class UUIDModel(BaseModel):
    id = models.UUIDField(
        _("ID"),
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
        
    class Meta:
        abstract = True