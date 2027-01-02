"""Template tags and filters for list pages: rows, paging, search kinds, page info."""

from typing import Any

from django import template
from django.core.exceptions import ImproperlyConfigured
from django.template.loader import render_to_string

register = template.Library()


@register.simple_tag(takes_context=True)
def render_list_item(
    context: template.Context,
    item: Any,
    template_name: str,
    fallback: str | None = None,
):
    """Render one list item template, with ``item`` bound as "object" and by model name.

    The item template is rendered with the page's request, so it sees ``request``,
    ``user``, ``{% csrf_token %}`` and whatever the context processors add.

    Args:
        context: The page's template context, which supplies the request.
        item: The object to render.
        template_name: The template to render.
        fallback: A template to render instead when ``template_name`` does not exist.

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

    names = [template_name, fallback] if fallback else template_name
    return render_to_string(names, new, request=context.get("request"))


@register.simple_tag(takes_context=True)
def page_querystring(context: template.Context, page, param: str = "page") -> str:
    """Return the current query string with the page number set in ``param``.

    Django's ``{% querystring %}`` takes the parameter's name literally, so a pager
    whose parameter is chosen by its caller, such as a django-tables2 table's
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
