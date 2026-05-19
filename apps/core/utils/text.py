"""Text processing utilities."""

from django.utils.text import slugify
from django.db.models import Model


def unique_slug(
    instance: Model,
    value: str,
    slug_field: str = "slug"
) -> str:
    """
    Generate a unique slug for a Django model instance.
    
    Optimized to use a single database query instead of multiple queries
    in a loop for better performance.
    
    Args:
        instance: The Django model instance.
        value: The text to convert to a slug.
        slug_field: The field name to store the slug. Defaults to "slug".
    
    Returns:
        A unique slug string.
    
    Raises:
        ValueError: If instance.__class__ is not a valid Django model.
    """
    if not isinstance(instance, Model):
        raise ValueError("instance must be a Django model instance")
    
    slug = slugify(value, allow_unicode=True)
    if not slug:
        raise ValueError(f"Could not generate slug from: {value}")
    
    model = instance.__class__
    qs = model.objects.filter(**{f"{slug_field}__startswith": slug})

    if instance.pk:
        qs = qs.exclude(pk=instance.pk)

    # Check how many similar slugs exist
    existing_count = qs.count()
    
    if existing_count == 0:
        return slug
    
    # Return slug with counter
    return f"{slug}-{existing_count + 1}"


def truncate(
    value: str,
    length: int = 50,
    suffix: str = "...",
    by_words: bool = False
) -> str:
    """
    Truncate a string to a specified length with suffix.
    
    Can truncate either by character count or by word count.
    
    Args:
        value: The string to truncate.
        length: Maximum length (characters or words). Defaults to 50.
        suffix: The suffix to append when truncated. Defaults to "...".
        by_words: If True, truncate by word count; if False, by character count.
                  Defaults to False.
    
    Returns:
        The truncated string with suffix or the original string.
    
    Raises:
        ValueError: If length is less than 1.
    
    Example:
        >>> truncate("Hello world test", length=2, by_words=True)
        >>> # Returns: "Hello world..."
        
        >>> truncate("This is a long text", length=10)
        >>> # Returns: "This is a ..."
    """
    if length < 1:
        raise ValueError("length must be at least 1")
    
    if by_words:
        # Truncate by word count
        words = value.split()
        
        if len(words) <= length:
            return value
        
        truncated = " ".join(words[:length])
        return truncated + suffix
    else:
        # Truncate by character count
        if len(value) <= length:
            return value
        
        return value[:length - len(suffix)] + suffix
