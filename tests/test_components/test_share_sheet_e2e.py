"""The share sheet in a real browser: opening, copying and closing.

Source: assets/js/share.js, mvp/templates/cotton/mvp/addons/share_dropdown.html
"""

import pytest
from playwright.sync_api import expect

from tests.conftest import requires_browser, wait_for_alpine

pytestmark = [pytest.mark.e2e, requires_browser]

PHONE = {"width": 390, "height": 844}
DESKTOP = {"width": 1280, "height": 800}
BOTH_WIDTHS = pytest.mark.parametrize(
    "viewport", [PHONE, DESKTOP], ids=["phone", "desktop"]
)


@pytest.fixture
def share_page(page, live_server):
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    page.goto(f"{live_server.url}/components/sheet/")
    wait_for_alpine(page)
    return page


def share_button(page):
    return page.locator("main button[data-for^='share-']").first


def share_sheet(page):
    return page.locator("main dialog[data-mvp-sheet][id^='share-']").first


class TestShareSheet:
    @BOTH_WIDTHS
    def test_pressing_share_opens_the_sheet_and_escape_returns_focus(
        self, share_page, viewport
    ):
        share_page.set_viewport_size(viewport)

        share_button(share_page).click()
        expect(share_sheet(share_page)).to_have_js_property("open", True)
        share_page.keyboard.press("Escape")

        expect(share_sheet(share_page)).to_have_js_property("open", False)
        expect(share_button(share_page)).to_be_focused()

    def test_copy_link_copies_the_address_and_says_so(self, share_page):
        share_button(share_page).click()
        row = share_sheet(share_page).locator("[data-mvp-share-copy]")
        status = share_sheet(share_page).locator("[role=status]")
        expect(status).to_be_empty()

        row.click()

        expect(status).not_to_be_empty()
        assert share_page.evaluate("navigator.clipboard.readText()") == share_page.url
        expect(status).to_be_empty(timeout=4000)
