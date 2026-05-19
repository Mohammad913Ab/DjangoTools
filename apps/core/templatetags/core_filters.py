from django import template

from ..utils.utils import truncate

register = template.Library()


@register.filter
def add_class(field, css):
    return field.as_widget(attrs={"class": css})

@register.filter
def short(text, length=50):
    return truncate(text, length)
