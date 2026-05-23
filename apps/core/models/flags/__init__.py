"""Abstract flag mixin models.

Models:
    FeaturedModel: Adds an ``is_featured`` boolean flag (default ``False``).

Example:
    class BlogPost(FeaturedModel, TitleSlugModel, UUIDModel):
        ...
"""

from .featured_model import FeaturedModel

__all__ = ["FeaturedModel"]
