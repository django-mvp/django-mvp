"""A sidebar section that links to a page, and the icon rail's fly-outs, in a browser.

Mirrors ``assets/js/nav_branch.js`` and the rail rules of ``mvp/tailwind/base.css``,
which no Python module stands for. The markup each kind of section draws is checked
without a browser in ``tests/test_renderers.py``; what is left here is what needs one:
the toggle's keyboard and pointer behaviour, the colour a press paints, and a fly-out
the pointer has to travel to across the sidebar's resize handle.

The demo's Components heading links to a page of its own, and Look & Feel and Error
Pages are sections with no link.
"""

import pytest

from mvp.config import MVP_CONFIG
from tests.conftest import (
    requires_browser,
    wait_for_alpine,
    wait_until_still,
)

pytestmark = [pytest.mark.e2e, requires_browser]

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
        toggle = toggle_of(page, COMPONENTS)

        toggle.focus()
        page.keyboard.press("Enter")

        assert toggle.get_attribute("aria-expanded") == "true"
        assert list_of(page, COMPONENTS).is_visible()

        page.keyboard.press("Space")

        assert toggle.get_attribute("aria-expanded") == "false"
        assert not list_of(page, COMPONENTS).is_visible()

    def test_pressing_the_link_opens_the_sections_own_page(self, page, live_server):
        open_page(page, live_server, "/")

        row_of(page, COMPONENTS).locator("a").click()
        page.wait_for_url(f"{live_server.url}{COMPONENTS}")

        assert toggle_of(page, COMPONENTS).get_attribute("aria-expanded") == "true"

    def test_a_linked_section_opens_on_its_own(self, page, live_server):
        open_page(page, live_server, "/")
        look_and_feel = page.locator("details", has=page.get_by_text("Look & Feel"))

        toggle_of(page, COMPONENTS).click()

        assert list_of(page, COMPONENTS).is_visible()
        assert look_and_feel.get_attribute("open") is None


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
