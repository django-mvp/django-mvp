"""The template tag that draws a filter layout against the filter form."""

from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout
from crispy_forms.utils import TEMPLATE_PACK
from django import template
from django.utils.safestring import mark_safe

register = template.Library()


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
