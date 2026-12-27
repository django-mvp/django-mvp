"""The ``{% load mvp %}`` library: component helpers, and every other library's tags.

The tags and filters are split by subject across ``mvp_brand``, ``mvp_formsets``,
``mvp_list``, ``mvp_filtering`` and ``mvp_docs`` (``mvp_email`` is a library of
its own), each loadable alone. ``{% load mvp %}`` also carries all of them except
``mvp_email``, so a template written before the split keeps working. The small helpers
for slots, attributes, breakpoints and messages are defined here.
"""

import html
from html.parser import HTMLParser
from typing import Any

from django import template

from .. import utils
from . import mvp_brand, mvp_docs, mvp_filtering, mvp_formsets, mvp_list

register = template.Library()

#: Supported sidebar breakpoints, mapped to their Tailwind min-width in px.
BREAKPOINT_WIDTHS = {
    "sm": 640,
    "md": 768,
    "lg": 1024,
    "xl": 1280,
    "2xl": 1536,
}


@register.simple_tag
def breakpoint_px(bp):
    """Return the min-width in pixels for a configured sidebar breakpoint.

    Args:
        bp: The breakpoint name, such as ``xl``.

    Returns:
        The breakpoint's width, or the ``lg`` width (1024) for a name that is
        not one of the breakpoints.
    """
    return BREAKPOINT_WIDTHS.get(bp, BREAKPOINT_WIDTHS["lg"])


@register.filter
def app_is_installed(app_name):
    """Return whether an app is installed, for use inside ``{% if %}``.

    Example::

        {% load mvp %}
        {% if "notifications"|app_is_installed %}
          ...
        {% endif %}

    Wraps ``mvp.utils.app_is_installed`` unchanged.
    """
    return utils.app_is_installed(app_name)


@register.filter
def unescape_html(value: Any) -> str:
    """Return ``value`` with its HTML entities decoded, so it can be URL-encoded.

    A Cotton ``c-vars`` default such as ``{{ request.build_absolute_uri }}`` is
    rendered, and so HTML-escaped, before the template reads it. ``urlencode``
    then encodes ``&amp;`` instead of ``&``. Decode first.

    Args:
        value: The escaped text.

    Returns:
        The text with ``&amp;``, ``&#x27;`` and the like turned back into characters.
    """
    return html.unescape(str(value))


class FocusableFinder(HTMLParser):
    """Notes whether any element of the markup it is fed can take keyboard focus."""

    def __init__(self):
        super().__init__()
        self.found = False

    def handle_starttag(self, tag, attrs):
        """Set ``found`` for a link, an enabled control or a tab stop."""
        attributes = dict(attrs)
        if "tabindex" in attributes:
            self.found |= not str(attributes["tabindex"]).strip().startswith("-")
        elif "contenteditable" in attributes:
            self.found = True
        elif tag in ("a", "area"):
            self.found |= "href" in attributes
        elif tag in ("button", "select", "textarea", "summary"):
            self.found |= "disabled" not in attributes
        elif tag == "input":
            self.found |= (
                "disabled" not in attributes and attributes.get("type") != "hidden"
            )


@register.filter
def slot_has_focusable(slot: Any):
    """Return whether a Cotton slot holds something the keyboard can focus.

    A scroller whose items can take focus needs no tab stop of its own, because
    moving focus to one scrolls it into view. Links with an ``href``, enabled
    buttons, fields and ``summary`` elements, and anything with a ``tabindex`` of
    zero or more or ``contenteditable`` count.

    Args:
        slot: The slot value.

    Returns:
        ``True`` when the markup holds a focusable element.
    """
    finder = FocusableFinder()
    finder.feed(str(slot))
    return finder.found


@register.filter
def slot_is_empty(slot: Any):
    """Return whether a Cotton slot has no content.

    Args:
        slot: The slot value.

    Returns:
        ``True`` if ``slot`` is a blank string, ``False`` if non-blank, or
        ``None`` for a non-string slot.
    """
    if isinstance(slot, str):
        return slot.strip() == ""


@register.simple_tag(takes_context=True)
def in_section(context, section):
    """Return whether the page being shown belongs to a section of the site.

    A section is a set of URL namespaces and view names. The page belongs to it
    when its view's name is one of them, or when the view sits in a namespace
    that is one of them, however deeply nested.

    Args:
        context: The template context. A page with no ``request``, or a request
            with no resolved view, belongs to no section.
        section: The names, as a string split on whitespace and commas, or as a
            list. Empty or ``None`` names no section.

    Returns:
        ``True`` if the current page belongs to the section.
    """
    match = getattr(context.get("request"), "resolver_match", None)
    if match is None or not section:
        return False
    names = section.replace(",", " ").split() if isinstance(section, str) else section
    return match.view_name in names or any(
        namespace in names for namespace in match.namespaces
    )


class _FirstElementAttrs(HTMLParser):
    """Collects the attributes of the first start tag, then stops parsing."""

    class Found(Exception):
        """Raised once the first start tag has been read."""

    def __init__(self):
        super().__init__()
        self.attrs: dict[str, str | None] = {}

    def handle_starttag(self, tag, attrs):
        self.attrs = dict(attrs)
        raise self.Found

    handle_startendtag = handle_starttag


@register.filter(name="message_action")
def message_action_filter(message: Any):
    """Return the action ``mvp.utils.action_tags`` gave a message, or ``None``."""
    return utils.message_action(message)


@register.filter
def theme_choices(choices: Any) -> list[tuple[str, Any]]:
    """Read ``MVP_CONFIG["theme"]["choices"]`` as ``(name, label)`` pairs.

    A plain name is its own label. A pair keeps its label as given, so a lazy
    translation stays lazy until the template draws it.

    Args:
        choices: A list of theme names and ``(name, label)`` pairs.

    Returns:
        One ``(name, label)`` pair per entry, in order.
    """
    return [(c, c) if isinstance(c, str) else tuple(c) for c in choices or []]


@register.simple_tag
def without_attrs(attrs: Any, names: str):
    """Return a component's attributes without the ones a component owns.

    A component that passes its undeclared attributes on to an element it
    renders uses this to keep the hooks it sets itself out of reach of a caller.
    Assign the result with ``as`` and hand it on: ``{% without_attrs attrs
    "x-data" as passed %}`` then ``<c-modal :attrs="passed">``.

    Args:
        attrs: A component's ``attrs``.
        names: The attribute names to drop, separated by commas.

    Returns:
        A dict of the remaining attributes, empty for ``None``.
    """
    dropped = {name.strip() for name in names.split(",")}
    written = attrs.attrs_dict() if attrs else {}
    return {key: value for key, value in written.items() if key not in dropped}


@register.filter
def root_attr(html: Any, name: str):
    """Return one attribute of the first element of an HTML string.

    Parsing stops at the first start tag, so a long document is not read past
    its root. Attributes on later or nested elements, and attribute text inside
    content, are never seen.

    Args:
        html: The HTML string, such as a rendered Cotton slot.
        name: The attribute to read.

    Returns:
        The attribute's value, or ``""`` for a missing attribute, an empty or
        whitespace-only string, text with no element, or a non-string.
    """
    if not isinstance(html, str) or not html.strip():
        return ""
    parser = _FirstElementAttrs()
    try:
        parser.feed(html)
        parser.close()
    except _FirstElementAttrs.Found:
        pass
    return parser.attrs.get(name) or ""


@register.simple_tag
def slot_exists(*args):
    """Return True if any of the given slots is non-empty."""
    return any(not slot_is_empty(slot) for slot in args)


@register.simple_tag(takes_context=True)
def resolve_attr(context: template.Context, options: dict, default: str = ""):
    """Return the first component attr present in ``options`` that has a truthy value.

    Lets a Cotton component vary its look by which boolean attr the caller
    set, e.g. ``size="xs"``, ``size="sm"``, ``size="md"``.

    Args:
        context: The template context, read for the component's ``attrs``.
        options: Mapping of option names to their values, including
            "default" for the fallback.
        default: Unused; present for tag-call compatibility.

    Returns:
        The value of the first matching option, or ``options["default"]``.
    """
    attrs = context.get("attrs", {})
    if not attrs:
        return options.get("default")

    for option in options:
        if attrs.get(option):
            return attrs[option]

    return options.get("default")


for library in (mvp_brand, mvp_docs, mvp_filtering, mvp_formsets, mvp_list):
    register.tags.update(library.register.tags)
    register.filters.update(library.register.filters)
