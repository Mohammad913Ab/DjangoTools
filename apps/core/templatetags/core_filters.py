"""Django template filters for text processing and form rendering."""

from django import template

from ..utils.text import truncate

register = template.Library()


@register.filter
def add_class(field, css):
    """
    Add CSS class(es) to a form field widget.

    Renders a form field with additional CSS classes. Useful for applying
    Bootstrap, Tailwind, or custom styling to form inputs.

    Args:
        field: Django form field to render.
        css: CSS class name(s) to add to the field.

    Returns:
        HTML rendered field with CSS classes applied.

    Example:
        In template: {{ form.email|add_class:"form-control" }}
        Output: <input class="form-control" ...>
    """
    return field.as_widget(attrs={"class": css})


@register.filter
def truncate_chars(text, length=50):
    """
    Truncate text to specified length with ellipsis (by characters).
    
    Shortens text by character count. Wrapper around the truncate
    utility function for use in templates.

    Args:
        text: The text to truncate.
        length: Maximum length in characters. Defaults to 50.

    Returns:
        Truncated text with "..." suffix if it exceeds the length.

    Example:
        In template: {{ post.description|truncate_chars:30 }}
        Output: "This is a long description..."
    """
    return truncate(text, length, by_words=False)


@register.filter
def truncate_words(text, length=50):
    """
    Truncate text to specified word count with ellipsis.
    
    Shortens text by word count. Wrapper around the truncate
    utility function for use in templates.

    Args:
        text: The text to truncate.
        length: Maximum number of words. Defaults to 50.

    Returns:
        Truncated text with "..." suffix if it exceeds the word limit.

    Example:
        In template: {{ post.description|truncate_words:10 }}
        Output: "This is a long description that will..."
    """
    return truncate(text, length, by_words=True)


@register.filter
def get_item(dictionary, key):
    """
    Retrieve a value from a dictionary by variable key.

    Args:
        dictionary: The dict-like object to look up.
        key: The key to retrieve.

    Returns:
        The value for ``key``, or ``""`` if not found.

    Example:
        {{ request.GET|get_item:param_name }}
    """
    return dictionary.get(key, "")
