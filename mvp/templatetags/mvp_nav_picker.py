"""The settings a nav-picker hands its Alpine component, written as JSON."""

import json

from django import template
from django.core.serializers.json import DjangoJSONEncoder

register = template.Library()


@register.simple_tag(takes_context=True)
def nav_picker_config(context):
    """Gather the component's props into the object mvpNavPicker() takes.

    The JSON lands in an attribute, so the template's autoescaping turns its
    quotes into entities, which the browser reads back as quotes.
    """
    request = context.get("request")
    current = context.get("current") or (request.get_full_path() if request else "")
    show = context.get("show")
    config = {
        "items": list(context.get("items") or []),
        "url": context.get("url") or "",
        "results": context.get("results") or "",
        "href": context.get("href") or "url",
        "label": context.get("label") or "label",
        "search": (context.get("search") or "label description").split(),
        "current": current,
        "show": int(show) if show else 0,
    }
    return json.dumps(config, cls=DjangoJSONEncoder)
