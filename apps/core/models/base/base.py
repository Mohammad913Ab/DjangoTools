from django.db import models

from ..manager.base import BaseManager


class BaseModel(models.Model):
    objects = BaseManager.as_manager()
    
    class Meta:
        abstract = True

