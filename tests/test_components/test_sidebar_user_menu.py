"""E2E test for the sidebar footer user-menu dropdown (issue #191).

Real-browser test, not a template-only assertion: the defect is a CSS box
computation (`.dropdown-content`'s `min-w-52` floor against a ~48px icon-rail
trigger) that only a live layout render exposes.
"""

import pytest
from django.conf import settings
from django.test import Client
from playwright.sync_api import expect

from mvp.config import MVP_CONFIG
from tests.conftest import requires_browser

pytestmark = [pytest.mark.e2e, requires_browser]

DESKTOP = {"width": 1280, "height": 800}


def _login_in_browser(page, live_server, user):
    """Authenticate the Playwright browser context via a Django session cookie."""
    client = Client()
    client.force_login(user)
    session_cookie = client.cookies[settings.SESSION_COOKIE_NAME]
    page.context.add_cookies(
        [
            {
                "name": settings.SESSION_COOKIE_NAME,
                "value": session_cookie.value,
                "url": live_server.url,
            }
        ]
    )


def _user_menu_panel(trigger):
    """The user menu's own panel, the trigger's sibling.

    The sidebar also holds the header's actions in a row of their own, whose
    dropdowns carry panels of the same class.
    """
    return trigger.locator(
        "xpath=following-sibling::*[contains(@class, 'dropdown-content')]"
    )


def _user_menu_trigger(sidebar, username):
    """The footer's user-menu trigger, scoped by the signed-in user's name.

    The sidebar's header also holds the header's actions, whose triggers can
    carry ``role="button"``, so a bare ``[role="button"]`` locator is
    ambiguous. The account button always shows the username, so filtering on
    it identifies the user-menu trigger specifically.
    """
    return sidebar.locator('[role="button"]').filter(has_text=username)


@pytest.mark.django_db
class TestSidebarUserMenuIconRail:
    def test_dropdown_panel_stays_within_the_viewport(
        self, page, live_server, monkeypatch, user
    ):
        monkeypatch.setitem(MVP_CONFIG["layout"]["sidebar"], "collapse", "icons")
        _login_in_browser(page, live_server, user)

        page.set_viewport_size(DESKTOP)
        page.goto(live_server.url)

        # Collapse the persistent sidebar to its icon rail.
        page.get_by_label("Toggle sidebar").click()
        expect(page.locator("aside.mvp-sidebar")).to_have_attribute(
            "data-mvpl-state", "closed"
        )

        sidebar = page.locator("aside.mvp-sidebar")
        trigger = _user_menu_trigger(sidebar, user.username)
        trigger.click()

        panel = _user_menu_panel(trigger)
        expect(panel).to_be_visible()
        box = panel.bounding_box()
        assert box is not None
        assert box["x"] >= 0, (
            f"dropdown panel rendered at x={box['x']}, off-screen to the left"
        )

    def test_dropdown_rows_keep_their_labels(
        self, page, live_server, monkeypatch, user
    ):
        monkeypatch.setitem(MVP_CONFIG["layout"]["sidebar"], "collapse", "icons")
        _login_in_browser(page, live_server, user)

        page.set_viewport_size(DESKTOP)
        page.goto(live_server.url)

        page.get_by_label("Toggle sidebar").click()
        expect(page.locator("aside.mvp-sidebar")).to_have_attribute(
            "data-mvpl-state", "closed"
        )

        sidebar = page.locator("aside.mvp-sidebar")
        trigger = _user_menu_trigger(sidebar, user.username)
        trigger.click()

        panel = _user_menu_panel(trigger)
        expect(panel).to_be_visible()

        # "Log out" is the one row that renders whatever else a project
        # configures — "Account Center" needs an account-center URL to exist.
        expect(panel.get_by_text("Log out")).to_be_visible()

        labels = panel.locator(":is(a, button) > span")
        assert labels.count() > 0, "the panel rendered no label spans at all"
        for index in range(labels.count()):
            expect(labels.nth(index)).to_be_visible()

    def test_dropdown_panel_still_spans_the_trigger_when_expanded(
        self, page, live_server, monkeypatch, user
    ):
        monkeypatch.setitem(MVP_CONFIG["layout"]["sidebar"], "collapse", "icons")
        _login_in_browser(page, live_server, user)

        page.set_viewport_size(DESKTOP)
        page.goto(live_server.url)
        # sidebar stays expanded (no toggle click) — persistent open defaults to true

        sidebar = page.locator("aside.mvp-sidebar")
        trigger = _user_menu_trigger(sidebar, user.username)
        trigger.click()

        panel = _user_menu_panel(trigger)
        expect(panel).to_be_visible()
        panel_box = panel.bounding_box()
        trigger_box = trigger.bounding_box()
        assert panel_box is not None and trigger_box is not None
        assert panel_box["x"] == pytest.approx(trigger_box["x"], abs=1)
        assert panel_box["width"] >= trigger_box["width"], (
            "the panel must never render narrower than its own trigger"
        )


@pytest.mark.django_db
class TestSidebarUserMenuLongUsername:
    def test_the_account_button_stays_inside_the_sidebar_with_a_long_username(
        self, page, live_server, make_user
    ):
        user = make_user(
            username="a-username-far-too-long-to-fit-in-the-sidebar-footer-row"
        )
        _login_in_browser(page, live_server, user)

        page.set_viewport_size(DESKTOP)
        page.goto(live_server.url)

        sidebar = page.locator("aside.mvp-sidebar")
        button = sidebar.get_by_role("button", name="Account menu")
        button_box = button.bounding_box()
        sidebar_box = sidebar.bounding_box()
        assert button_box is not None and sidebar_box is not None
        assert button_box["x"] >= sidebar_box["x"]
        right_edge = button_box["x"] + button_box["width"]
        assert right_edge <= sidebar_box["x"] + sidebar_box["width"] + 1
        button.click()
        expect(_user_menu_panel(button)).to_be_visible()
