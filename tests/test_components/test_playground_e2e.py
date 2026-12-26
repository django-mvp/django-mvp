"""The Configure panel's behaviour in a real browser (FS-023).

A redraw, a focus, a close, a drag and a stored state are what a browser does, so only
one settles them. Wording, layout and colour are ruled by eye and not tested. The
panel's script ships in the bundle, so none of these pages carries a script of its own.

Source: assets/js/playground.js, mvp/templates/cotton/mvp/playground/index.html
"""

import pytest
from playwright.sync_api import expect

from mvp.config import MVP_CONFIG
from tests.conftest import requires_browser, wait_for_alpine, wait_until_still

pytestmark = [pytest.mark.e2e, requires_browser, pytest.mark.django_db]

DESKTOP = {"width": 1280, "height": 800}
PHONE = {"width": 390, "height": 844}
PANEL = "#mvp-playground"
STAGE = "#mvp-playground-stage"


@pytest.fixture(autouse=True)
def playground_urls(settings, monkeypatch):
    # The icon font is the project's own choice and the demo's is a CDN's.
    monkeypatch.setitem(MVP_CONFIG, "icon_stylesheet", "")
    settings.ROOT_URLCONF = "tests.test_playground.urls"


def open_panel(page, live_server, path="/basic/", viewport=DESKTOP):
    """Load a test view and open its panel with the button."""
    page.set_viewport_size(viewport)
    page.goto(f"{live_server.url}{path}")
    wait_for_alpine(page)
    page.locator("[data-playground-open]").click()
    expect(page.locator(PANEL)).to_have_js_property("open", True)


def mark_stage(page):
    """Mark the page as loaded once and its stage as the one before a redraw."""
    page.evaluate(
        """() => {
          window.sameLoad = true;
          document.querySelector('#mvp-playground-stage').dataset.before = "1";
        }"""
    )


def assert_redrawn_in_place(page):
    """The stage was replaced, the page was not loaded again, the panel is open."""
    page.wait_for_function(
        "() => !document.querySelector('#mvp-playground-stage').dataset.before"
    )
    wait_until_still(page)
    assert page.evaluate("window.sameLoad") is True
    assert page.evaluate("document.querySelector('#mvp-playground').open") is True


def focused_id(page):
    return page.evaluate("document.activeElement.id")


class TestRedraw:
    def test_a_toggle_redraws_the_page_with_the_panel_open_and_focused(
        self, page, live_server
    ):
        open_panel(page, live_server)
        mark_stage(page)
        toggle = page.locator("#id_set-hide_title")
        toggle.focus()
        toggle.press("Space")

        assert_redrawn_in_place(page)
        assert focused_id(page) == "id_set-hide_title"

    def test_a_choice_redraws_the_page_with_the_panel_open_and_focused(
        self, page, live_server
    ):
        open_panel(page, live_server)
        mark_stage(page)
        choice = page.locator("#id_set-many")
        choice.focus()
        choice.select_option("3")

        assert_redrawn_in_place(page)
        assert focused_id(page) == "id_set-many"

    def test_a_number_redraws_the_page_with_the_panel_open_and_focused(
        self, page, live_server
    ):
        open_panel(page, live_server)
        mark_stage(page)
        number = page.locator("#id_set-rows")
        number.focus()
        number.fill("4")

        assert_redrawn_in_place(page)
        assert focused_id(page) == "id_set-rows"

    def test_typing_asks_for_the_page_once_the_reader_pauses(self, page, live_server):
        open_panel(page, live_server)
        mark_stage(page)
        asked = []
        page.on(
            "request",
            lambda request: (
                asked.append(request.url)
                if request.headers.get("x-mvp-playground")
                else None
            ),
        )
        note = page.locator("#id_set-note")
        note.focus()
        note.press_sequentially("abcd", delay=40)

        assert_redrawn_in_place(page)
        assert len(asked) == 1
        assert focused_id(page) == "id_set-note"

    def test_the_redraw_is_announced_in_a_live_region(self, page, live_server):
        open_panel(page, live_server)
        status = page.locator("#mvp-playground-status")
        expect(status).to_have_attribute("role", "status")
        expect(status).to_be_empty()
        page.locator("#id_set-hide_title").press("Space")

        expect(status).not_to_be_empty()

    def test_a_choice_that_needs_a_script_loads_the_configured_address(
        self, page, live_server
    ):
        open_panel(page, live_server, "/template/")
        mark_stage(page)
        with page.expect_navigation():
            page.locator("#id_set-page_template").select_option("script")

        wait_for_alpine(page)
        assert page.evaluate("window.sameLoad") is None
        assert "set-page_template=script" in page.url
        expect(page.locator(PANEL)).to_have_js_property("open", True)
        assert page.locator("script[src$='tom-select.complete.min.js']").count() == 1

    def test_the_panel_asks_for_nothing_beyond_the_page_and_its_redraw(
        self, page, live_server
    ):
        page.set_viewport_size(DESKTOP)
        page.goto(f"{live_server.url}/basic/")
        wait_for_alpine(page)
        requests = []
        page.on("request", lambda request: requests.append(request))
        page.locator("[data-playground-open]").click()
        page.locator("#id_set-hide_title").press("Space")
        wait_until_still(page)

        redraws = [r for r in requests if r.headers.get("x-mvp-playground")]
        assert len(redraws) == 1
        assert requests == redraws


class TestClose:
    @pytest.fixture
    def measure(self):
        return """() => {
          const box = document.body.getBoundingClientRect();
          return [box.x, box.y, box.width, box.height,
                  document.documentElement.clientWidth, window.scrollY];
        }"""

    def test_escape_closes_the_panel_and_it_stays_closed_on_reload(
        self, page, live_server, measure
    ):
        page.set_viewport_size(DESKTOP)
        page.goto(f"{live_server.url}/basic/")
        wait_for_alpine(page)
        before = page.evaluate(measure)
        open_panel(page, live_server)
        assert page.evaluate(measure) == before
        page.keyboard.press("Escape")

        expect(page.locator(PANEL)).to_have_js_property("open", False)
        assert page.evaluate(measure) == before
        page.reload()
        wait_for_alpine(page)
        expect(page.locator(PANEL)).to_have_js_property("open", False)

    def test_a_click_outside_the_panel_closes_it(self, page, live_server, measure):
        page.set_viewport_size(DESKTOP)
        page.goto(f"{live_server.url}/basic/")
        wait_for_alpine(page)
        before = page.evaluate(measure)
        open_panel(page, live_server)
        page.mouse.click(40, 400)

        expect(page.locator(PANEL)).to_have_js_property("open", False)
        assert page.evaluate(measure) == before

    def test_the_close_button_closes_the_panel(self, page, live_server, measure):
        page.set_viewport_size(DESKTOP)
        page.goto(f"{live_server.url}/basic/")
        wait_for_alpine(page)
        before = page.evaluate(measure)
        open_panel(page, live_server)
        page.locator("[data-playground-close]").click()

        expect(page.locator(PANEL)).to_have_js_property("open", False)
        assert page.evaluate(measure) == before

    def test_a_click_inside_the_panel_leaves_it_open(self, page, live_server):
        open_panel(page, live_server)
        page.locator("#mvp-playground-code").click()

        expect(page.locator(PANEL)).to_have_js_property("open", True)

    def test_a_drag_down_on_the_grab_bar_closes_the_panel_on_a_phone(
        self, page, live_server
    ):
        open_panel(page, live_server, viewport=PHONE)
        box = page.locator(".mvp-playground-grab").bounding_box()
        x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x, y + 150, steps=8)
        page.mouse.up()

        expect(page.locator(PANEL)).to_have_js_property("open", False)

    def test_a_short_drag_on_the_grab_bar_leaves_the_panel_open(
        self, page, live_server
    ):
        open_panel(page, live_server, viewport=PHONE)
        box = page.locator(".mvp-playground-grab").bounding_box()
        x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x, y + 20, steps=4)
        page.mouse.up()

        expect(page.locator(PANEL)).to_have_js_property("open", True)

    def test_a_drag_down_on_the_heading_leaves_the_card_open_on_a_desktop(
        self, page, live_server
    ):
        open_panel(page, live_server)
        box = page.locator(".mvp-playground-head").bounding_box()
        x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x, y + 150, steps=8)
        page.mouse.up()

        expect(page.locator(PANEL)).to_have_js_property("open", True)


class TestRemembered:
    def test_an_open_panel_is_open_again_after_a_reload(self, page, live_server):
        open_panel(page, live_server)
        page.reload()
        wait_for_alpine(page)

        expect(page.locator(PANEL)).to_have_js_property("open", True)
        expect(page.locator("[data-playground-open]")).to_have_attribute(
            "aria-expanded", "true"
        )

    def test_a_closed_panel_stays_closed_after_a_reload(self, page, live_server):
        open_panel(page, live_server)
        page.locator("[data-playground-close]").click()
        page.reload()
        wait_for_alpine(page)

        expect(page.locator(PANEL)).to_have_js_property("open", False)


class TestTakenAway:
    @pytest.fixture(autouse=True)
    def clipboard(self, page):
        page.context.grant_permissions(["clipboard-read", "clipboard-write"])

    def read_clipboard(self, page):
        return page.evaluate("navigator.clipboard.readText()")

    def change_lead(self, page, live_server, text="Taken away"):
        open_panel(page, live_server)
        mark_stage(page)
        lead = page.locator("#id_set-page_lead")
        lead.focus()
        lead.fill(text)
        assert_redrawn_in_place(page)

    def test_a_change_puts_only_the_changed_values_in_the_address(
        self, page, live_server
    ):
        self.change_lead(page, live_server)

        assert page.url == f"{live_server.url}/basic/?set-page_lead=Taken+away"

    def test_copy_link_copies_the_address_of_the_configuration(self, page, live_server):
        self.change_lead(page, live_server)
        page.locator("[data-playground-share]").click()
        wait_until_still(page)

        assert self.read_clipboard(page) == page.url

    def test_the_link_opened_in_a_new_session_draws_the_configuration(
        self, page, live_server
    ):
        self.change_lead(page, live_server)
        link = page.url
        fresh = page.context.browser.new_context()
        other = fresh.new_page()
        other.goto(link)
        wait_for_alpine(other)
        other.locator("[data-playground-open]").click()

        expect(other.locator("#id_set-page_lead")).to_have_value("Taken away")
        expect(other.locator("#mvp-playground-summary")).to_contain_text("1")
        fresh.close()

    def test_the_link_with_no_values_draws_the_views_own_settings(
        self, page, live_server
    ):
        self.change_lead(page, live_server)
        fresh = page.context.browser.new_context()
        other = fresh.new_page()
        other.goto(f"{live_server.url}/basic/")
        wait_for_alpine(other)
        other.locator("[data-playground-open]").click()

        expect(other.locator("#id_set-page_lead")).to_have_value("A lead")
        fresh.close()

    def test_the_codes_copy_button_copies_exactly_the_code_shown(
        self, page, live_server
    ):
        self.change_lead(page, live_server, 'Line one\nsays "hi" 100%')
        shown = page.locator("#mvp-playground-code").text_content()
        page.locator("[data-playground-copy]").click()
        wait_until_still(page)

        assert self.read_clipboard(page) == shown
        assert "page_lead = " in shown
