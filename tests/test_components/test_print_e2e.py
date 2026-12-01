"""How a page prints.

The sidebar and dock are left off and the content fills the paper.
"""

import re

import pytest

from tests.conftest import requires_browser
from tests.factories import ProductFactory

PRINT_PAGE = "/theme/"

PRINT_WIDTHS = {"desktop": 1440, "a4": 794}
A4_WIDTH = PRINT_WIDTHS["a4"]

TABLE_PAGE = "/django-tables2/"
BARE_TABLE_PAGE = "/django-tables2/bare/"
MAP_PAGE = "/layout/full-page/"

at_every_print_width = pytest.mark.parametrize("width", PRINT_WIDTHS.values(), ids=list(PRINT_WIDTHS))


def _printed(page, url, width):
    """Load a page on screen, switch to print and report what was computed."""
    page.set_viewport_size({"width": width, "height": 900})
    page.goto(url)
    page.emulate_media(media="print")
    return page.evaluate("""
        () => {
          const shown = sel => {
            const el = document.querySelector(sel);
            return el ? el.checkVisibility() : false;
          };
          const main = document.querySelector('main').getBoundingClientRect();
          return {
            sidebar: shown('.mvp-sidebar'),
            dock: shown('.dock'),
            mainLeft: Math.round(main.left),
            mainWidth: Math.round(main.width),
            pageWidth: document.documentElement.clientWidth,
          };
        }
    """)


def _sheets(page, url, width):
    """Load a page on screen, print it to A4 and count the sheets."""
    page.set_viewport_size({"width": width, "height": 900})
    page.goto(url)
    return len(re.findall(rb"/Type\s*/Page\b", page.pdf(format="A4")))


@pytest.mark.e2e
@requires_browser
class TestPrintingAPage:
    """Paper is narrower than the sidebar breakpoint, and the open state restored
    on a wide window outlives that change, so a desktop window and an A4 width are
    both asserted, each loaded on screen first and only then switched to print."""

    @at_every_print_width
    def test_the_sidebar_and_dock_are_left_off(self, page, live_server, width):
        printed = _printed(page, f"{live_server.url}{PRINT_PAGE}", width)

        assert not printed["sidebar"]
        assert not printed["dock"]

    @at_every_print_width
    def test_the_content_takes_the_whole_page_width(self, page, live_server, width):
        printed = _printed(page, f"{live_server.url}{PRINT_PAGE}", width)

        assert printed["mainLeft"] == 0
        assert printed["mainWidth"] == printed["pageWidth"]

    def test_a_page_opened_wide_is_not_locked_when_it_reaches_paper_width(
        self, page, live_server
    ):
        page.set_viewport_size({"width": 1440, "height": 900})
        page.goto(f"{live_server.url}{PRINT_PAGE}")
        page.emulate_media(media="print")
        page.set_viewport_size({"width": A4_WIDTH, "height": 1123})
        page.wait_for_function(
            f"document.documentElement.clientWidth === {A4_WIDTH}"
        )

        root = page.evaluate("""
            () => {
              const style = getComputedStyle(document.documentElement);
              return {
                open: document.querySelector('aside.mvp-sidebar')
                    .dataset.mvplState === 'open',
                overflow: style.overflow,
                background: style.backgroundColor,
                pageWidth: document.documentElement.clientWidth,
                mainWidth: document.querySelector('main').getBoundingClientRect().width,
              };
            }
        """)

        assert root["open"]
        assert root["overflow"] == "visible"
        assert root["background"] == "rgb(255, 255, 255)"
        assert root["mainWidth"] == root["pageWidth"] == A4_WIDTH

    @pytest.mark.parametrize(
        "path", [TABLE_PAGE, BARE_TABLE_PAGE], ids=["toolbar", "bare"]
    )
    def test_every_row_of_a_table_page_is_in_the_printed_flow(
        self, page, live_server, path
    ):
        ProductFactory.create_batch(30)
        page.set_viewport_size({"width": A4_WIDTH, "height": 900})
        page.goto(f"{live_server.url}{path}")
        page.emulate_media(media="print")

        printed = page.evaluate("""
            () => {
              const region = document.querySelector('.mvp-table-region');
              const rows = region.querySelectorAll('tbody tr:not(.mvp-table-filler)');
              const last = rows[rows.length - 1].getBoundingClientRect();
              return {
                rows: rows.length,
                hidden: region.scrollHeight - region.clientHeight,
                lastRowBottom: last.bottom + window.scrollY,
                pageBottom: document.documentElement.scrollHeight,
              };
            }
        """)

        assert printed["rows"] >= 25
        assert printed["hidden"] == 0
        assert printed["lastRowBottom"] <= printed["pageBottom"]

    def test_a_long_table_runs_on_to_more_sheets(self, page, live_server):
        ProductFactory.create_batch(60)

        assert _sheets(page, f"{live_server.url}{BARE_TABLE_PAGE}", A4_WIDTH) > 1

    def test_a_filled_page_with_nothing_to_flow_prints_at_its_bounded_height(
        self, page, live_server
    ):
        assert _sheets(page, f"{live_server.url}{MAP_PAGE}", A4_WIDTH) == 1

        page.emulate_media(media="print")
        assert (
            page.evaluate(
                "document.querySelector('#map').getBoundingClientRect().height"
            )
            > 0
        )

    def test_a_dark_theme_prints_dark_text_on_white(self, page, live_server):
        page.goto(f"{live_server.url}{PRINT_PAGE}")
        page.evaluate("document.documentElement.setAttribute('data-theme', 'dark')")
        page.emulate_media(media="print")

        colours = page.evaluate("""
            () => ({
              page: getComputedStyle(document.documentElement).backgroundColor,
              text: getComputedStyle(document.querySelector('main')).color,
            })
        """)

        assert colours == {"page": "rgb(255, 255, 255)", "text": "rgb(0, 0, 0)"}
