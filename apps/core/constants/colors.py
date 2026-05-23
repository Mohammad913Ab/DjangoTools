"""
Color constants for use in templates, admin displays, and UI utilities.

Usage::

    from core.constants.colors import Color

    format_html('<span style="color: {};">{}</span>', Color.GREEN, text)
"""


class Color:
    """HTML/CSS color constants for UI rendering."""
    
    WHITE   = "white"
    BLACK   = "black"
    RED     = "#dc3545"
    GREEN   = "#28a745"
    BLUE    = "#007bff"
    YELLOW  = "#ffc107"
    GRAY    = "#6c757d"