"""Safe presentation filters for contact fields configured in Django admin."""

from django import template

register = template.Library()


@register.filter
def phone_display(number):
    value = str(number or "").strip()
    compact = value.replace(" ", "").replace("-", "")
    if compact.startswith("+255") and len(compact) == 13 and compact[1:].isdigit():
        local = "0" + compact[4:]
        return f"{local[:4]} {local[4:7]} {local[7:]}"
    if compact.startswith("0") and len(compact) == 10 and compact.isdigit():
        return f"{compact[:4]} {compact[4:7]} {compact[7:]}"
    return value
