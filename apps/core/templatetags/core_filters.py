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
def short(text, length=50):
    """ 
    Truncate text to specified length with ellipsis.
    
    Shortens text by character or word count. Wrapper around the truncate
    utility function for use in templates.

    Args:
        text: The text to truncate.
        length: Maximum length (characters or words). Defaults to 50.

    Returns:
        Truncated text with "..." suffix if it exceeds the length.

    Example:
        In template: {{ post.description|short:30 }}
        Output: "This is a long description..."
    """
    return truncate(text, length)
