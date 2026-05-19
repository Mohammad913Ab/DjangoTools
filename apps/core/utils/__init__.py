"""Core utilities for text processing, data manipulation, database operations, and retry logic."""

# Text utilities
from .text import unique_slug, truncate

# Data utilities
from .data import pretty_json, merge_dicts, flatten

# Decorators
from .decorators import retry, retry_decorator, async_retry_decorator

# Database utilities
from .database import save_update, bulk_save_update, get_or_create_instance

__all__ = [
    # Text
    "unique_slug",
    "truncate",
    # Data
    "pretty_json",
    "merge_dicts",
    "flatten",
    # Decorators
    "retry",
    "retry_decorator",
    "async_retry_decorator",
    # Database
    "save_update",
    "bulk_save_update",
    "get_or_create_instance",
]
