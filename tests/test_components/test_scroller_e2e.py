"""The scroller, <c-mvp.scroller>, in a real browser.

Whether items stay on one line, whether the row scrolls, what a fade measures
and whether a menu opened inside the row is clipped are all computed layout, so
only a browser can settle them. The page is test-only: a narrow box holding a
row of buttons wider than it.
"""

import pytest
from django.http import HttpResponse
from django.template import engines
from django.urls import path
from django_cotton.compiler_regex import CottonCompiler

from demo.urls import urlpatterns as demo_patterns
from tests.conftest import requires_browser, urlconf_of, wait_for_alpine

pytestmark = [pytest.mark.e2e, requires_browser]

BUTTONS = "".join(f'<button class="btn">Button number {n}</button>' for n in range(8))

PAGE = (
    """
{% extends "mvp/base.html" %}
{% block content %}
<div id="box" style="width: 300px">
  <c-mvp.scroller id="row">"""
    + BUTTONS
    + """</c-mvp.scroller>
</div>
<div id="fits" style="width: 600px">
  <c-mvp.scroller id="short"><button class="btn">One</button></c-mvp.scroller>
</div>
{% endblock %}
"""
)


def scroller_page(request):
    """Draw the test page."""
    source = CottonCompiler().process(PAGE)
    return HttpResponse(engines["django"].from_string(source).render({}, request))


SCROLLER_URLCONF = urlconf_of(path("scroller/", scroller_page), *demo_patterns)


@pytest.fixture
def row(page, live_server):
    """Open the test page and return the overflowing row's locator."""
    page.set_viewport_size({"width": 1280, "height": 800})
    page.goto(f"{live_server.url}/scroller/")
    wait_for_alpine(page)
    return page.locator("#row")


def fades(page, selector="#row"):
    """The row's two fade lengths, in pixels."""
    return page.evaluate(
        """selector => {
          const style = getComputedStyle(document.querySelector(selector));
          return [style.getPropertyValue('--fade-start'),
                  style.getPropertyValue('--fade-end')].map(parseFloat);
        }""",
        selector,
    )


@pytest.mark.urls(SCROLLER_URLCONF)
class TestScrollerFallbackFades:
    """In a browser with no scroll-driven animations the script sets the fades."""

    @pytest.fixture
    def row(self, page, live_server):
        page.add_init_script(
            "const supports = CSS.supports.bind(CSS);"
            "CSS.supports = q => /animation-timeline/.test(q) ? false : supports(q);"
        )
        page.set_viewport_size({"width": 1280, "height": 800})
        page.goto(f"{live_server.url}/scroller/")
        wait_for_alpine(page)
        page.add_style_tag(content=".mvp-scroller { animation: none !important; }")
        page.evaluate("window.dispatchEvent(new Event('resize'))")
        return page.locator("#row")

    def test_the_fades_follow_the_scroll_and_clear_when_the_items_fit(self, page, row):
        start, end = fades(page)
        assert (start, end) == (0, 20)

        row.evaluate("el => { el.scrollLeft = 10; }")
        page.wait_for_function(
            "getComputedStyle(document.querySelector('#row'))"
            ".getPropertyValue('--fade-start') === '10px'"
        )
        assert fades(page) == [10, 20]

        row.evaluate("el => { el.scrollLeft = el.scrollWidth; }")
        page.wait_for_function(
            "getComputedStyle(document.querySelector('#row'))"
            ".getPropertyValue('--fade-end') === '0px'"
        )
        assert fades(page) == [20, 0]
        assert fades(page, "#short") == [0, 0]
