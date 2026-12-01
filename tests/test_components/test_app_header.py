"""Tests for the app header's layout (issue #333).

The header reads left to right as "where you are, then what you can do": the
sidebar toggle, the site icon and the breadcrumb trail at the leading edge, the
actions at the trailing edge. The trail used to open the page body instead, on a
row of its own directly above a heading that repeated its last crumb.

Asserted against rendered markup rather than against a screenshot: the questions
here are which element exists, where it sits in the tree, and which classes it
carries, and all three fail loudly in HTML.
"""

import pytest
from django.contrib.auth.models import AnonymousUser
from django.contrib.sites.models import Site
from django.test import RequestFactory

from mvp.config import MVP_CONFIG
from mvp.fixtures import _beautiful_soup

# A demo page that declares a trail (DemoTemplateView.get_breadcrumbs), and one
# that declares none (the home view renders the landing/dashboard templates).
PAGE_WITH_TRAIL = "/layout/"
PAGE_WITHOUT_TRAIL = "/"


def _soup(client, url):
    return _beautiful_soup()(client.get(url).content.decode(), "html.parser")


@pytest.fixture
def header(cotton_render_string_soup):
    """Render ``<c-app.header>`` on its own, as it is configured at the time."""

    def render():
        request = RequestFactory().get(PAGE_WITH_TRAIL)
        request.user = AnonymousUser()
        return cotton_render_string_soup(
            '<c-layout.header class="mvp-header"><c-app.header /></c-layout.header>',
            context={"mvp_config": MVP_CONFIG, "request": request},
        )

    return render


@pytest.mark.django_db
class TestTheTrailLivesInTheHeader:
    def test_the_trail_renders_inside_the_header(self, client):
        soup = _soup(client, PAGE_WITH_TRAIL)
        trail = soup.find("nav", class_="mvp-crumbs")
        assert trail is not None, "a page declaring breadcrumbs must render a trail"
        assert trail.find_parent(class_="mvp-header") is not None, (
            "the trail belongs to the app header, not the page body"
        )

    def test_a_page_with_no_crumbs_renders_no_landmark(self, client):
        soup = _soup(client, PAGE_WITHOUT_TRAIL)
        assert soup.find("nav", class_="mvp-crumbs") is None


@pytest.mark.django_db
class TestTheHeaderLeadingEdge:
    def test_the_site_icon_links_home_and_gives_way_to_an_open_sidebar(self, header):
        brand = header().find("a", class_="mvp-navbar-brand")

        assert brand is not None
        assert brand["href"] == "/"
        assert brand["data-mvpl-when"] == "left-closed"


@pytest.mark.django_db
class TestTheLeftToggleGivesWayToTheOpenSidebar:
    def test_the_header_toggle_shows_only_while_the_left_sidebar_is_closed(
        self, header
    ):
        toggle = header().select_one("button[data-mvpl-toggle='left']")

        assert toggle is not None
        assert toggle["data-mvpl-when"] == "closed"


@pytest.mark.django_db
class TestTheRightSidebarToggle:
    def test_the_header_draws_the_button_hidden_and_labelled(self, header):
        toggle = header().select_one("button[data-mvpl-toggle='right']")

        assert toggle is not None
        assert toggle.has_attr("hidden")
        label = str(MVP_CONFIG["layout"]["secondary_sidebar"]["label"])
        assert label in (toggle.get("aria-label") or toggle.get_text())


@pytest.mark.django_db
class TestTheSidebarToggleOnMobile:
    def _toggle(self, header):
        toggle = header().select_one(
            '.navbar-start button[data-mvpl-toggle="left"][data-mvpl-when="closed"]'
        )
        assert toggle is not None
        return toggle

    def test_the_toggle_gives_way_below_the_breakpoint_by_default(self, header):
        assert "mvp-desktop-only" in self._toggle(header).get("class", [])

    def test_the_toggle_is_not_tied_to_the_desktop_when_the_setting_is_on(
        self, header, monkeypatch
    ):
        monkeypatch.setitem(
            MVP_CONFIG["layout"]["navbar"]["mobile"], "sidebar_toggle", True
        )
        assert "mvp-desktop-only" not in self._toggle(header).get("class", [])

    def test_the_dock_still_carries_a_toggle_when_the_header_gives_its_own_up(
        self, client
    ):
        soup = _soup(client, PAGE_WITH_TRAIL)
        assert soup.find(class_="dock").select_one("button[data-mvpl-toggle='left']")


@pytest.mark.django_db
class TestTheHeaderActionsHoldTheThemeControl:
    def test_the_theme_control_is_drawn_once_with_its_binding(self, header):
        actions = header().select_one(".mvp-header-actions")

        assert actions is not None
        assert len(actions.select("[data-toggle-theme]")) == 1


@pytest.mark.django_db
class TestTheHeaderShowsWhenHtmxIsWorking:
    def test_the_header_draws_the_indicator(self, header):
        indicator = header().find(id="mvp-htmx-indicator")

        assert indicator is not None
        assert indicator.find_parent(class_="mvp-header") is not None
        assert indicator["aria-hidden"] == "true"


@pytest.mark.django_db
class TestTheBrandMark:
    """The mark draws the icon and a name, and a project's own template replaces it."""

    TITLE = "Example Portal"

    @staticmethod
    def name_in_header(client):
        soup = _soup(client, PAGE_WITHOUT_TRAIL)
        name = soup.select_one(".navbar-start .mvp-navbar-brand .mvp-brand-name")
        assert name is not None
        return name

    def test_the_mark_draws_the_icon_and_the_sidebar_title(self, client, monkeypatch):
        monkeypatch.setitem(MVP_CONFIG["layout"]["sidebar"], "title", self.TITLE)

        brand = _soup(client, PAGE_WITHOUT_TRAIL).select_one(
            ".navbar-start .mvp-navbar-brand"
        )

        assert brand.select_one(".mvp-brand-icon img") is not None
        assert self.name_in_header(client).get_text(strip=True) == self.TITLE

    def test_no_title_falls_back_to_the_configured_site_name(self, client, monkeypatch):
        monkeypatch.setitem(MVP_CONFIG["layout"]["sidebar"], "title", None)
        monkeypatch.setitem(MVP_CONFIG, "site_name", "Configured Name")

        assert self.name_in_header(client).get_text(strip=True) == "Configured Name"

    def test_no_site_name_falls_back_to_the_current_sites_name(
        self, client, monkeypatch
    ):
        monkeypatch.setitem(MVP_CONFIG["layout"]["sidebar"], "title", None)
        monkeypatch.setitem(MVP_CONFIG, "site_name", None)

        assert (
            self.name_in_header(client).get_text(strip=True)
            == Site.objects.get_current().name
        )

    def test_a_project_template_replaces_the_mark(self, client, settings, tmp_path):
        mark = tmp_path / "cotton" / "mvp" / "brand" / "mark.html"
        mark.parent.mkdir(parents=True)
        mark.write_text('<span class="project-mark">Our logo</span>')
        engine = {**settings.TEMPLATES[0], "DIRS": [tmp_path]}
        settings.TEMPLATES = [engine]

        soup = _soup(client, PAGE_WITHOUT_TRAIL)

        assert soup.select_one(".navbar-start .mvp-navbar-brand .project-mark")


@pytest.mark.django_db
class TestTheTrailsBoxShrinksWithTheHeader:
    """The trail folds in a box that can shrink (FR-026), so it must be one."""

    def test_the_trails_box_may_shrink_below_its_content(self, client):
        soup = _soup(client, PAGE_WITH_TRAIL)

        box = soup.select_one(".mvp-header .navbar-start")

        assert "min-w-0" in box["class"]
        assert box.select_one("nav.mvp-crumbs") is not None

    def test_every_step_is_drawn_in_the_html(self, client):
        soup = _soup(client, PAGE_WITH_TRAIL)

        trail = soup.select_one(".mvp-header nav.mvp-crumbs")

        steps = trail.select("li[data-mvp-crumb]")
        assert len(steps) >= 2
        assert steps[-1].select_one("[aria-current='page']") is not None
