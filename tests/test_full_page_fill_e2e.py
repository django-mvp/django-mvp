"""Full-page content fills the app shell, in a real browser (issue #247).

A rendered-HTML test can only assert which classes are on which element. The
claim this feature makes is about *computed layout* — that a page's content is
given the shell's height and the window stops scrolling — and only a browser
can settle that.

Every case runs at both viewports, and that is the point rather than a detail.
The two sizes fail for different reasons and an earlier version of this feature
worked at one and silently broke at the other: at desktop widths a sidebar
beside the page stretches the shell's row to the window's height and the page
area inherits it for free. Below the sidebar breakpoint the sidebar is a drawer,
out of flow, and contributes nothing — so the same page rendered its content
into zero height. Anything asserted at one size here is asserted at the other.
"""

import pytest

from tests.conftest import requires_browser

pytestmark = [pytest.mark.e2e, requires_browser]

FILL_PAGE = "/playground/page/?set-page_width=fill"
ORDINARY_PAGE = "/theme/"

# The room a page leaves around its content, in pixels (1rem).
PAGE_PADDING = 16

VIEWPORTS = {
    "desktop": {"width": 1440, "height": 900},
    "mobile": {"width": 390, "height": 844},
}

# Both sizes, by name, so a failure report says which one broke.
at_every_viewport = pytest.mark.parametrize(
    "viewport", VIEWPORTS.values(), ids=list(VIEWPORTS)
)


def _layout(page, url, viewport):
    """Load a page at a viewport and report what the browser computed."""
    page.set_viewport_size(viewport)
    page.goto(url)
    return page.evaluate("""
        () => {
          const box = sel => {
            const el = document.querySelector(sel);
            if (!el) return null;
            const rect = el.getBoundingClientRect();
            return {
              top: Math.round(rect.top),
              bottom: Math.round(rect.bottom),
              height: Math.round(rect.height),
            };
          };
          const height = sel => (box(sel) || {}).height ?? null;
          const style = getComputedStyle(document.querySelector('.mvpl-page'));
          return {
            viewport: window.innerHeight,
            documentHeight: document.documentElement.scrollHeight,
            display: style.display,
            flexDirection: style.flexDirection,
            minHeight: style.minHeight,
            pageHeight: height('.mvpl-page'),
            mainHeight: height('main'),
            fillHeight: height('#basic-page-placeholder'),
            fillBottom: (box('#basic-page-placeholder') || {}).bottom ?? null,
            mainBottom: (box('main') || {}).bottom ?? null,
            footerCount: document.querySelectorAll('footer').length,
          };
        }
    """)


class TestFullPageContentFillsTheShell:
    @at_every_viewport
    def test_the_content_fills_the_space_below_the_title(
        self, page, live_server, viewport
    ):
        layout = _layout(page, f"{live_server.url}{FILL_PAGE}", viewport)

        # The placeholder grows to the bottom of main, short of the page's own
        # padding, and main is what the header and footer leave behind.
        assert 0 <= layout["mainBottom"] - layout["fillBottom"] <= PAGE_PADDING
        assert layout["fillHeight"] > layout["viewport"] * 0.4, (
            f"content is {layout['fillHeight']}px in a {layout['viewport']}px "
            "viewport: the shell's height is not reaching it"
        )

    @at_every_viewport
    def test_the_window_does_not_scroll(self, page, live_server, viewport):
        layout = _layout(page, f"{live_server.url}{FILL_PAGE}", viewport)

        assert layout["documentHeight"] == layout["viewport"]


class TestThePageAreaHoldsTheContent:
    @at_every_viewport
    def test_the_page_area_is_a_column_that_holds_main(
        self, page, live_server, viewport
    ):
        layout = _layout(page, f"{live_server.url}{FILL_PAGE}", viewport)

        assert layout["display"] == "flex"
        assert layout["flexDirection"] == "column"
        assert 0 < layout["mainHeight"] <= layout["pageHeight"]

    def test_the_page_area_reaches_the_window_bottom(self, page, live_server):
        layout = _layout(page, f"{live_server.url}{FILL_PAGE}", VIEWPORTS["desktop"])

        assert layout["documentHeight"] == layout["viewport"]
        assert 0 <= layout["mainBottom"] - layout["fillBottom"] <= PAGE_PADDING


class TestOrdinaryPagesAreUntouched:
    @at_every_viewport
    def test_the_page_area_is_not_pinned_to_the_window(
        self, page, live_server, viewport
    ):
        layout = _layout(page, f"{live_server.url}{ORDINARY_PAGE}", viewport)

        assert layout["display"] != "flex"
        assert layout["pageHeight"] >= layout["mainHeight"]
