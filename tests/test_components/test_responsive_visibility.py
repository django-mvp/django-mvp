"""The header's sidebar toggle and site icon follow the sidebar's visibility.

Checked in a real browser.

The governed region (mvp/templates/cotton/app/navbar.html) is the header's
sidebar toggle button and site icon. django-mvp-layout hides each while its
sidebar is in sight, and the header's own ``mvp-desktop-only`` class takes the
toggle away below the breakpoint when ``layout.navbar.mobile.sidebar_toggle``
is off. Equivalence across breakpoints and collapse modes is not expressible
from rendered HTML, so these tests assert the **computed visibility** of each
element, which is indifferent to how visibility is achieved.

One fixture page (``tests/responsive_visibility_regions.html``, rendered by
``_RegionsView`` below) renders the full shell. The breakpoint and the
collapse mode come from ``MVP_CONFIG``, set before the page loads, and widths
are exercised by resizing the viewport.
"""

import pytest
from django.test import override_settings
from django.urls import path
from django.views.generic import TemplateView
from playwright.sync_api import expect

from mvp.config import MVP_CONFIG
from tests.conftest import requires_browser

pytestmark = [pytest.mark.e2e, requires_browser, pytest.mark.django_db]

VIEWPORT_HEIGHT = 900

#: Breakpoint name -> Tailwind min-width in px.
#: Mirrors BREAKPOINT_WIDTHS in mvp/templatetags/mvp.py.
REAL_BREAKPOINTS = {"sm": 640, "md": 768, "lg": 1024, "xl": 1280, "2xl": 1536}

#: The first, the default and the last breakpoint. Every breakpoint takes the
#: same rule through the same stylesheet, so the ends and the default cover it.
SAMPLED_BREAKPOINTS = {name: REAL_BREAKPOINTS[name] for name in ("sm", "lg", "2xl")}


class _RegionsView(TemplateView):
    """Renders the shell fixture.

    Scoped to this test module rather than added to the demo's own routes.
    """

    template_name = "tests/responsive_visibility_regions.html"


def _regions_urlconf():
    """The project's own urlconf with the fixture route prepended.

    Prepending rather than replacing keeps ``mvp.urls`` mounted.
    """
    from importlib import import_module

    from django.conf import settings

    base_urlpatterns = import_module(settings.ROOT_URLCONF).urlpatterns
    route = path(
        "responsive-visibility-regions/", _RegionsView.as_view(), name="_regions"
    )
    return type("_URLConf", (), {"urlpatterns": [route, *base_urlpatterns]})


REGIONS_URLCONF = _regions_urlconf()


@pytest.fixture
def regions_server(live_server):
    with override_settings(ROOT_URLCONF=REGIONS_URLCONF):
        yield live_server


def _goto(page, regions_server, monkeypatch, *, bp="lg", collapse, viewport):
    sidebar = MVP_CONFIG["layout"]["sidebar"]
    monkeypatch.setitem(sidebar, "breakpoint", bp)
    monkeypatch.setitem(sidebar, "collapse", collapse)
    page.set_viewport_size({"width": viewport, "height": VIEWPORT_HEIGHT})
    page.goto(f"{regions_server.url}/responsive-visibility-regions/")


def _resize(page, viewport):
    page.set_viewport_size({"width": viewport, "height": VIEWPORT_HEIGHT})


def _display(locator):
    return locator.evaluate("el => getComputedStyle(el).display")


def _toggle(page):
    return page.locator(".navbar-start button[data-mvpl-toggle]")


def _site_icon(page):
    """The header's copy of the brand mark, distinct from the sidebar header's."""
    return page.locator("a.mvp-navbar-brand")


def _sidebar(page):
    return page.locator("aside.mvp-sidebar")


def _sidebar_header_toggle(page):
    return page.locator(".mvp-sidebar-header button.mvp-sidebar-toggle")


def _close_sidebar(page):
    page.evaluate("MvpLayout.close('mvp-app', 'left')")
    expect(_sidebar(page)).to_have_attribute("data-mvpl-state", "closed")


def _open_sidebar(page):
    page.evaluate("MvpLayout.open('mvp-app', 'left')")


@pytest.mark.usefixtures("mobile_navbar_toggle")
class TestSidebarEchoRegion:
    @pytest.mark.parametrize(("bp", "px"), SAMPLED_BREAKPOINTS.items())
    def test_both_are_drawn_below_the_breakpoint_while_the_drawer_is_shut(
        self, page, regions_server, monkeypatch, bp, px
    ):
        _goto(
            page,
            regions_server,
            monkeypatch,
            bp=bp,
            collapse="offcanvas",
            viewport=px - 1,
        )

        assert _display(_toggle(page)) != "none"
        assert _display(_site_icon(page)) != "none"

    @pytest.mark.parametrize(("bp", "px"), SAMPLED_BREAKPOINTS.items())
    def test_both_give_way_while_the_sidebar_is_open_beside_the_page(
        self, page, regions_server, monkeypatch, bp, px
    ):
        _goto(
            page, regions_server, monkeypatch, bp=bp, collapse="offcanvas", viewport=px
        )

        assert _display(_toggle(page)) == "none"
        assert _display(_site_icon(page)) == "none"

    def test_both_come_back_once_the_sidebar_is_closed(
        self, page, regions_server, monkeypatch
    ):
        _goto(
            page,
            regions_server,
            monkeypatch,
            collapse="offcanvas",
            viewport=REAL_BREAKPOINTS["lg"],
        )
        _close_sidebar(page)

        assert _display(_toggle(page)) != "none"
        assert _display(_site_icon(page)) != "none"

    def test_both_give_way_to_an_open_drawer_below_the_breakpoint(
        self, page, regions_server, monkeypatch
    ):
        _goto(
            page,
            regions_server,
            monkeypatch,
            collapse="offcanvas",
            viewport=REAL_BREAKPOINTS["lg"] - 1,
        )
        _open_sidebar(page)
        expect(_sidebar(page)).to_have_attribute("data-mvpl-overlay", "open")

        assert _display(_toggle(page)) == "none"
        assert _display(_site_icon(page)) == "none"

    def test_resizing_across_the_breakpoint_changes_what_is_drawn(
        self, page, regions_server, monkeypatch
    ):
        lg_px = REAL_BREAKPOINTS["lg"]
        _goto(
            page, regions_server, monkeypatch, collapse="offcanvas", viewport=lg_px - 1
        )
        assert _display(_toggle(page)) != "none"

        _resize(page, lg_px)

        expect(_toggle(page)).to_be_hidden()


class TestMobileSidebarToggleSetting:
    @pytest.mark.parametrize(("bp", "px"), SAMPLED_BREAKPOINTS.items())
    def test_drawn_below_the_breakpoint_by_default(
        self, page, regions_server, monkeypatch, bp, px
    ):
        _goto(
            page,
            regions_server,
            monkeypatch,
            bp=bp,
            collapse="offcanvas",
            viewport=px - 1,
        )

        assert _display(_toggle(page)) != "none"

    @pytest.mark.parametrize(("bp", "px"), SAMPLED_BREAKPOINTS.items())
    def test_hidden_below_the_breakpoint_when_switched_off(
        self, page, regions_server, monkeypatch, bp, px
    ):
        monkeypatch.setitem(
            MVP_CONFIG["layout"]["navbar"]["mobile"], "sidebar_toggle", False
        )
        _goto(
            page,
            regions_server,
            monkeypatch,
            bp=bp,
            collapse="offcanvas",
            viewport=px - 1,
        )

        assert _display(_toggle(page)) == "none"
        # the site icon is a separate control and keeps its own rule
        assert _display(_site_icon(page)) != "none"

    def test_a_closed_desktop_sidebar_can_still_be_reopened(
        self, page, regions_server, monkeypatch
    ):
        _goto(
            page,
            regions_server,
            monkeypatch,
            collapse="offcanvas",
            viewport=REAL_BREAKPOINTS["lg"],
        )
        _close_sidebar(page)

        assert _display(_toggle(page)) != "none"


@pytest.mark.usefixtures("mobile_navbar_toggle")
class TestAlwaysOpenSidebar:
    @pytest.mark.parametrize(("bp", "px"), SAMPLED_BREAKPOINTS.items())
    def test_no_toggle_is_drawn_at_or_above_the_breakpoint(
        self, page, regions_server, monkeypatch, bp, px
    ):
        _goto(page, regions_server, monkeypatch, bp=bp, collapse="none", viewport=px)

        assert _display(_sidebar_header_toggle(page)) == "none"
        assert _display(_toggle(page)) == "none"
        assert _display(_site_icon(page)) == "none"

    @pytest.mark.parametrize(("bp", "px"), SAMPLED_BREAKPOINTS.items())
    def test_both_toggles_are_drawn_below_the_breakpoint(
        self, page, regions_server, monkeypatch, bp, px
    ):
        _goto(
            page, regions_server, monkeypatch, bp=bp, collapse="none", viewport=px - 1
        )

        assert _display(_sidebar_header_toggle(page)) != "none"
        assert _display(_toggle(page)) != "none"

    def test_the_overlay_drawer_still_opens_below_the_breakpoint(
        self, page, regions_server, monkeypatch
    ):
        _goto(page, regions_server, monkeypatch, collapse="none", viewport=800)

        _toggle(page).click()

        expect(_sidebar(page)).to_have_attribute("data-mvpl-overlay", "open")


class TestPageWithoutScript:
    """With script off the page is as the server drew it (FR-024)."""

    def test_the_header_draws_its_actions_and_the_sidebars_row_stays_hidden(
        self, browser, regions_server
    ):
        context = browser.new_context(
            java_script_enabled=False, viewport={"width": 1280, "height": 900}
        )
        page = context.new_page()
        page.goto(f"{regions_server.url}/responsive-visibility-regions/")

        expect(page.locator(".mvp-header .mvp-header-actions")).to_be_visible()
        expect(page.locator(".mvp-sidebar-actions")).to_be_hidden()
        expect(_sidebar(page)).to_have_attribute("data-mvpl-state", "open")
        expect(_sidebar(page)).not_to_have_attribute("data-mvpl-mode", "overlay")
        context.close()
