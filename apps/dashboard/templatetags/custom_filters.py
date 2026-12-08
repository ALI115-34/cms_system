"""Module for custom_filters.py in the templatetags package."""
from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    return dictionary.get(key)
    """Get item."""

@register.filter
def split_name(value, index):
    """Splits string by space and returns element at index"""
    if value:
        parts = value.split(' ')
        if len(parts) > index:
            return parts[index]
    return value
