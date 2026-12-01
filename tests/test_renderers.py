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
from mvp.menus import MenuCollapse, MenuGroup
from mvp.renderers import (
    LocalNavigationRenderer,
    MobileFooterNavRenderer,
    SidebarRenderer,
)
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


class TestSidebarRenderer:
    """Which labels the icon rail hides, and how each keeps its name (FR-012)."""

    @staticmethod
    def render():
        def entry(name, label, **extra):
            return MenuItem(
                name=name, url=f"/{name}/", extra_context={"label": label, **extra}
            )

        menu = Menu(
            "RailTestMenu",
            extra_context={"label": "Rail"},
            children=[
                entry("home", "Home", icon="home", badge="3"),
                MenuGroup(
                    name="section",
                    extra_context={"label": "Section"},
                    children=[entry("inside", "Inside", icon="home", badge="9")],
                ),
                MenuCollapse(
                    name="reports",
                    extra_context={"label": "Reports", "icon": "home"},
                    children=[entry("deep", "Deep", icon="home", badge="7")],
                ),
            ],
        )
        html = SidebarRenderer().render(menu.process(RequestFactory().get("/")))
        return BeautifulSoup(html, "html.parser")

    @staticmethod
    def hidden(element):
        return "mvpl-rail-hide" in (element.get("class") or [])

    def link(self, soup, name):
        return soup.select_one(f'a[href="/{name}/"]')

    def test_a_top_level_label_and_badge_are_hidden_in_the_rail(self):
        link = self.link(self.render(), "home")

        assert self.hidden(link.select_one("span:not(.badge)"))
        assert self.hidden(link.select_one(".badge"))

    def test_a_section_title_is_hidden_in_the_rail(self):
        title = self.render().select_one("li.menu-title")

        assert self.hidden(title) or self.hidden(title.find())

    def test_a_label_inside_a_group_stays_for_the_fly_out(self):
        soup = self.render()
        summary = soup.select_one("details > summary")
        link = self.link(soup, "deep")

        assert not self.hidden(link.select_one("span:not(.badge)"))
        assert not self.hidden(link.select_one(".badge"))
        assert self.hidden(summary.select_one("span"))

    def test_a_top_level_link_is_named_by_an_attribute(self):
        link = self.link(self.render(), "home")

        assert link["aria-label"] == "Home"
        assert link["data-tip"] == "Home"

    def test_a_group_summary_is_named_by_an_attribute(self):
        summary = self.render().select_one("details > summary")

        assert summary["aria-label"] == "Reports"

    def test_no_rail_class_of_the_project_is_used(self):
        html = str(self.render())

        assert "mvp-rail-hide" not in html
        assert "mvp-rail-only" not in html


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
