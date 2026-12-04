"""A single consistent SVG icon set for CMS-driven feature cards.

All paths below are authored in this project; no user-supplied HTML is rendered.
"""

from django import template
from django.utils.safestring import mark_safe


register = template.Library()

_PATHS = {
    "students": '<circle cx="9" cy="8" r="3"/><path d="M3 20v-2a6 6 0 0 1 12 0v2M17 9h5m-2.5-2.5v5"/>',
    "academics": '<path d="m2 9 10-5 10 5-10 5-10-5Zm4 3v5c4 3 8 3 12 0v-5M22 9v7"/>',
    "finance": '<rect x="3" y="6" width="18" height="15" rx="2"/><path d="M3 10h18m-5 6h3M7 6V4h12"/>',
    "attendance": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4m10-4v4M3 10h18m-13 5 3 3 5-5"/>',
    "staff": '<rect x="3" y="7" width="18" height="14" rx="2"/><path d="M8 7V4h8v3M3 12h18m-11 0v3h4v-3"/>',
    "parents": '<path d="m3 11 9-7 9 7v9H3v-9Z"/><path d="M12 17c-3-2-4-3-4-4a2 2 0 0 1 4-1 2 2 0 0 1 4 1c0 1-1 2-4 4Z"/>',
    "transport": '<rect x="4" y="5" width="16" height="13" rx="2"/><path d="M4 12h16M7 18v2m10-2v2M8 9h2m4 0h2"/>',
    "security": '<path d="m12 2 9 4v6c0 5-3 8-9 10-6-2-9-5-9-10V6l9-4Z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
    "library": '<path d="M4 5c3-2 6-2 8 0 2-2 5-2 8 0v15c-3-2-6-2-8 0-2-2-5-2-8 0V5Zm8 0v15"/>',
    "reports": '<path d="M4 20V4M4 20h17M8 16v-4m5 4V8m5 8V5"/>',
    "whatsapp": '<path d="M20.4 11.6a8.4 8.4 0 0 1-12.3 7.5L3 20l1-5a8.4 8.4 0 1 1 16.4-3.4Z"/><path d="M9 9c1 3 3 5 6 6"/>',
    "sms": '<rect x="7" y="2" width="10" height="20" rx="2"/><path d="M10 5h4M10 18h4M3 8l-2 2 2 2m18-4 2 2-2 2"/>',
    "announcements": '<path d="m3 10 13-5v14L3 14v-4Zm13-2 4-2v12l-4-2M6 15l2 6h3"/>',
    "general": '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
}


def _icon_name(feature):
    text = f"{feature.title} {feature.slug}".lower()
    matches = (
        (("sms", "bulk"), "sms"), (("whatsapp", "message", "parent update"), "whatsapp"),
        (("announcement", "calendar"), "announcements"),
        (("admission", "student"), "students"), (("exam", "academic", "assessment"), "academics"),
        (("finance", "fees", "billing", "receipt"), "finance"),
        (("attendance", "timetable"), "attendance"),
        (("staff", "payroll", "operations"), "staff"),
        (("parent", "guardian", "homework"), "parents"),
        (("transport", "boarding", "hostel"), "transport"),
        (("permission", "audit", "security"), "security"),
        (("library", "resource", "book"), "library"),
        (("report", "insight", "analytics"), "reports"),
    )
    for needles, name in matches:
        if any(needle in text for needle in needles):
            return name
    return {"academics": "academics", "finance": "finance", "administration": "students", "operations": "staff"}.get(feature.category, "general")


@register.simple_tag
def feature_icon(feature):
    """Return a trusted decorative SVG for a CMS feature."""
    svg = ('<svg viewBox="0 0 24 24" width="24" height="24" fill="none" '
           'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
           'stroke-linejoin="round" aria-hidden="true" focusable="false">'
           f'{_PATHS[_icon_name(feature)]}</svg>')
    return mark_safe(svg)
