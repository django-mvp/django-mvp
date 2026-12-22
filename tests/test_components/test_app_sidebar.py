"""Tests for ``<c-app.sidebar>``'s choice of menu and its back link.

Source: mvp/templates/cotton/app/sidebar/index.html and back.html
"""

import pytest
from bs4 import BeautifulSoup
from django.contrib.auth.models import AnonymousUser
from django.contrib.sites.models import Site
from django.contrib.sites.shortcuts import get_current_site
from django.template import engines
from django.template.loader import render_to_string
from django.test import RequestFactory, override_settings
from django.urls import resolve
from django_cotton.compiler_regex import CottonCompiler
from flex_menu import Menu, MenuItem

from mvp.config import MVP_CONFIG
from mvp.mounted import MountedApp
from tests.testapp_mounted.menus import TestappMountedMenu

SITE_NAME = "example.com"


def render_sidebar(markup, path="/mounted/", **context):
    """Render Cotton ``markup`` on a request served for ``path``."""
    request = RequestFactory().get(path)
    request.user = AnonymousUser()
    request.resolver_match = resolve(path, urlconf="tests.urls_mounted")
    request.site = Site.objects.get_current()
    template = engines["django"].from_string(CottonCompiler().process(markup))
    html = template.render(context, request=request)
    return BeautifulSoup(html, "html.parser")


def sidebar_labels(soup):
    """The text of the brand link, then every link in a menu, in order.

    The footer's buttons are left out: they are not navigation.
    """
    links = soup.select("aside.mvp-sidebar a.mvp-sidebar-brand, aside.mvp-sidebar ul a")
    return [a.get_text(" ", strip=True) for a in links]


def menu_hrefs(soup):
    """Where every link in a menu goes. Under Cotton's context isolation the
    menu renderer's own item labels are empty, so this is what proves which
    menu was drawn."""
    return [a["href"] for a in soup.select("aside.mvp-sidebar ul a")]


def back_link(soup):
    """The sidebar's back link, or ``None``."""
    return soup.select_one("aside.mvp-sidebar a[data-back-link]")


@pytest.mark.django_db
@pytest.mark.urls("tests.urls_mounted")
class TestSidebarMenuChoice:
    def test_no_menu_and_no_app_draws_app_menu(self):
        soup = render_sidebar("<c-app.sidebar />", path="/layout/")

        labels = sidebar_labels(soup)

        assert "Home" in labels
        assert "Theme" in labels
        assert back_link(soup) is None

    def test_explicit_menu_draws_that_menu_and_no_back_link_on_an_app_page(self):
        soup = render_sidebar('<c-app.sidebar menu="TestappMountedMenu" />')

        labels = sidebar_labels(soup)

        assert "Mounted Index" in labels
        assert "Home" not in labels
        assert back_link(soup) is None

    def test_resolved_menu_and_app_draw_the_menu_under_a_back_link(self):
        soup = render_sidebar("<c-app.sidebar />")

        labels = sidebar_labels(soup)

        assert SITE_NAME in labels[1]
        assert labels[2:] == ["Mounted Index", "Mounted Detail"]
        assert "Home" not in labels

    def test_explicit_menu_beats_the_resolved_pair(self):
        soup = render_sidebar('<c-app.sidebar menu="AppMenu" />')

        assert "Home" in sidebar_labels(soup)
        assert "Mounted Index" not in sidebar_labels(soup)

    def test_menu_with_nothing_visible_draws_the_back_link_alone(self):
        hidden = Menu(
            "HiddenMenu",
            children=[
                MenuItem(name="hidden", view_name="testapp_mounted:index", check=False)
            ],
        )
        app = MountedApp(name="Hidden", icon="box", menu=hidden, urls=[], landing="x")

        soup = render_sidebar("<c-app.sidebar />", mounted_menu=hidden, mounted_app=app)

        labels = sidebar_labels(soup)
        assert len(labels) == 2
        assert SITE_NAME in labels[1]
        assert back_link(soup) is not None

    def test_sidebar_still_draws_one_navigation_landmark_beside_a_back_link(self):
        soup = render_sidebar("<c-app.sidebar />")

        landmarks = soup.find_all(
            lambda tag: tag.name == "nav" or tag.get("role") == "navigation"
        )
        named = soup.find_all("nav", attrs={"aria-label": TestappMountedMenu.name})

        assert len(landmarks) == 1
        assert landmarks == named


@pytest.mark.django_db
@pytest.mark.urls("tests.urls_mounted")
class TestSidebarUnderContextIsolation:
    @override_settings(COTTON_ISOLATE_BY_DEFAULT=True)
    def test_an_app_page_still_draws_the_menu_and_the_back_link(self):
        soup = render_sidebar("<c-app.sidebar />")

        assert menu_hrefs(soup) == ["/", "/mounted/", "/mounted/detail/"]
        assert back_link(soup)["href"] == "/"

    @override_settings(COTTON_ISOLATE_BY_DEFAULT=True)
    def test_a_host_page_still_draws_the_app_menu_with_no_back_link(self):
        soup = render_sidebar("<c-app.sidebar />", path="/layout/")

        assert "/layout/" in menu_hrefs(soup)
        assert "/mounted/" not in menu_hrefs(soup)
        assert back_link(soup) is None

    @override_settings(COTTON_ISOLATE_BY_DEFAULT=True)
    def test_menu_entries_keep_their_labels(self):
        isolated = sidebar_labels(render_sidebar("<c-app.sidebar />"))

        with override_settings(COTTON_ISOLATE_BY_DEFAULT=False):
            shared = sidebar_labels(render_sidebar("<c-app.sidebar />"))

        assert "Mounted Index" in isolated
        assert isolated == shared

    @override_settings(COTTON_ISOLATE_BY_DEFAULT=True)
    def test_the_shell_still_draws_the_sidebar_it_is_given(self):
        soup = render_sidebar("<c-layout><c-app.sidebar /></c-layout>")

        assert "Mounted Index" in sidebar_labels(soup)


@pytest.mark.django_db
@pytest.mark.urls("tests.urls_mounted")
class TestSidebarBackLink:
    def render(self, **context):
        return render_sidebar(
            "<c-app.sidebar {{ extra }} />".replace(
                "{{ extra }}", context.pop("extra", "")
            ),
            **context,
        )

    def test_label_reads_back_to_the_site_name(self):
        assert SITE_NAME in back_link(self.render()).get_text(" ", strip=True)

    def test_link_goes_to_the_brand_url(self):
        soup = self.render(extra='brand-url="/home-page/"')

        assert back_link(soup)["href"] == "/home-page/"
        assert soup.select_one("a.mvp-sidebar-brand")["href"] == "/home-page/"

    def test_link_goes_to_the_site_root_by_default(self):
        assert back_link(self.render())["href"] == "/"

    def test_the_label_is_hidden_in_the_rail(self):
        label = back_link(self.render()).select_one("span")

        assert "mvpl-rail-hide" in label["class"]

    def test_link_is_named_by_its_label_when_the_rail_hides_the_text(self):
        link = back_link(self.render())

        assert SITE_NAME in link["aria-label"]
        assert link["aria-label"] == link.get_text(" ", strip=True)

    def test_configured_site_name_wins_over_the_site_record(self, monkeypatch):
        from mvp.config import MVP_CONFIG

        monkeypatch.setitem(MVP_CONFIG, "site_name", "FairDM")

        assert "FairDM" in back_link(self.render())["aria-label"]

    def test_site_name_is_escaped_once(self, monkeypatch):
        from mvp.config import MVP_CONFIG

        monkeypatch.setitem(MVP_CONFIG, "site_name", "R&D <Lab>")
        html = str(self.render())

        assert "R&amp;D &lt;Lab&gt;" in html
        assert "&amp;amp;" not in html

    def test_no_site_name_never_reads_back_to_alone(self, monkeypatch):
        from mvp.config import MVP_CONFIG

        monkeypatch.setitem(MVP_CONFIG, "site_name", "")
        Site.objects.filter(pk=Site.objects.get_current().pk).update(name="")
        Site.objects.clear_cache()

        label = back_link(self.render()).get_text(" ", strip=True)

        assert label
        assert back_link(self.render())["aria-label"] == label


@pytest.mark.django_db
class TestSidebarHeader:
    @staticmethod
    def header(client):
        soup = BeautifulSoup(client.get("/").content.decode(), "html.parser")
        header = soup.select_one("aside.mvp-sidebar .mvpl-header.mvp-sidebar-header")
        assert header is not None
        return header

    def test_the_brand_row_holds_the_mark_and_the_close_toggle(self, client):
        row = self.header(client).select_one(".mvp-sidebar-brand-row")

        assert row is not None
        assert row.select_one("a.mvp-sidebar-brand .mvp-brand-icon") is not None
        assert row.select_one('button.mvp-sidebar-toggle[data-mvpl-toggle="left"]')

    def test_the_actions_row_draws_the_same_components_as_the_header(self, client):
        soup = BeautifulSoup(client.get("/").content.decode(), "html.parser")
        in_header = soup.select_one(".navbar-end .mvp-header-actions")
        in_sidebar = self.header(client).select_one(".mvp-sidebar-actions")

        assert in_sidebar is not None
        assert len(in_sidebar.select("[data-toggle-theme]")) == 1
        assert [button.name for button in in_sidebar.find_all(recursive=False)] == [
            button.name for button in in_header.find_all(recursive=False)
        ]

    def test_no_actions_draw_no_actions_row(self, client, monkeypatch):
        monkeypatch.setitem(MVP_CONFIG["layout"]["navbar"], "actions", [])

        assert self.header(client).select_one(".mvp-sidebar-actions") is None

    def test_a_project_mark_is_drawn_in_the_brand_row(self, client, settings, tmp_path):
        mark = tmp_path / "cotton" / "mvp" / "brand" / "mark.html"
        mark.parent.mkdir(parents=True)
        mark.write_text('<span class="project-mark">Our logo</span>')
        settings.TEMPLATES = [{**settings.TEMPLATES[0], "DIRS": [tmp_path]}]

        assert self.header(client).select_one("a.mvp-sidebar-brand .project-mark")


SUBTITLE_MARKUP = """
<c-app.sidebar.header>
  <c-slot name="subtitle"><button type="button" id="switcher">Team</button></c-slot>
</c-app.sidebar.header>
"""


@pytest.mark.django_db
class TestSidebarSubtitle:
    @staticmethod
    def header(client):
        soup = BeautifulSoup(client.get("/").content.decode(), "html.parser")
        return soup.select_one("aside.mvp-sidebar .mvp-sidebar-header")

    @staticmethod
    def project_component(settings, tmp_path):
        component = tmp_path / "cotton" / "project" / "switcher.html"
        component.parent.mkdir(parents=True)
        component.write_text('<button type="button" id="switcher">Team</button>')
        settings.TEMPLATES = [{**settings.TEMPLATES[0], "DIRS": [tmp_path]}]

    def test_a_slot_is_drawn_under_the_brand_row_outside_the_home_link(self):
        header = render_sidebar(SUBTITLE_MARKUP).select_one(".mvp-sidebar-header")
        control = header.select_one("#switcher")

        assert control is not None
        assert control.find_parent("a") is None
        assert control.find_parent(class_="mvp-sidebar-brand-row") is None
        assert header.select_one(".mvp-sidebar-brand-row").find_next(id="switcher")

    def test_the_name_and_icon_stay_inside_the_one_home_link(self):
        header = render_sidebar(SUBTITLE_MARKUP).select_one(".mvp-sidebar-header")
        links = header.select("a")

        assert len(links) == 1
        assert links[0].select_one(".mvp-brand-icon") is not None
        assert links[0].select_one(".mvp-brand-name") is not None
        assert links[0]["href"] == "/"

    def test_the_setting_names_the_component_drawn_when_the_slot_is_empty(
        self, client, settings, tmp_path, monkeypatch
    ):
        self.project_component(settings, tmp_path)
        monkeypatch.setitem(
            MVP_CONFIG["layout"]["sidebar"], "subtitle", "project.switcher"
        )
        header = self.header(client)
        control = header.select_one("#switcher")

        assert control is not None
        assert control.find_parent("a") is None
        assert len(header.select("#switcher")) == 1

    def test_the_slot_wins_over_the_setting(self, settings, tmp_path, monkeypatch):
        self.project_component(settings, tmp_path)
        monkeypatch.setitem(
            MVP_CONFIG["layout"]["sidebar"], "subtitle", "project.switcher"
        )
        header = render_sidebar(
            '<c-app.sidebar.header><c-slot name="subtitle">'
            '<i id="own">Own</i></c-slot></c-app.sidebar.header>'
        )

        assert header.select_one("#own") is not None
        assert header.select_one("#switcher") is None

    def test_neither_slot_nor_setting_draws_nothing_extra(self, client):
        header = self.header(client)

        assert header.select_one(".mvp-sidebar-subtitle") is None

    def test_a_blank_slot_draws_nothing_extra(self):
        header = render_sidebar(
            '<c-app.sidebar.header><c-slot name="subtitle">  </c-slot>'
            "</c-app.sidebar.header>"
        )

        assert header.select_one(".mvp-sidebar-subtitle") is None

    def test_the_rail_hides_the_subtitle(self):
        header = render_sidebar(SUBTITLE_MARKUP).select_one(".mvp-sidebar-header")

        assert "mvpl-rail-hide" in header.select_one(".mvp-sidebar-subtitle")["class"]


@pytest.mark.django_db
class TestSidebarRememberedState:
    """Each sidebar is drawn as its own cookie left it, from the first paint."""

    LEFT = "aside.mvpl-sidebar.mvp-sidebar"
    RIGHT = "aside.mvpl-sidebar.mvp-secondary-sidebar"

    @staticmethod
    def page(cookies=None, **headers):
        """The shell's page with a right sidebar, drawn for a visitor's cookies."""
        request = RequestFactory().get("/", HTTP_HOST="testserver", **headers)
        request.COOKIES.update(cookies or {})
        request.user = AnonymousUser()
        request.site = get_current_site(request)
        html = render_to_string("tests/secondary_sidebar.html", request=request)
        return BeautifulSoup(html, "html.parser")

    def states(self, soup):
        """The left and right sidebars' ``data-mvpl-state``."""
        return (
            soup.select_one(self.LEFT)["data-mvpl-state"],
            soup.select_one(self.RIGHT)["data-mvpl-state"],
        )

    def test_neither_cookie_draws_both_sidebars_by_their_defaults(self):
        left, right = self.states(self.page())

        assert (left, right) == ("open", "open")

    def test_a_closed_left_cookie_closes_only_the_left_sidebar(self):
        default_right = self.states(self.page())[1]

        left, right = self.states(self.page({"mvpl-mvp-sidebar": "closed"}))

        assert left == "closed"
        assert right == default_right

    def test_a_closed_right_cookie_closes_only_the_right_sidebar(self):
        left, right = self.states(self.page({"mvpl-mvp-secondary-sidebar": "closed"}))

        assert (left, right) == ("open", "closed")

    def test_a_boosted_request_agrees_with_the_cookies(self):
        cookies = {"mvpl-mvp-sidebar": "closed", "mvpl-mvp-secondary-sidebar": "open"}

        soup = self.page(cookies, HTTP_HX_REQUEST="true")

        assert self.states(soup) == ("closed", "open")


@pytest.mark.django_db
class TestSidebarPanelAreas:
    """The panel is a header, a body and a footer, and only the body scrolls."""

    @staticmethod
    def sidebar(client):
        soup = BeautifulSoup(client.get("/").content.decode(), "html.parser")
        return soup.select_one("aside.mvp-sidebar")

    def test_the_panel_holds_its_header_body_and_footer_in_order(self, client):
        panel = self.sidebar(client).select_one(".mvpl-panel")

        areas = [child["class"] for child in panel.find_all(recursive=False)]

        assert "HbF" in panel["class"]
        names = [next(c for c in cl if c.startswith("mvpl-")) for cl in areas]
        assert names == ["mvpl-header", "mvpl-body", "mvpl-footer"]

    def test_only_the_body_scrolls(self, client):
        panel = self.sidebar(client).select_one(".mvpl-panel")

        header, _, footer = panel.find_all(recursive=False)

        for area in (header, footer):
            assert not [c for c in area["class"] if c.startswith("overflow-")]

    def test_the_brand_row_holds_the_only_toggle_that_closes_the_sidebar(self, client):
        aside = self.sidebar(client)
        toggles = aside.select("button[data-mvpl-toggle='left']")

        assert len(toggles) == 1
        assert toggles[0].find_parent(class_="mvpl-header") is not None
