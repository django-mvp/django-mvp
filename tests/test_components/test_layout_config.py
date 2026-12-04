"""Tests for the settings-driven layout configuration (MVP_CONFIG["layout"]).

Covers the three configurable layout concerns:
1. Sidebar collapse breakpoint (config default + per-page component override)
2. Sidebar collapse mode: offcanvas (default) vs icons rail
3. Navbar end widgets rendered from the component-name registry
"""

import re
import runpy
from pathlib import Path

import pytest
from bs4 import BeautifulSoup
from django.template.loader import render_to_string
from django.test import RequestFactory
from django.urls import reverse

import mvp.config
from mvp.config import MVP_CONFIG


def _render(template_name):
    """Render a template with full request context (anonymous user)."""
    from django.contrib.auth.models import AnonymousUser

    request = RequestFactory().get("/")
    request.user = AnonymousUser()
    return render_to_string(template_name, request=request)


class TestLayoutSettingsMerge:
    def test_settings_override_replaces_the_actions_list(self):
        expected = [
            "mvp.actions.theme-controller",
            "mvp.actions.language-switcher",
        ]
        assert MVP_CONFIG["layout"]["navbar"]["actions"] == expected
        # sibling keys not mentioned in the override keep package defaults
        assert MVP_CONFIG["layout"]["sidebar"]["breakpoint"] == "lg"


def header_region(client, selector):
    """One region of the header on the home page."""
    soup = BeautifulSoup(client.get("/").content.decode(), "html.parser")
    region = soup.select_one(f".mvp-header {selector}")
    assert region is not None, f"the header's {selector} must render"
    return region


class TestNavbarWidgetNames:
    """A widget is listed by the name it would follow ``c-`` with, used as written."""

    @pytest.fixture
    def packaged_navbar(self, settings):
        settings.MVP_CONFIG = {}
        fresh = runpy.run_path(str(Path(mvp.config.__file__)))["MVP_CONFIG"]
        return fresh["layout"]["navbar"]

    @pytest.mark.django_db
    def test_the_default_end_region_draws_no_log_in_button(
        self, client, monkeypatch, packaged_navbar
    ):
        monkeypatch.setitem(
            MVP_CONFIG["layout"]["navbar"], "end", packaged_navbar["end"]
        )
        login = f'a[href^="{reverse("account_login")}"]'

        end = header_region(client, ".navbar-end")

        assert end.select(login) == []

    @pytest.mark.django_db
    def test_a_name_for_the_projects_own_component_is_used_as_written(
        self, client, monkeypatch
    ):
        monkeypatch.setitem(
            MVP_CONFIG["layout"]["navbar"], "end", ["navbar.test-widget"]
        )

        found = header_region(client, ".navbar-end").select("li.nav-item")

        assert len(found) == 1

    @pytest.mark.django_db
    def test_the_actions_are_drawn_in_the_header_actions_in_order(self, client):
        actions = header_region(client, ".navbar-end .mvp-header-actions")

        theme = actions.select_one("[data-toggle-theme]")
        language = actions.select_one('[name="language"]')

        assert theme is not None
        assert language is not None
        assert language in theme.find_all_next(attrs={"name": "language"})

    @pytest.mark.django_db
    def test_no_actions_draw_no_actions_row(self, client, monkeypatch):
        monkeypatch.setitem(MVP_CONFIG["layout"]["navbar"], "actions", [])

        soup = BeautifulSoup(client.get("/").content.decode(), "html.parser")

        assert soup.select(".mvp-header .mvp-header-actions") == []

    @pytest.mark.django_db
    def test_the_widgets_are_drawn_once_at_every_width(self, client):
        end = header_region(client, ".navbar-end")

        assert len(end.select("[data-toggle-theme]")) == 1
        for element in [end, *end.find_all(True)]:
            classes = element.get("class") or []
            assert "mvp-mobile-only" not in classes
            assert "mvp-desktop-only" not in classes


def _class_list(html, marker):
    """Return the class list of the first element whose class attribute has ``marker``."""
    match = re.search(rf'class="((?:[^"]*\s)?{re.escape(marker)}(?:\s[^"]*)?)"', html)
    assert match is not None, f"no element carrying {marker!r} rendered"
    return match.group(1).split()


class TestHeaderAndDockBackground:
    """The header and the dock take their background from MVP_CONFIG (#422)."""

    @pytest.mark.django_db
    def test_the_header_renders_the_configured_class(self, client, monkeypatch):
        monkeypatch.setitem(MVP_CONFIG["layout"]["navbar"], "class", "bg-base-300")
        header = _class_list(client.get("/").content.decode(), "mvp-header")
        assert "bg-base-300" in header

    @pytest.mark.django_db
    def test_the_dock_renders_the_configured_class(self, client, monkeypatch):
        monkeypatch.setitem(MVP_CONFIG["layout"]["dock"], "class", "bg-base-300")
        soup = BeautifulSoup(client.get("/").content.decode(), "html.parser")
        dock = soup.select_one("nav.dock")["class"]
        assert "bg-base-300" in dock
        # A theme recolours the dock through its own class, whatever background is set.
        assert "mvp-dock" in dock

    @pytest.mark.django_db
    def test_the_dock_takes_the_package_default_when_the_setting_is_absent(
        self, client, settings
    ):
        assert "dock" not in settings.MVP_CONFIG["layout"]
        soup = BeautifulSoup(client.get("/").content.decode(), "html.parser")
        settings.MVP_CONFIG = {}
        packaged = runpy.run_path(str(Path(mvp.config.__file__)))["MVP_CONFIG"]
        expected = packaged["layout"]["dock"]["class"].split()
        assert set(expected) <= set(soup.select_one("nav.dock")["class"])

    @pytest.mark.django_db
    def test_a_header_class_attribute_replaces_the_setting_on_the_component(self):
        soup = BeautifulSoup(_render("tests/header_class_override.html"), "html.parser")
        classes = soup.select_one("div")["class"]

        assert "bg-base-200" in classes
        assert MVP_CONFIG["layout"]["navbar"]["class"] not in classes


class TestRegionsCarryAClassAThemeCanTarget:
    """A theme recolours a region through a selector on the region's class.

    The background class beside it comes from a setting or an attribute, and a
    project that names its own replaces the packaged one. The class a theme
    selects on has to be there either way.
    """

    @pytest.mark.django_db
    def test_the_sidebar_footer_keeps_its_class_under_a_passed_background(self):
        soup = BeautifulSoup(_render("tests/sidebar_footer_bg.html"), "html.parser")
        footer = soup.select_one(".mvp-sidebar-footer")
        assert footer is not None
        assert "bg-primary" in footer["class"]

    @pytest.mark.django_db
    def test_a_passed_background_replaces_the_sidebar_footers_own(self):
        soup = BeautifulSoup(_render("tests/sidebar_footer.html"), "html.parser")
        default = set(soup.select_one(".mvp-sidebar-footer")["class"])
        soup = BeautifulSoup(_render("tests/sidebar_footer_bg.html"), "html.parser")
        passed = set(soup.select_one(".mvp-sidebar-footer")["class"])
        assert default - passed, "the footer's own background class must give way"
        assert passed - default == {"bg-primary"}


class TestShellRendersConfig:
    @pytest.mark.django_db
    def test_default_collapse_is_offcanvas(self, client):
        content = client.get("/").content.decode()
        assert "mvp-sidebar--icons" not in content

    @pytest.mark.django_db
    def test_navbar_widgets_render_from_config(self, client):
        content = client.get("/").content.decode()
        # theme controller marker
        theme_pos = content.find("data-toggle-theme")
        assert theme_pos != -1, "theme controller widget must render in navbar"
        # language switcher marker (set_language form from actions.language-switcher)
        lang_pos = content.find('name="language"')
        assert lang_pos != -1, "language switcher widget must render in navbar"
        assert theme_pos < lang_pos, "widgets must render in configured order"


class TestPackagedHeaderActions:
    @pytest.mark.django_db
    def test_the_default_header_draws_the_theme_cycle_and_the_language_dialog(
        self, client, monkeypatch, settings
    ):
        settings.MVP_CONFIG = {}
        packaged = runpy.run_path(str(Path(mvp.config.__file__)))["MVP_CONFIG"]
        monkeypatch.setitem(
            MVP_CONFIG["layout"]["navbar"],
            "actions",
            packaged["layout"]["navbar"]["actions"],
        )

        soup = BeautifulSoup(client.get("/").content.decode(), "html.parser")

        assert soup.select_one("[data-theme-cycle]") is not None
        assert soup.select_one("[data-toggle-theme]") is None
        assert soup.select_one('button[aria-label="Select a language"]') is not None
        assert soup.select_one("dialog#languageModal") is not None


class TestComponentOverrides:
    @pytest.mark.django_db
    def test_collapse_icons_component_override(self):
        html = _render("tests/sidebar_icons_override.html")
        assert "mvp-sidebar--icons" in html


class TestSidebarTitle:
    @pytest.mark.django_db
    def test_default_name_is_the_site_name(self, client, monkeypatch):
        monkeypatch.setitem(MVP_CONFIG, "site_name", "Configured Name")
        soup = BeautifulSoup(client.get("/").content.decode(), "html.parser")

        name = soup.select_one(".mvp-sidebar-header .mvp-brand-name")

        assert name.get_text(strip=True) == "Configured Name"

    @pytest.mark.django_db
    def test_title_component_override(self):
        soup = BeautifulSoup(
            _render("tests/sidebar_title_override.html"), "html.parser"
        )

        name = soup.select_one(".mvp-sidebar-header .mvp-brand-name")

        assert name.get_text(strip=True) == "Acme Admin"
        assert "mvpl-rail-hide" in name["class"]


class TestAnnouncementBlock:
    @pytest.mark.django_db
    def test_default_renders_nothing(self, client):
        content = client.get("/").content.decode()
        body_start = content.index("<body>") + len("<body>")
        shell_start = content.index('<div class="contents"')
        assert content[body_start:shell_start].strip() == ""

    @pytest.mark.django_db
    def test_block_override_renders_before_the_app_shell(self):
        html = _render("tests/announcement_override.html")
        announcement_pos = html.find("announcement-banner-content")
        shell_pos = html.find('id="mvp-app"')
        assert announcement_pos != -1, "block override must render"
        assert shell_pos != -1
        assert announcement_pos < shell_pos, (
            "the announcement block must render outside (before) the app "
            "shell so it scrolls away independently of the sticky header"
        )


class TestFullPageFill:
    def test_page_fill_marks_itself_for_the_shell(self):
        html = _render("tests/page_fill.html")
        assert "mvp-page-fill" in html

    @pytest.mark.django_db
    def test_an_ordinary_page_carries_no_marker(self, client):
        content = client.get("/").content.decode()
        assert "mvp-page-fill" not in content


def _soup(html):
    return BeautifulSoup(html, "html.parser")


class TestTheShellIsOneLayout:
    """The shell is one django-mvp-layout layout arranged by the layout code.

    FR-001, FR-002.
    """

    @pytest.mark.django_db
    def test_the_page_draws_one_layout_root_with_the_configured_code(self, client):
        roots = _soup(client.get("/").content.decode()).select(".mvpl")

        assert [root.get("id") for root in roots] == ["mvp-app"]
        assert roots[0]["data-mvpl-view"] == MVP_CONFIG["layout"]["view"]

    @pytest.mark.django_db
    def test_the_default_code_holds_the_left_sidebar_full_height(self, client):
        root = _soup(client.get("/").content.decode()).select_one("#mvp-app")

        assert root["data-mvpl-view"] == "lHh LpR lff"
        assert root.has_attr("data-mvpl-header-fixed")
        assert root.has_attr("data-mvpl-left-fixed")
        assert root.has_attr("data-mvpl-right-fixed")

    @pytest.mark.django_db
    def test_another_configured_code_is_what_renders(self, client, monkeypatch):
        monkeypatch.setitem(MVP_CONFIG["layout"], "view", "hhh lpr fFf")

        root = _soup(client.get("/").content.decode()).select_one("#mvp-app")

        assert root["data-mvpl-view"] == "hhh lpr fFf"
        assert root.has_attr("data-mvpl-footer-fixed")
        assert not root.has_attr("data-mvpl-header-fixed")

    @pytest.mark.django_db
    def test_no_page_draws_the_old_drawer_shell(self, client):
        content = client.get("/").content.decode()
        soup = _soup(content)

        assert not soup.select(".drawer, .drawer-side, .drawer-content")
        assert "mvp-app-layout-config" not in content

    @pytest.mark.django_db
    def test_the_page_area_holds_the_content(self, client):
        soup = _soup(client.get("/").content.decode())

        assert soup.select_one("#mvp-app .mvpl-page") is not None


class TestTheLeftSidebarCarriesItsSettings:
    """Each ``layout.sidebar`` option is on the left ``aside`` (FR-006)."""

    @pytest.mark.django_db
    def test_the_defaults_are_drawn(self, client):
        aside = _soup(client.get("/").content.decode()).select_one(
            "aside.mvpl-sidebar.mvp-sidebar"
        )

        assert aside["data-mvpl-side"] == "left"
        assert aside["data-mvpl-collapse"] == "offcanvas"
        assert aside["data-mvpl-breakpoint"] == "lg"
        assert aside["data-mvpl-behavior"] == "auto"
        assert "--mvpl-w: 16.25rem" in aside["style"]
        assert aside["data-mvpl-persist"] == "mvp-sidebar"

    @pytest.mark.django_db
    def test_each_option_is_what_the_setting_says(self, client, monkeypatch):
        sidebar = MVP_CONFIG["layout"]["sidebar"]
        monkeypatch.setitem(sidebar, "collapse", "icons")
        monkeypatch.setitem(sidebar, "breakpoint", "xl")
        monkeypatch.setitem(sidebar, "behavior", "docked")
        monkeypatch.setitem(sidebar, "width", "20rem")

        aside = _soup(client.get("/").content.decode()).select_one(
            "aside.mvpl-sidebar.mvp-sidebar"
        )

        assert aside["data-mvpl-collapse"] == "icons"
        assert aside["data-mvpl-breakpoint"] == "xl"
        assert aside["data-mvpl-behavior"] == "docked"
        assert "--mvpl-w: 20rem" in aside["style"]
        assert "mvp-sidebar--icons" in aside["class"]

    @pytest.mark.django_db
    def test_collapse_none_draws_it_open_despite_a_closed_cookie(
        self, client, monkeypatch
    ):
        monkeypatch.setitem(MVP_CONFIG["layout"]["sidebar"], "collapse", "none")
        client.cookies["mvpl-mvp-sidebar"] = "closed"

        aside = _soup(client.get("/").content.decode()).select_one(
            "aside.mvpl-sidebar.mvp-sidebar"
        )

        assert aside["data-mvpl-state"] == "open"


class TestTheWrapperKeepsTheShellsResponsiveClasses:
    """``data-mvp-breakpoint`` and ``data-mvp-collapse`` sit on a wrapper (ADR 0048)."""

    @staticmethod
    def wrapper(client):
        soup = _soup(client.get("/").content.decode())
        return soup.select_one("[data-mvp-breakpoint]")

    @pytest.mark.django_db
    def test_the_defaults_name_the_sidebars_breakpoint_and_collapse(self, client):
        wrapper = self.wrapper(client)

        assert wrapper["data-mvp-breakpoint"] == "lg"
        assert wrapper["data-mvp-collapse"] == "offcanvas"
        assert wrapper.select_one("#mvp-app") is not None
        assert wrapper.select_one("nav.dock") is not None

    @pytest.mark.django_db
    def test_the_wrapper_is_the_scope_of_the_shells_alpine_directives(self, client):
        assert self.wrapper(client).has_attr("x-data")

    @pytest.mark.django_db
    def test_an_overlay_sidebar_has_no_breakpoint(self, client, monkeypatch):
        monkeypatch.setitem(MVP_CONFIG["layout"]["sidebar"], "behavior", "overlay")

        assert self.wrapper(client)["data-mvp-breakpoint"] == "never"


def _sidebar_aside_tag(html):
    """Extract the opening ``<aside>`` tag of the app sidebar."""
    match = re.search(
        r"<aside[^>]*class=\"mvpl-sidebar[^\"]*mvp-sidebar[^>]*>", html, re.S
    )
    return match.group(0) if match else None


class TestSidebarHtmxBoost:
    @pytest.mark.django_db
    def test_no_boost_attribute_by_default(self, client):
        aside = _sidebar_aside_tag(client.get("/").content.decode())
        assert aside is not None, "the app sidebar must render"
        assert 'hx-boost="true"' not in aside

    @pytest.mark.django_db
    def test_config_enables_the_boost_attribute(self, client, monkeypatch):
        monkeypatch.setitem(MVP_CONFIG["layout"]["sidebar"], "boost", True)
        aside = _sidebar_aside_tag(client.get("/").content.decode())
        assert aside is not None
        assert 'hx-boost="true"' in aside

    @pytest.mark.django_db
    def test_boost_component_override(self):
        aside = _sidebar_aside_tag(_render("tests/sidebar_boost_override.html"))
        assert aside is not None
        assert 'hx-boost="true"' in aside
