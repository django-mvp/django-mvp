"""Tests for the mobile dock (footer navigation) and its renderer.

The browser tests exercise real user interactions, which is why they are e2e
rather than client tests: the dock is hidden/shown by a CSS breakpoint, pinned
by fixed positioning, and its "Menu" item opens the layout's left sidebar —
none of which a server-rendered-markup assertion can verify. They
use pytest-django's ``live_server`` (no hand-started server) and
pytest-playwright's ``page``. Skipped locally when no browser is installed; in
CI the workflow installs one, so a missing browser is an error.

The markup the renderer draws is asserted on the rendered menu, with no browser.
"""

import pytest
from bs4 import BeautifulSoup
from django.test import RequestFactory
from flex_menu import Menu, MenuItem
from playwright.sync_api import expect

from mvp.config import MVP_CONFIG
from mvp.renderers import LocalNavigationRenderer, MobileFooterNavRenderer
from mvp.warnings import MVPDeprecationWarning
from tests.conftest import requires_browser

MOBILE = {"width": 375, "height": 812}
DESKTOP = {"width": 1280, "height": 800}


class TestMobileFooterNavRenderer:
    @pytest.fixture
    def dock(self):
        menu = Menu(
            "DockMarkupTestMenu",
            children=[
                MenuItem(
                    name="sidebar_toggle",
                    extra_context={
                        "label": "Open the sidebar",
                        "icon": "menu",
                        "toggle": True,
                    },
                ),
                MenuItem(
                    name="home",
                    url="/",
                    extra_context={"label": "Home page", "icon": "home"},
                ),
                MenuItem(
                    name="other",
                    url="/other/",
                    extra_context={"label": "Other page", "icon": "list"},
                ),
            ],
        )
        request = RequestFactory().get("/")
        html = MobileFooterNavRenderer().render(menu.process(request))
        return BeautifulSoup(html, "html.parser").select_one("nav.dock")

    def test_the_dock_is_a_navigation_landmark_with_a_name(self, dock):
        assert dock is not None
        assert dock["aria-label"].strip()

    def test_the_sidebar_toggle_has_an_accessible_name(self, dock):
        toggle = dock.select_one(
            "button[data-mvpl-toggle='left'][data-mvpl-layout='mvp-app']"
        )

        assert toggle is not None
        assert toggle["aria-label"].strip()

    def test_the_current_pages_item_is_marked_as_current(self, dock):
        current = dock.select("[aria-current='page']")

        assert len(current) == 1
        assert current[0]["href"] == "/"


class TestLocalNavigationRenderer:
    """One row of tabs for a record's own pages, the current page marked."""

    @staticmethod
    def menu():
        return Menu(
            "LocalTestMenu",
            extra_context={"label": "Record"},
            children=[
                MenuItem(name="local-one", url="/one/", extra_context={"label": "One"}),
                MenuItem(
                    name="local-two",
                    url="/two/",
                    extra_context={"label": "Two", "icon": "edit"},
                ),
            ],
        )

    def render(self, path):
        request = RequestFactory().get(path)
        html = LocalNavigationRenderer().render(self.menu().process(request))
        return BeautifulSoup(html, "html.parser")

    def test_the_renderer_is_registered_as_local(self):
        from django.conf import settings

        registered = settings.FLEX_MENUS["renderers"]["local"]

        assert registered == "mvp.renderers.LocalNavigationRenderer"

    def test_the_row_is_a_labelled_nav_of_tabs(self):
        nav = self.render("/one/").select_one("nav.mvp-local-nav")

        assert nav["aria-label"] == "Record"
        assert nav.select_one("div.tabs") is not None

    def test_each_entry_is_one_link_in_the_row(self):
        links = self.render("/one/").select("nav.mvp-local-nav div.tabs > a.tab")

        assert [link.get_text(strip=True) for link in links] == ["One", "Two"]
        assert [link["href"] for link in links] == ["/one/", "/two/"]

    def test_the_current_page_is_marked(self):
        current = self.render("/two/").select("a[aria-current='page']")

        assert [link.get_text(strip=True) for link in current] == ["Two"]
        assert "tab-active" in current[0]["class"]

    def test_the_other_pages_are_not_marked(self):
        other = self.render("/two/").select_one("a[href='/one/']")

        assert not other.has_attr("aria-current")
        assert "tab-active" not in other["class"]


@pytest.mark.e2e
@requires_browser
@pytest.mark.django_db
class TestMobileDockVisibility:
    def test_dock_visible_on_mobile(self, page, live_server):
        page.set_viewport_size(MOBILE)
        page.goto(live_server.url)
        expect(page.locator("nav.dock")).to_be_visible()

    def test_dock_hidden_on_desktop(self, page, live_server):
        page.set_viewport_size(DESKTOP)
        page.goto(live_server.url)
        expect(page.locator("nav.dock")).to_be_hidden()

    def test_dock_visible_at_every_width_when_the_sidebar_is_always_a_drawer(
        self, page, live_server, monkeypatch
    ):
        monkeypatch.setitem(MVP_CONFIG["layout"]["sidebar"], "behavior", "overlay")
        page.set_viewport_size(DESKTOP)
        page.goto(live_server.url)
        expect(page.locator("nav.dock")).to_be_visible()


@pytest.mark.e2e
@requires_browser
@pytest.mark.django_db
class TestMobileDockSidebarToggle:
    def _toggle(self, page):
        return page.locator("nav.dock button[data-mvpl-toggle='left']")

    def test_menu_button_opens_sidebar(self, page, live_server):
        page.set_viewport_size(MOBILE)
        page.goto(live_server.url)
        sidebar = page.locator("aside.mvp-sidebar > .mvpl-panel")
        expect(sidebar).not_to_be_visible()
        self._toggle(page).click()
        expect(sidebar).to_be_visible()


@pytest.mark.django_db
class TestTheMenuDrivenDockIsDeprecated:
    def test_rendering_a_menu_with_the_dock_renderer_warns(self):
        menu = Menu("DeprecatedDockRenderer", children=[])
        request = RequestFactory().get("/")

        with pytest.warns(MVPDeprecationWarning, match="c-mvp.dock.item"):
            MobileFooterNavRenderer().render(menu.process(request))
