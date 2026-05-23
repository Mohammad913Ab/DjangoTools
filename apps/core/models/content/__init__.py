"""
Abstract content mixin models for the ``core`` application.

This package provides a collection of abstract Django models (mixins) that
add standardized content-related fields to any concrete model. Compose them
via multiple inheritance to build consistent, reusable model structures.

Available models:
    CodeModel: Adds a unique short ``code`` identifier field.
    TitleModel: Adds a required ``title`` CharField.
    TitleDescriptionModel: Adds required ``title`` and ``description`` fields.
    TitleSlugModel: Adds ``title`` and an auto-generated unique ``slug`` field.
    TitleSlugDescriptionModel: Combines title, slug, and description fields.
    NotesModel: Adds an optional free-text ``notes`` field.

Example:
    Compose multiple mixins to build a fully-featured content model::

        from core.models import UUIDModel, TimeStampedModel
        from core.models.content import TitleSlugDescriptionModel, NotesModel

        class Article(TitleSlugDescriptionModel, NotesModel, TimeStampedModel, UUIDModel):
            ...
"""

from .code_model import CodeModel
from .content_models import (
    TitleDescriptionModel,
    TitleModel,
    TitleSlugDescriptionModel,
    TitleSlugModel,
)
from .notes_model import NotesModel

__all__ = [
    "CodeModel",
    "TitleModel",
    "TitleDescriptionModel",
    "TitleSlugModel",
    "TitleSlugDescriptionModel",
    "NotesModel",
]
