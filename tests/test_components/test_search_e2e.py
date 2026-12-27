"""The site search's keyboard and focus behaviour in a real browser.

Where focus goes, which key opens the dialog and what Enter does are browser
behaviour, so only a browser settles them. The results themselves are covered
by the view tests. The pages serve the demo's component page with the search
mounted at ``search/`` and two function kinds registered.

Source: assets/js/search.js
"""

import threading

import pytest
from playwright.sync_api import expect

from mvp.config import MVP_CONFIG
from mvp.search import registry as registry_module
from mvp.search.kinds import Result
from mvp.search.registry import SearchRegistry
from tests.conftest import requires_browser, wait_until, wait_until_still

pytestmark = [pytest.mark.e2e, requires_browser]

NARROW = {"width": 600, "height": 800}
WIDE = {"width": 1440, "height": 900}


class SlowAnswer:
    """The answer to the query ``ap``, held while ``release`` is clear.

    It is released from the start. A test that needs the answer late clears it.
    """

    def __init__(self):
        self.asked = threading.Event()
        self.release = threading.Event()
        self.release.set()
        self.answered = threading.Event()


slow = SlowAnswer()


def fruit(query, request):
    """Find fruits for any query; the answer to ``ap`` waits to be released."""
    if query == "ap":
        slow.asked.set()
        slow.release.wait(timeout=10)
        slow.answered.set()
    names = ["apple", "apricot"] if query.startswith("ap") else ["avocado"]
    return [
        Result(
            title=name.title(),
            url=f"/components/?hit={name}",
            where="Fruit",
            passage=f"about {query}",
        )
        for name in names
    ]


def vegetables(query, request):
    """Find one vegetable for any query."""
    return [Result(title="Artichoke", url="/components/?hit=artichoke", where="Veg")]


@pytest.fixture(autouse=True)
def search_site(settings, monkeypatch, mvp_config):
    """Serve the search at ``search/`` with the widget in the navbar."""
    monkeypatch.setitem(globals(), "slow", SlowAnswer())
    search_registry = SearchRegistry()
    monkeypatch.setattr(registry_module, "default_registry", search_registry)
    settings.ROOT_URLCONF = "tests.urls_search"
    navbar = MVP_CONFIG["layout"]["navbar"]
    mvp_config("layout", "navbar", "end", [*navbar["end"], "mvp.actions.search"])
    search_registry.register(fruit, name="fruit", label="Fruit", icon="file")
    search_registry.register(vegetables, name="veg", label="Vegetables", icon="file")


def open_page(page, live_server, viewport=WIDE):
    page.set_viewport_size(viewport)
    page.goto(f"{live_server.url}/components/")
    page.wait_for_function("() => window.htmx && window.Alpine")


def dialog_is_open(page):
    return page.evaluate("() => document.getElementById('mvp-search').open")


def focused(page):
    """The id of the focused element, or its tag name when it has none."""
    return page.evaluate(
        "() => document.activeElement.id || document.activeElement.tagName"
    )


def search_for(page, text):
    """Type ``text`` into the search and wait for its own results to be drawn.

    Under load the field's delay can run out between two keystrokes, so the
    results for a prefix are drawn first and the full query's replace them
    later. Waiting for any result would let a test act on the prefix's
    results and then have them swapped out from under it.
    """
    page.evaluate(
        """() => {
            window.__searchDrawn = null;
            document.addEventListener("htmx:afterSettle", (event) => {
                if (event.detail.target?.id !== "mvp-search-results") return;
                const url = new URL(event.detail.xhr.responseURL);
                window.__searchDrawn = url.searchParams.get("q");
            });
        }"""
    )
    page.keyboard.press("Control+k")
    page.keyboard.type(text)
    page.wait_for_function("text => window.__searchDrawn === text", arg=text)
    page.wait_for_selector("#mvp-search-results [role=option]")


@pytest.mark.django_db(transaction=True)
class TestOpening:
    def test_ctrl_k_opens_the_dialog_with_the_field_focused(self, page, live_server):
        open_page(page, live_server)

        page.keyboard.press("Control+k")

        assert dialog_is_open(page)
        expect(page.locator("#mvp-search input[name=q]")).to_be_focused()

    def test_ctrl_k_opens_it_from_inside_another_input(self, page, live_server):
        open_page(page, live_server)
        page.evaluate(
            """() => {
                const input = document.createElement('input');
                input.id = 'other';
                document.body.prepend(input);
                input.focus();
            }"""
        )

        page.keyboard.press("Control+k")

        assert dialog_is_open(page)
        expect(page.locator("#mvp-search input[name=q]")).to_be_focused()

    def test_meta_k_opens_it_on_a_mac(self, page, live_server):
        page.add_init_script(
            "Object.defineProperty(navigator, 'platform', {get: () => 'MacIntel'})"
        )
        open_page(page, live_server)

        page.keyboard.press("Meta+k")

        assert dialog_is_open(page)
        expect(page.locator("[data-mvp-search-modifier]")).to_have_text("⌘")

    def test_slash_outside_a_text_field_is_left_to_the_browser(self, page, live_server):
        open_page(page, live_server)

        claimed = page.evaluate(
            """() => {
                const press = new KeyboardEvent('keydown', {
                    key: '/', bubbles: true, cancelable: true,
                });
                document.body.dispatchEvent(press);
                return press.defaultPrevented;
            }"""
        )

        assert not claimed
        assert not dialog_is_open(page)

    def test_slash_is_typed_inside_a_text_field(self, page, live_server):
        open_page(page, live_server)
        page.evaluate(
            """() => {
                const input = document.createElement('input');
                input.id = 'other';
                document.body.prepend(input);
                input.focus();
            }"""
        )

        page.keyboard.type("a/b")

        assert not dialog_is_open(page)
        expect(page.locator("#other")).to_have_value("a/b")

    def test_clicking_the_field_opens_it(self, page, live_server):
        open_page(page, live_server)

        page.locator(".mvp-search-field").click()

        assert dialog_is_open(page)
        expect(page.locator("#mvp-search input[name=q]")).to_be_focused()

    def test_clicking_the_button_opens_it_on_a_narrow_screen(self, page, live_server):
        open_page(page, live_server, NARROW)

        page.locator(".mvp-search-button").click()

        assert dialog_is_open(page)
        expect(page.locator("#mvp-search input[name=q]")).to_be_focused()


@pytest.mark.django_db(transaction=True)
class TestResults:
    def test_typing_shows_results_grouped_by_kind(self, page, live_server):
        open_page(page, live_server)

        search_for(page, "ap")

        headings = page.locator("#mvp-search-results .mvp-search-label")
        expect(headings).to_contain_text(["Fruit", "Vegetables"])

    def test_arrow_keys_move_the_highlight_while_focus_stays_in_the_field(
        self, page, live_server
    ):
        open_page(page, live_server)
        search_for(page, "apr")
        options = page.locator("#mvp-search-results [role=option]")
        field = page.locator("#mvp-search input[name=q]")

        page.keyboard.press("ArrowDown")

        expect(options.nth(0)).to_have_attribute("aria-selected", "true")
        active = field.get_attribute("aria-activedescendant")
        assert active == options.nth(0).get_attribute("id")
        page.keyboard.press("ArrowDown")
        expect(options.nth(0)).to_have_attribute("aria-selected", "false")
        expect(options.nth(1)).to_have_attribute("aria-selected", "true")
        assert field.get_attribute("aria-activedescendant") == (
            options.nth(1).get_attribute("id")
        )
        page.keyboard.press("ArrowUp")
        expect(options.nth(0)).to_have_attribute("aria-selected", "true")
        expect(field).to_be_focused()

    def test_the_highlight_passes_through_the_links_after_the_results(
        self, page, live_server
    ):
        open_page(page, live_server)
        search_for(page, "apr")
        hits = page.locator("#mvp-search-results [data-mvp-search-hit]")
        last = hits.count() - 1

        for _ in range(hits.count() + 2):
            page.keyboard.press("ArrowDown")

        expect(hits.nth(last)).to_have_attribute("aria-selected", "true")
        expect(page.locator("#mvp-search-results .mvp-search-all")).to_have_attribute(
            "aria-selected", "true"
        )

    def test_enter_on_a_highlight_opens_that_result(self, page, live_server):
        open_page(page, live_server)
        search_for(page, "apr")

        page.keyboard.press("ArrowDown")
        page.keyboard.press("Enter")

        page.wait_for_url("**/components/?hit=apple")

    def test_enter_with_nothing_highlighted_opens_the_results_page(
        self, page, live_server
    ):
        open_page(page, live_server)
        search_for(page, "apr")

        page.keyboard.press("Enter")

        page.wait_for_url("**/search/?q=apr")

    def test_a_newer_answer_replaces_an_older_one(self, page, live_server):
        slow.release.clear()
        open_page(page, live_server)
        page.keyboard.press("Control+k")

        page.keyboard.type("ap")
        wait_until(slow.asked.is_set)
        page.keyboard.type("r")

        expect(page.locator("#mvp-search-results")).to_contain_text("about apr")
        # Let the slow answer to "ap" go and give it time to land, if not dropped.
        slow.release.set()
        wait_until(slow.answered.is_set)
        wait_until_still(page)
        passages = page.locator(".mvp-search-hit-passage").all_inner_texts()
        assert set(passages) == {"about apr"}


@pytest.mark.django_db(transaction=True)
class TestClosing:
    def test_one_escape_with_text_closes_and_returns_focus(self, page, live_server):
        open_page(page, live_server)
        page.evaluate(
            """() => {
                const button = document.createElement('button');
                button.id = 'before';
                document.body.prepend(button);
                button.focus();
            }"""
        )
        page.keyboard.press("Control+k")
        page.keyboard.type("apr")

        page.keyboard.press("Escape")

        assert not dialog_is_open(page)
        assert focused(page) == "before"
