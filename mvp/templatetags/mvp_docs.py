"""Template tags for documentation pages: live component examples and number ranges."""

import textwrap
from typing import Any

from django import template
from django.template.loader import render_to_string
from django.utils.html import escape
from django.utils.safestring import mark_safe
from django_cotton.compiler_regex import CottonCompiler

register = template.Library()

compiler = CottonCompiler()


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
