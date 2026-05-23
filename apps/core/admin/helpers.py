"""
Reusable helper functions for Django admin display methods.

These utilities wrap common patterns like colored badges, boolean icons,
and truncated text into simple callables, keeping ModelAdmin classes clean.

Usage::

    from core.admin.helpers import colored_text, boolean_icon, truncate

    class MyModelAdmin(admin.ModelAdmin):
        def status_display(self, obj):
            return colored_text(obj.get_status_display(), color="#dc3545")
"""

from django.utils.html import format_html


def colored_text(text: str, color: str, bold: bool = True) -> str:
    """Wrap text in a styled <span> with the given color.

    Args:
        text: The text content to display.
        color: A valid CSS color value (name, hex, rgb, etc.).
        bold: Whether to apply bold font weight. Defaults to True.

    Returns:
        A safe HTML string with the styled <span>.

    Example::

        >>> colored_text("Active", color="#28a745")
        '<span style="color: #28a745; font-weight: bold;">Active</span>'

        >>> colored_text("Draft", color="gray", bold=False)
        '<span style="color: gray;">Draft</span>'
    """
    style = f"color: {color};"
    if bold:
        style += " font-weight: bold;"
    return format_html('<span style="{}">{}</span>', style, text)


def badge(text: str, background: str, color: str = "#fff") -> str:
    """Render text as a pill-shaped badge with background and text color.

    Args:
        text: The label to display inside the badge.
        background: CSS background color of the badge.
        color: CSS text color. Defaults to white.

    Returns:
        A safe HTML string with the styled badge.

    Example::

        >>> badge("Published", background="#28a745")
        '<span style="background: #28a745; color: #fff; ...">Published</span>'
    """
    style = (
        f"background: {background}; color: {color}; "
        "padding: 2px 8px; border-radius: 12px; font-size: 0.85em; font-weight: bold;"
    )
    return format_html('<span style="{}">{}</span>', style, text)


def boolean_icon(value: bool) -> str:
    """Render a checkmark or cross icon based on a boolean value.

    Args:
        value: The boolean to represent visually.

    Returns:
        A safe HTML string with a colored unicode icon.

    Example::

        >>> boolean_icon(True)
        '<span style="color: #28a745; font-size: 1.2em;">✔</span>'

        >>> boolean_icon(False)
        '<span style="color: #dc3545; font-size: 1.2em;">✘</span>'
    """
    if value:
        return format_html(
            '<span style="color: #28a745; font-size: 1.2em;">&#10004;</span>'
        )
    return format_html(
        '<span style="color: #dc3545; font-size: 1.2em;">&#10008;</span>'
    )



def link(url: str, label: str, new_tab: bool = True) -> str:
    """Render a clickable anchor tag for use in admin list/detail views.

    Args:
        url: The href value for the anchor.
        label: The visible link text.
        new_tab: Whether to open the link in a new browser tab. Defaults to True.

    Returns:
        A safe HTML anchor element.

    Example::

        >>> link("https://example.com", "View")
        '<a href="https://example.com" target="_blank">View</a>'
    """
    target = ' target="_blank" rel="noopener noreferrer"' if new_tab else ""
    return format_html('<a href="{}"{}>{}</a>', url, target, label)
