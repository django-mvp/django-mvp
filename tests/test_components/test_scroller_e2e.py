"""The scroller, <c-mvp.scroller>, in a real browser.

Whether items stay on one line, whether the row scrolls, what a fade measures
and whether a menu opened inside the row is clipped are all computed layout, so
only a browser can settle them. The page is test-only: a narrow box holding a
row of buttons wider than it.
"""

import pytest
from django import forms
from django.http import HttpResponse
from django.template import engines
from django.urls import path
from django_cotton.compiler_regex import CottonCompiler

from tests.conftest import requires_browser, urlconf_of, wait_for_alpine
from tests.urls import urlpatterns as site_patterns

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
<div id="menus" style="width: 300px">
  <c-mvp.scroller id="menu-row">
    <c-mvp.dropdown><c-slot name="button"><button class="btn" id="menu-trigger"
        tabindex="0" role="button">Menu</button></c-slot>
      <ul class="menu"><li><a href="#">First choice</a></li>
      <li><a href="#">Second choice</a></li></ul></c-mvp.dropdown>
    <c-toolbar-dropdown :field="form.status" label="Status" />
    <button class="btn">Another button</button>
    <button class="btn">And one more</button>
  </c-mvp.scroller>
</div>
<div id="fits" style="width: 600px">
  <c-mvp.scroller id="short"><button class="btn">One</button></c-mvp.scroller>
</div>
{% endblock %}
"""
)


class StatusForm(forms.Form):
    """A form with one field for the toolbar dropdown in the page."""

    status = forms.ChoiceField(choices=[("a", "Alpha"), ("b", "Beta")])


def scroller_page(request):
    """Draw the test page."""
    source = CottonCompiler().process(PAGE)
    context = {"form": StatusForm()}
    return HttpResponse(engines["django"].from_string(source).render(context, request))


SCROLLER_URLCONF = urlconf_of(path("scroller/", scroller_page), *site_patterns)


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
class TestScroller:
    def test_items_stay_on_one_line_at_their_own_width(self, page, row):
        geometry = row.evaluate(
            """el => ({
              tops: [...el.children].map(
                c => Math.round(c.getBoundingClientRect().top)),
              widths: [...el.children].map(c => c.getBoundingClientRect().width),
              natural: [...el.children].map(c => c.scrollWidth),
              scrolls: el.scrollWidth > el.clientWidth,
            })"""
        )
        assert len(set(geometry["tops"])) == 1
        assert geometry["scrolls"]
        for width, natural in zip(geometry["widths"], geometry["natural"], strict=True):
            assert width >= natural

    def test_no_scroll_bar_takes_height(self, row):
        assert row.evaluate("el => el.offsetHeight - el.clientHeight") == 0

    def test_the_fades_show_only_the_ends_with_more_to_scroll_to(self, page, row):
        assert fades(page)[0] == 0
        assert fades(page)[1] > 0

        row.evaluate("el => { el.scrollLeft = el.scrollWidth / 2; }")
        page.wait_for_function(
            "parseFloat(getComputedStyle(document.querySelector('#row'))"
            ".getPropertyValue('--fade-start')) > 0"
        )
        start, end = fades(page)
        assert start > 0
        assert end > 0

        row.evaluate("el => { el.scrollLeft = el.scrollWidth; }")
        page.wait_for_function(
            "parseFloat(getComputedStyle(document.querySelector('#row'))"
            ".getPropertyValue('--fade-end')) === 0"
        )
        start, end = fades(page)
        assert start > 0
        assert end == 0

    def test_a_row_that_fits_has_no_fades(self, page, row):
        assert fades(page, "#short") == [0, 0]

    def test_a_dropdown_menu_is_drawn_whole(self, page, row):
        page.locator("#menu-trigger").click()
        panel = page.locator("#menu-row .dropdown-content").first
        assert panel.is_visible()
        assert self.is_unclipped(page, panel)

    def test_a_toolbar_dropdown_panel_is_drawn_whole(self, page, row):
        page.locator("button[popovertarget]", has_text="Status").click()
        panel = page.locator(".mvp-toolbar-dropdown-panel")
        assert panel.is_visible()
        assert self.is_unclipped(page, panel)

    @staticmethod
    def is_unclipped(page, panel):
        """Whether the panel is wholly in the window and the row hides none of it."""
        return panel.evaluate(
            """el => {
              const box = el.getBoundingClientRect();
              const row = document.querySelector('#menu-row').getBoundingClientRect();
              const topmost = document.elementFromPoint(
                box.left + box.width / 2, box.top + box.height / 2);
              const inWindow = box.left >= 0 && box.top >= 0
                && box.right <= innerWidth && box.bottom <= innerHeight;
              const shown = el.contains(topmost);
              const outside = box.bottom > row.bottom || box.top < row.top;
              return inWindow && shown && outside;
            }"""
        )

    @pytest.mark.parametrize("width", [390, 1280])
    def test_the_page_does_not_scroll_sideways(self, page, live_server, width):
        page.set_viewport_size({"width": width, "height": 800})
        page.goto(f"{live_server.url}/scroller/")
        wait_for_alpine(page)
        assert page.evaluate(
            "document.documentElement.scrollWidth"
            " <= document.documentElement.clientWidth"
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
