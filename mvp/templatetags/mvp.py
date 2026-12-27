"""Template tags and filters for MVP navbar widgets."""

import copy
import html
import textwrap
from html.parser import HTMLParser
from typing import Any

from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout
from crispy_forms.templatetags.crispy_forms_filters import as_crispy_field
from crispy_forms.utils import TEMPLATE_PACK, render_crispy_form
from django import template
from django.core.exceptions import ImproperlyConfigured
from django.forms import CheckboxInput
from django.forms.formsets import ORDERING_FIELD_NAME
from django.template.loader import render_to_string
from django.utils.html import escape
from django.utils.module_loading import import_string
from django.utils.safestring import mark_safe
from django.utils.translation import gettext_lazy as _
from django_cotton.compiler_regex import CottonCompiler

from .. import utils
from ..config import MVP_CONFIG

register = template.Library()

compiler = CottonCompiler()

#: Draws a formset row's helper layout without the template pack's error summary.
ROW_LAYOUT_TEMPLATE = "mvp/formset/row_layout.html"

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


@register.simple_tag
def avatar_url(user: Any, size: str):
    """Return the URL for a user's avatar image at a given size.

    The implementation is resolved from the ``MVP_AVATAR_URL_FUNCTION``
    setting, a callable accepting a user and size and returning a URL
    string. The default implementation returns ``None``, which falls back
    to an anonymous-user SVG icon in the avatar component.

    Args:
        user: The user to resolve an avatar for.
        size: Size keyword, e.g. "sm", "md", "lg".

    Returns:
        The avatar image URL, or ``None`` if unresolved.
    """
    func = import_string(MVP_CONFIG["brand"]["avatar_resolver"])  # type: ignore[index]
    return func(user, size)


@register.simple_tag(takes_context=True)
def logo_url(context: template.Context, height: int, theme: str = "light"):
    """Return the URL for the brand logo image at a given height and theme.

    The resolver callable is read from the ``MVP_LOGO_RESOLVER`` setting,
    accepting ``(request, height, theme)`` and returning a URL string or
    ``None``. Defaults to ``mvp.utils.logo_url`` (light-theme fallback for
    all themes — no dark logo asset is bundled).

    Args:
        context: The template context, used to read the request.
        height: Requested logo height.
        theme: "light" or "dark".

    Returns:
        The logo image URL, or "" if unresolved or the resolver errors.

    Raises:
        ImproperlyConfigured: ``MVP_LOGO_RESOLVER`` names a non-existent
            import path.
    """
    try:
        func = import_string(MVP_CONFIG["brand"]["logo_resolver"])  # type: ignore[index]
    except ImportError as exc:
        raise ImproperlyConfigured(
            f"MVP_CONFIG['brand']['logo_resolver'] '{MVP_CONFIG['brand']['logo_resolver']}' could not be imported: {exc}"  # type: ignore[index]
        ) from exc
    try:
        result = func(context.get("request"), height, theme)
    except Exception:
        return ""
    return result if result is not None else ""


@register.simple_tag(takes_context=True)
def icon_url(context: template.Context, height: int, theme: str = "light"):
    """Return the URL for the brand icon image at a given height and theme.

    The resolver callable is read from the ``MVP_ICON_RESOLVER`` setting,
    accepting ``(request, height, theme)`` and returning a URL string or
    ``None``. Defaults to ``mvp.utils.icon_url`` (light/dark routing via
    icon_light.svg / icon_dark.svg; falls back to icon.svg for unknown
    themes).

    Args:
        context: The template context, used to read the request.
        height: Requested icon height.
        theme: "light" or "dark".

    Returns:
        The icon image URL, or "" if unresolved or the resolver errors.

    Raises:
        ImproperlyConfigured: ``MVP_ICON_RESOLVER`` names a non-existent
            import path.
    """
    try:
        func = import_string(MVP_CONFIG["brand"]["icon_resolver"])  # type: ignore[index]
    except ImportError as exc:
        raise ImproperlyConfigured(
            f"MVP_CONFIG['brand']['icon_resolver'] '{MVP_CONFIG['brand']['icon_resolver']}' could not be imported: {exc}"  # type: ignore[index]
        ) from exc
    try:
        result = func(context.get("request"), height, theme)
    except Exception:
        return ""
    return result if result is not None else ""


@register.simple_tag(takes_context=True)
def render_list_item(context: template.Context, item: Any, template_name: str):
    """Render one list item template, with ``item`` bound as "object" and by model name.

    The item template is rendered with the page's request, so it sees ``request``,
    ``user``, ``{% csrf_token %}`` and whatever the context processors add.

    Args:
        context: The page's template context, which supplies the request.
        item: The object to render.
        template_name: The template to render.

    Returns:
        The rendered template as a string.
    """
    new = {}
    new["object"] = item

    if hasattr(item, "_meta"):
        name = item._meta.model_name
        new["model"] = item._meta
    else:
        name = item.__class__.__name__.lower()

    new[name] = item

    return render_to_string(template_name, new, request=context.get("request"))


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


@register.tag(name="show_code")
def show_code(parser: template.base.Parser, token: template.base.Token):
    """Parse a ``{% show_code %}...{% endshow_code %}`` block into a ``ShowCodeNode``.

    Args:
        parser: The template parser.
        token: The tag's token.

    Returns:
        The node that renders the block's source, preview and HTML.
    """
    nodelist = parser.parse(("endshow_code",))
    parser.delete_first_token()
    return ShowCodeNode(nodelist)


@register.filter
def nrange(start: Any, end: Any):
    """Return a range of numbers for iteration in templates.

    Example::

        {% for i in 0|nrange:5 %}
            {{ i }}  {# Outputs 0, 1, 2, 3, 4 #}
        {% endfor %}

    Args:
        start: The range's start value.
        end: The range's exclusive end value.

    Returns:
        A ``range`` from ``start`` to ``end``.
    """
    return range(int(start), int(end))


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


@register.simple_tag
def responsive(var: bool | str, klass: str):
    """Return ``klass`` unprefixed for ``True``, breakpoint-prefixed for a string.

    Example::

        responsive(True, "divider-horizontal") -> "divider-horizontal"
        responsive("md", "divider-horizontal") -> "md:divider-horizontal"

    Args:
        var: ``True``, a breakpoint name, or a falsy value.
        klass: The base class to emit.

    Returns:
        ``klass``, ``"{var}:{klass}"``, or "" if ``var`` is falsy.
    """
    if var is True:
        return klass
    elif isinstance(var, str) and var:
        return f"{var}:{klass}"

    return ""


@register.simple_tag
def variation(var: Any, klass: str, allowed: str | list):
    """Return ``klass`` suffixed with ``var`` when ``var`` is one of the allowed values.

    Example::

        variation("lg", "btn", "sm,md,lg") -> "btn-lg"

    Args:
        var: The variant value to test.
        klass: The base class to suffix.
        allowed: Allowed values, as a list or a comma-separated string.

    Returns:
        ``"{klass}-{var}"`` if ``var`` is allowed, otherwise "".
    """
    if isinstance(allowed, str):
        allowed = allowed.split(",")

    if var in allowed:
        return f"{klass}-{var}"

    return ""


class ShowCodeNode(template.Node):
    """Render a live component example three ways for documentation pages.

    The captured block is expected to contain *literal* Cotton markup — wrap it in
    ``{% cotton:verbatim %}`` on the page so django-cotton does not compile it away
    before it reaches this tag. The node then produces:

    - ``code``: the escaped Cotton source (the "Cotton" tab)
    - ``rendered``: the live, compiled component (the preview)
    - ``html``: the escaped, prettified HTML the component renders to (the "HTML" tab)

    These are handed to ``cotton/mvp/documentation.html`` for display.
    """

    def __init__(self, nodelist):
        self.nodelist = nodelist

    def render(self, context):
        """Render the captured block's source, live preview and prettified HTML."""
        raw = self.nodelist.render(context)

        # Normalize indentation and trim surrounding blank lines so the snippet
        # reads cleanly regardless of how it was indented on the page.
        cleaned = textwrap.dedent(raw).strip("\n")

        # The Cotton source, escaped for display in the "Cotton" tab.
        code = escape(cleaned)

        # Compile the Cotton source and render it for the live preview.
        rendered_raw = template.Template(compiler.process(cleaned)).render(context)

        # Prettify the resulting HTML for the "HTML" tab when BeautifulSoup is
        # available; fall back to the raw output otherwise.
        try:
            from bs4 import BeautifulSoup

            html_pretty = BeautifulSoup(rendered_raw, "html.parser").prettify()
        except ImportError:
            html_pretty = rendered_raw.strip()

        return render_to_string(
            "cotton/mvp/documentation.html",
            {
                "code": code,
                "rendered": mark_safe(rendered_raw),
                "html": escape(html_pretty),
            },
        )


@register.filter
def formset_row_label(form):
    """Return a human label for one formset row.

    A row usually edits a related object, and the page is much easier to read
    when it says which one. A saved row shows the object's own string; an
    unsaved row has nothing meaningful to show, since ``str()`` on an
    unsaved model gives ``Thing object (None)``, so it is named by its model
    instead.

    Returns an empty string for a plain (non-model) form, which has no
    instance to name.
    """
    instance = getattr(form, "instance", None)
    if instance is None or not hasattr(instance, "_meta"):
        return ""
    if instance.pk:
        return str(instance)
    return _("New %(model)s") % {"model": utils.model_label(instance)}


@register.filter
def formset_label(formset):
    """Return the default heading for a set: its model's plural name.

    Used when the developer sets no title of their own. A plain (non-model)
    formset has no model to name and gets no default.
    """
    model = getattr(formset, "model", None)
    if model is None:
        return ""
    return utils.model_label(model, plural=True)


@register.filter
def formset_rows(formset):
    """Return the set's forms in the order to draw them.

    A set that can order and carries a submission is drawn in the order the
    person left the rows in, so an invalid submission does not put them back
    where they started. A blank or unreadable ``ORDER`` sorts last, and rows
    that tie keep their places. Every other set is drawn as it is.

    Args:
        formset: The formset to draw.

    Returns:
        The forms, as a list.
    """
    forms = list(formset.forms)
    if not (getattr(formset, "can_order", False) and formset.is_bound):
        return forms

    def position(form):
        submitted = formset.data.get(form.add_prefix(ORDERING_FIELD_NAME))
        try:
            return (0, int(submitted))
        except (TypeError, ValueError):
            return (1, 0)

    return sorted(forms, key=position)


@register.filter
def formset_row_keeps_order(form, formset):
    """Return True when a row's ``ORDER`` is written by the browser.

    This is Django's own rule for which rows ``ordered_forms`` reads: a saved
    row, or an extra row that has changed. A blank extra row is left without a
    value, so it stays blank and the set stays valid.

    Args:
        form: One row of the set.
        formset: The set it belongs to.

    Returns:
        Whether the row's ``ORDER`` takes a number.
    """
    # The row's own index, read from its prefix: a view's ``sort_forms`` can
    # move a form to another place in ``formset.forms``.
    index = int(form.prefix.rsplit("-", 1)[1])
    return index < formset.initial_form_count() or form.has_changed()


@register.filter
def formset_columns(formset):
    """Return the fields a tabular set shows as columns, in render order.

    Read from ``empty_form`` rather than a bound form, because it is the one
    form a set always has: an unbound set with no extras has no rows to read
    the columns off, and under ``can_delete_extra=False`` the fields differ
    between initial and extra rows. ``DELETE`` is excluded for the same reason
    a row does not render it as a field — it drives the remove control, which
    gets a column of its own. ``ORDER`` is left out likewise: the browser
    writes it, and the move controls take its place.
    """
    empty_form = getattr(formset, "empty_form", None)
    if empty_form is None:
        return []
    return [
        field
        for field in empty_form.visible_fields()
        if field.name not in {"DELETE", ORDERING_FIELD_NAME}
    ]


@register.filter
def formset_grid_style(formset):
    """Return the ``grid-template-columns`` a tabular set's rows share.

    One equal-width track per column plus a narrow trailing one for the move
    controls when the set can order and one for the remove control, as an
    inline style rather than a utility class because the column
    count is only known at render time and Tailwind emits classes it can find
    as literal text at build time.

    Every row is its own grid rather than the set being one grid with rows
    spanning it: ``minmax(0, 1fr)`` tracks resolve identically across sibling
    grids of the same width, so the columns line up either way, and a row that
    keeps its own box can carry its own hairline, hover state and error line.
    """
    columns = formset_columns(formset)
    if not columns:
        return ""
    tracks = f"repeat({len(columns)}, minmax(0, 1fr))"
    if getattr(formset, "can_order", False):
        tracks = f"{tracks} auto"
    if getattr(formset, "can_delete", False):
        tracks = f"{tracks} auto"
    return f"grid-template-columns: {tracks};"


@register.filter
def as_crispy_cell(field):
    """Render one field for a tabular row: the same control, label demoted.

    Goes through crispy's own filter rather than a copy of its template, so a
    cell's control stays identical to the same field on a single form. One
    presentation argument differs:

    ``sm:sr-only`` keeps the label in the document at every width — it is what
    names the input to a screen reader, and a column header does not, because
    nothing associates the two. It only stops being drawn once the layout is
    wide enough for the header row to carry the name for sighted readers.

    A checkbox keeps its label drawn at every width: the template pack draws
    the checkbox inside its label, so hiding one hides the other.
    """
    if isinstance(field.field.widget, CheckboxInput):
        return as_crispy_field(field)
    return as_crispy_field(field, label_class="sm:sr-only")


@register.filter
def as_crispy_layout(form):
    """Render a row's form through its form helper's layout, or return ``""``.

    A row whose form has a helper with a ``layout`` is drawn through that layout,
    so a prefixed input or a grouped set of fields looks the same in a row as it
    does on a form of its own. A form with no helper, or a helper with no layout,
    returns an empty string and the row draws its fields one by one.

    The helper is copied before it is changed, because it belongs to the form.
    The copy drops the ``<form>`` tag and the CSRF input, which the page already
    carries, and is drawn without the pack's error summary, which the row draws
    itself above its fields. ``form_show_errors`` stays as the form set it,
    because the pack uses that one switch for each field's message and error
    border as well as the summary.
    """
    helper = getattr(form, "helper", None)
    if helper is None or not getattr(helper, "layout", None):
        return ""
    helper = copy.copy(helper)
    helper.form_tag = False
    helper.disable_csrf = True
    helper.template = ROW_LAYOUT_TEMPLATE
    return render_crispy_form(form, helper)


@register.filter
def any_multipart(formsets):
    """Return True when any set in the list needs multipart encoding.

    The form component decides the page's encoding from the parent form and
    every set together, and emits one attribute however many of them need it.
    Testing each set inside the tag instead would write the attribute once per
    multipart set, which browsers accept and the markup contract does not.
    """
    return any(formset.is_multipart() for formset in formsets or [])


@register.simple_tag(takes_context=True)
def page_querystring(context: template.Context, page, param: str = "page") -> str:
    """Return the current query string with the page number set in ``param``.

    Django's ``{% querystring %}`` takes the parameter's name literally, so a pager whose
    parameter is chosen by its caller, such as a django-tables2 table's
    ``prefixed_page_field``, cannot use it.

    Args:
        context: The template context, read for the request.
        page: The page number to link to.
        param: The query parameter that carries the page number.

    Returns:
        The query string, starting with ``?``.
    """
    query = context["request"].GET.copy()
    query[param or "page"] = page
    return f"?{query.urlencode()}"


@register.simple_tag
def search_kinds():
    """Return the kinds the site search uses, for the dialog's opening hints."""
    from ..search import registry

    return registry.default_registry.active()


@register.filter
def single_main_action(actions: Any, row_id: Any):
    """Return a row's rendered actions, refusing a second main action.

    A list row has at most one action marked ``main``, the one a long swipe
    runs. A template cannot raise, so the row passes its rendered ``actions``
    through this filter, with its own id as the argument.

    Raises:
        ImproperlyConfigured: when ``row_id`` is empty or when the markup
            carries more than one ``data-mvp-row-main``.
    """
    if not row_id:
        raise ImproperlyConfigured(
            "A list row with actions needs an id: it names the row's sheet."
        )
    if str(actions).count("data-mvp-row-main") > 1:
        raise ImproperlyConfigured(
            f"The list row {row_id!r} has more than one main action. "
            "Mark one action main: it is the one a long swipe runs."
        )
    return actions


# The keys of a view's page_info that the info component draws itself.
INFO_OWN_KEYS = frozenset({"text", "title", "id"})


@register.filter
def dialog_attrs(info):
    """Return a page_info dict without the keys the info component draws itself."""
    if not isinstance(info, dict):
        return {}
    return {key: value for key, value in info.items() if key not in INFO_OWN_KEYS}


@register.simple_tag(takes_context=True)
def mvp_filter_layout(context, layout, form):
    """Draw a filter layout, or one object of it, against the filter form.

    Use it in a template that overrides ``page.filters`` to draw the pieces the
    list view passes as ``toolbar_items`` and ``panel_layout``. The output has no
    ``<form>`` tag: the page's filter form is drawn once, around the toolbar.

    Example::

        {% load mvp %}
        {% for item in toolbar_items %}
          {% mvp_filter_layout item filter.form %}
        {% endfor %}

    Args:
        context: The template context, handed to every layout object.
        layout: A crispy ``Layout``, or one layout object such as a
            ``ToolbarDropdown`` or a ``Fieldset``.
        form: The filter form the layout's field names belong to.

    Returns:
        The markup of the layout, or an empty string without a layout.
    """
    if layout is None:
        return ""
    helper = FormHelper()
    helper.layout = layout if isinstance(layout, Layout) else Layout(layout)
    return mark_safe(helper.render_layout(form, context, TEMPLATE_PACK))
