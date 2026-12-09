"""Each copy of the language switcher opens the page's one dialog.

The shell draws the navbar's actions twice, in the header and under the
sidebar's brand. Only a browser can show that clicking either globe opens a
visible dialog.
"""

import pytest

from mvp.config import MVP_CONFIG
from tests.conftest import requires_browser

pytestmark = [pytest.mark.e2e, requires_browser]

PAGE = "/theme/"
ACTIONS = ["mvp.actions.theme-cycle", "mvp.actions.language-switcher-modal"]
OPEN_DIALOGS = "dialog#languageModal[open]"
GLOBE = "{region} button[aria-label='Select a language']"


@pytest.fixture
def both_copies(monkeypatch):
    monkeypatch.setitem(MVP_CONFIG["layout"]["navbar"], "actions", ACTIONS)


def _open_dialog_after_click(page, live_server, width, region, drawer):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.set_viewport_size({"width": width, "height": 800})
    page.goto(f"{live_server.url}{PAGE}")
    if drawer:
        page.locator(".navbar-start button[data-mvpl-toggle='left']").click()
    page.locator(GLOBE.format(region=region)).click()
    page.locator(OPEN_DIALOGS).wait_for(state="visible")
    return errors


@pytest.mark.django_db(transaction=True)
@pytest.mark.usefixtures("both_copies")
class TestLanguageSwitcherCopies:
    def test_the_header_copy_opens_a_dialog(self, page, live_server):
        errors = _open_dialog_after_click(
            page, live_server, 1400, ".mvp-header", drawer=False
        )

        assert page.locator("dialog#languageModal").count() == 1
        assert errors == []

    def test_the_sidebar_copy_opens_a_dialog_at_phone_width(self, page, live_server):
        errors = _open_dialog_after_click(
            page, live_server, 390, ".mvp-sidebar-actions", drawer=True
        )

        assert page.locator("dialog#languageModal").count() == 1
        assert errors == []
