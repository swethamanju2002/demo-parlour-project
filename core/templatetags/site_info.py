"""Read-only helpers for the shared footer, so every page can show hours and service links
without each view having to pass them in."""
from django import template
from django.db import DatabaseError
from django.utils import timezone
from django.utils.dateformat import time_format

from core.models import BusinessHour
from services.models import ServiceCategory

register = template.Library()


@register.simple_tag
def footer_categories(limit=6):
    try:
        return list(ServiceCategory.objects.filter(is_active=True)[:limit])
    except DatabaseError:
        return []


@register.simple_tag
def footer_hours():
    """Opening hours with consecutive identical days merged, e.g. 'Mon – Sat  10:00 AM – 7:30 PM' / 'Sun  Closed'."""
    try:
        rows = list(BusinessHour.objects.all())
    except DatabaseError:
        return []
    today, groups = timezone.localdate().weekday(), []
    for h in rows:
        closed = h.is_closed or not h.opens or not h.closes
        label = "Closed" if closed else f"{time_format(h.opens, 'g:i A')} – {time_format(h.closes, 'g:i A')}"
        short = h.get_weekday_display()[:3]
        if groups and groups[-1]["label"] == label:
            groups[-1]["end"] = short
            groups[-1]["today"] = groups[-1]["today"] or h.weekday == today
        else:
            groups.append({"start": short, "end": short, "label": label, "today": h.weekday == today})
    for g in groups:
        g["days"] = g["start"] if g["start"] == g["end"] else f"{g['start']} – {g['end']}"
    return groups
