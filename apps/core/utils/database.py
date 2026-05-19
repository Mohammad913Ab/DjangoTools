"""Database operation utilities for Django models."""

from django.db.models import Model
from typing import Any
import logging

logger = logging.getLogger(__name__)


def save_update(instance: Model, **fields) -> None:
    """
    Efficiently update and save specific fields of a Django model instance.
    
    Uses Django's update_fields parameter which:
    - Only updates specified fields (more efficient)
    - Prevents accidental overwrites of concurrent updates
    - Reduces database load for large models
    
    Args:
        instance: The Django model instance to update.
        **fields: Key-value pairs of fields to update.
    
    Raises:
        ValueError: If no fields are provided.
        AttributeError: If a field doesn't exist on the model.
    
    Example:
        >>> user = User.objects.get(id=1)
        >>> save_update(user, name="John", email="john@example.com")
        
    """
    if not fields:
        raise ValueError("At least one field must be provided for update")
    
    # Validate fields exist on model
    model_fields = {f.name for f in instance._meta.get_fields()}
    invalid_fields = set(fields.keys()) - model_fields
    if invalid_fields:
        raise AttributeError(f"Invalid fields: {invalid_fields}")
    
    for key, value in fields.items():
        setattr(instance, key, value)

    instance.save(update_fields=list(fields.keys()))
