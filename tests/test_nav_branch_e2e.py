"""A sidebar section that links to a page, and the icon rail's fly-outs, in a browser.

Mirrors ``assets/js/nav_branch.js`` and the rail rules of ``mvp/tailwind/base.css``,
which no Python module stands for. The markup each kind of section draws is checked
without a browser in ``tests/test_renderers.py``; what is left here is what needs one:
the toggle's keyboard and pointer behaviour, the colour a press paints, and a fly-out
the pointer has to travel to across the sidebar's resize handle.

The demo's Layout and Components headings link to pages of their own, Layout holds a
linked Header section, and Error Pages is a section with no link.
"""

import pytest

from mvp.config import MVP_CONFIG
from tests.conftest import (
    requires_browser,
    wait_for_alpine,
    wait_for_transitions,
    wait_until_still,
)

pytestmark = [pytest.mark.e2e, requires_browser]

LAYOUT = "/layout/"
COMPONENTS = "/components/"


def row_of(page, href):
    """The row holding the link to ``href``, which is also where its toggle sits."""
    return page.locator(".mvp-nav-branch-row", has=page.locator(f'a[href="{href}"]'))


def toggle_of(page, href):
    return row_of(page, href).get_by_role("button")


def list_of(page, href):
    """The list of pages the toggle for ``href`` shows and hides."""
    controls = toggle_of(page, href).get_attribute("aria-controls")
    return page.locator(f"[id='{controls}']")


def open_page(page, live_server, path):
    page.goto(f"{live_server.url}{path}")
    wait_for_alpine(page)
    wait_until_still(page)


class TestTheToggleOfALinkedSection:
    def test_pressing_it_shows_and_hides_the_pages_without_leaving_the_page(
        self, page, live_server
    ):
        open_page(page, live_server, "/")
        toggle = toggle_of(page, COMPONENTS)

        assert toggle.get_attribute("aria-expanded") == "false"
        assert not list_of(page, COMPONENTS).is_visible()

        toggle.click()

        assert toggle.get_attribute("aria-expanded") == "true"
        assert list_of(page, COMPONENTS).is_visible()
        assert page.url == f"{live_server.url}/"

        toggle.click()

        assert toggle.get_attribute("aria-expanded") == "false"
        assert not list_of(page, COMPONENTS).is_visible()

    def test_enter_and_space_work_it_from_the_keyboard(self, page, live_server):
        open_page(page, live_server, "/")
        toggle = toggle_of(page, LAYOUT)

        toggle.focus()
        page.keyboard.press("Enter")

        assert toggle.get_attribute("aria-expanded") == "true"
        assert list_of(page, LAYOUT).is_visible()

        page.keyboard.press("Space")

        assert toggle.get_attribute("aria-expanded") == "false"
        assert not list_of(page, LAYOUT).is_visible()

    def test_pressing_the_link_opens_the_sections_own_page(self, page, live_server):
        open_page(page, live_server, "/")

        row_of(page, COMPONENTS).locator("a").click()
        page.wait_for_url(f"{live_server.url}{COMPONENTS}")

        assert toggle_of(page, COMPONENTS).get_attribute("aria-expanded") == "true"

    def test_two_sections_open_and_close_on_their_own(self, page, live_server):
        open_page(page, live_server, "/")

        toggle_of(page, LAYOUT).click()

        assert list_of(page, LAYOUT).is_visible()
        assert not list_of(page, COMPONENTS).is_visible()

    def test_a_section_inside_a_section_opens_on_its_own(self, page, live_server):
        open_page(page, live_server, "/")
        toggle_of(page, LAYOUT).click()
        header = "/layout/header/"

        assert not list_of(page, header).is_visible()

        toggle_of(page, header).click()

        assert list_of(page, header).is_visible()
        assert list_of(page, LAYOUT).is_visible()

    def test_the_sections_above_the_current_page_are_open_on_arrival(
        self, page, live_server
    ):
        open_page(page, live_server, "/layout/title/")

        assert toggle_of(page, LAYOUT).get_attribute("aria-expanded") == "true"
        assert toggle_of(page, "/layout/header/").get_attribute("aria-expanded") == (
            "true"
        )
        assert list_of(page, "/layout/header/").is_visible()


PAINT = """(row) => {
    const style = getComputedStyle(row);
    return [style.backgroundColor, style.color, style.backgroundImage];
}"""


class TestPressingTheToggle:
    def test_the_row_never_takes_the_colour_of_the_current_page(
        self, page, live_server
    ):
        open_page(page, live_server, COMPONENTS)
        current = row_of(page, COMPONENTS).element_handle()
        row = row_of(page, LAYOUT)
        current_paint = page.evaluate(PAINT, current)

        box = toggle_of(page, LAYOUT).bounding_box()
        page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
        page.mouse.down()
        try:
            wait_for_transitions(page)
            pressed_paint = page.evaluate(PAINT, row.element_handle())
        finally:
            page.mouse.up()

        assert pressed_paint != current_paint

    def test_pressing_the_link_does_take_it(self, page, live_server):
        open_page(page, live_server, COMPONENTS)
        current_paint = page.evaluate(PAINT, row_of(page, COMPONENTS).element_handle())
        row = row_of(page, LAYOUT)

        box = row.locator("a").bounding_box()
        page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
        page.mouse.down()
        try:
            wait_for_transitions(page)
            pressed_paint = page.evaluate(PAINT, row.element_handle())
        finally:
            page.mouse.up()

        assert pressed_paint == current_paint


@pytest.fixture
def rail(page, live_server, monkeypatch):
    """The demo's sidebar, resizable and collapsed to its icon rail."""
    monkeypatch.setitem(MVP_CONFIG["layout"]["sidebar"], "collapse", "icons")
    monkeypatch.setitem(MVP_CONFIG["layout"]["sidebar"], "resizable", True)
    open_page(page, live_server, "/")
    page.locator(".mvp-sidebar-toggle").first.click()
    wait_until_still(page)
    return page


def section_of(page, href):
    """The section whose own list holds, or whose own row links to, ``href``."""
    return (
        page.locator("li.mvp-nav-branch")
        .filter(has=page.locator(f'a[href="{href}"]'))
        .last
    )


def icon_of(section):
    """What the rail draws for a section: its link when linked, else its summary."""
    return section.locator(":scope > .mvp-nav-branch-row a, :scope > details > summary")


def flyout_of(section):
    return section.locator(":scope > ul, :scope > details > ul").first


ERROR_PAGE = "/errors/400/"


class TestTheRailsFlyOuts:
    @pytest.mark.parametrize("href", [COMPONENTS, ERROR_PAGE])
    def test_the_pointer_reaches_the_flyout_across_the_resize_handle(self, rail, href):
        section = section_of(rail, href)
        icon_of(section).first.scroll_into_view_if_needed()
        icon = icon_of(section).first.bounding_box()
        rail.mouse.move(icon["x"] + icon["width"] / 2, icon["y"] + icon["height"] / 2)
        flyout = flyout_of(section)
        flyout.wait_for(state="visible")
        target = flyout.locator("a").first.bounding_box()

        rail.mouse.move(
            target["x"] + target["width"] / 2,
            target["y"] + target["height"] / 2,
            steps=40,
        )

        assert flyout.is_visible()
        assert rail.evaluate(
            "([x, y]) => document.elementFromPoint(x, y).closest('a') !== null",
            [target["x"] + target["width"] / 2, target["y"] + target["height"] / 2],
        )

    def test_focus_inside_the_flyout_keeps_it_open(self, rail):
        section = section_of(rail, COMPONENTS)
        flyout = flyout_of(section)

        icon_of(section).first.focus()
        rail.keyboard.press("Tab")
        rail.mouse.move(2, 2)

        assert flyout.is_visible()
        assert rail.evaluate(
            "(list) => list.contains(document.activeElement)",
            flyout.element_handle(),
        )

    def test_a_linked_sections_icon_opens_its_page_and_shows_no_toggle(self, rail):
        assert not toggle_of(rail, COMPONENTS).is_visible()

        row_of(rail, COMPONENTS).locator("a").click()

        rail.wait_for_url("**" + COMPONENTS)

    def test_a_section_inside_a_section_has_its_own_flyout(self, rail):
        outer = flyout_of(section_of(rail, LAYOUT))
        inner = section_of(rail, "/layout/title/")
        icon_of(section_of(rail, LAYOUT)).first.hover()
        outer.wait_for(state="visible")

        icon_of(inner).first.hover()

        assert flyout_of(inner).is_visible()
        assert outer.is_visible()
        assert flyout_of(inner).locator('a[href="/layout/title/"]').is_visible()
