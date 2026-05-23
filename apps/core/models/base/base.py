from django.db import models

from ..manager.base import BaseManager


class BaseModel(models.Model):
    """Abstract base model that wires the custom BaseManager to all subclasses.

    All project models should inherit from this class instead of
    ``django.db.models.Model`` directly so that the custom queryset
    methods exposed by ``BaseManager`` are available on every model.

    Attributes:
        objects (BaseManager): Default manager providing custom queryset
            behaviour for all subclasses.

    Example:
        >>> class MyModel(BaseModel):
        ...     name = models.CharField(max_length=100)
        ...
        >>> MyModel.objects.all()  # uses BaseManager
    """

    objects = BaseManager.as_manager()

    class Meta:
        abstract = True
