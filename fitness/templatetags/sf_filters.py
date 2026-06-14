from django import template

register = template.Library()

@register.filter
def trim(value):
    return str(value).strip()

@register.filter
def split(value, sep='|'):
    return [s.strip() for s in str(value).split(sep) if s.strip()]

@register.filter
def get_item(lst, index):
    try:
        return lst[int(index)]
    except (IndexError, TypeError, ValueError):
        return None
