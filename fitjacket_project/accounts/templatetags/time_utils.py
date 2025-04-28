from django import template
from django.utils import timezone
from datetime import timedelta

register = template.Library()

@register.filter
def adjust_timezone(value):
    """
    Adjust the time from UTC to local timezone (UTC-4)
    """
    if value is None:
        return ''
        
    # Subtract 4 hours to convert from UTC to local time
    adjusted_time = value - timedelta(hours=4)
    return adjusted_time