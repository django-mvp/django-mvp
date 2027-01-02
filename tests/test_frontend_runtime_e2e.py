"""The shipped front-end runtime boots, in a real browser, from local files.

``tests/test_frontend_runtime.py`` proves no shipped template *contains* a
remote ``<script>``. That is a source check, and a source check cannot tell
whether the bundle it points at actually works. A bundle that fails to parse,
or that forgets to register a plugin, leaves the templates looking correct and
every Alpine component dead.

These tests load real demo pages and assert three things the source cannot:
the libraries are present and started, nothing executable is fetched from a
third party while the page loads, and the behaviour built on the plugins still
works.
"""

import pytest
from playwright.sync_api import expect

from tests.conftest import (
    THEME_CHOICES,
    requires_browser,
    wait_for_alpine,
    wait_until_still,
)

pytestmark = [pytest.mark.e2e, requires_browser]


class TestBundledRuntimeBoots:
    def test_alpine_starts_and_exposes_the_global(self, page, live_server):
        page.goto(f"{live_server.url}/components/")

        # Alpine sets this on itself during start(); any x-data in a consuming
        # project's templates reaches for the same global.
        version = page.evaluate("() => window.Alpine && window.Alpine.version")

        assert version, "window.Alpine is missing — the bundle did not start Alpine"
        assert version.startswith("3."), f"unexpected Alpine major version: {version}"

    def test_htmx_is_available(self, page, live_server):
        page.goto(f"{live_server.url}/components/")

        version = page.evaluate("() => window.htmx && window.htmx.version")

        assert version, (
            "window.htmx is missing — the package advertises htmx support and "
            "ships HtmxFormMixin, so the runtime has to be there"
        )
        assert version.startswith("2."), f"unexpected htmx major version: {version}"

    def test_the_persist_plugin_is_registered(self, page, live_server):
        page.goto(f"{live_server.url}/components/")

        registered = page.evaluate(
            """() => {
                const el = document.createElement('div');
                el.setAttribute('x-data', "{ v: $persist('ok').as('probe-key') }");
                document.body.appendChild(el);
                window.Alpine.initTree(el);
                return el._x_dataStack?.[0]?.v;
            }"""
        )

        assert registered == "ok", (
            "$persist did not resolve — the persist plugin was not registered "
            "before Alpine.start()"
        )


class TestNothingExecutableComesFromAThirdParty:
    def test_no_script_is_fetched_from_a_remote_origin(self, page, live_server):
        remote_scripts = []

        def record(request):
            if request.resource_type == "script" and not request.url.startswith(
                live_server.url
            ):
                remote_scripts.append(request.url)

        page.on("request", record)
        page.goto(f"{live_server.url}/components/")
        wait_for_alpine(page)
        wait_until_still(page)

        assert remote_scripts == [], (
            "these scripts were fetched from a third party during page load: "
            f"{remote_scripts}"
        )


class TestThemeChangeStillWorks:
    def test_the_theme_toggle_flips_the_document_theme(self, page, live_server):
        page.goto(f"{live_server.url}/components/")

        toggle = page.locator("[data-toggle-theme]").first
        expect(toggle).to_be_attached()

        before = page.evaluate(
            "() => document.documentElement.getAttribute('data-theme')"
        )
        toggle.click()
        page.wait_for_function(
            "before => document.documentElement.getAttribute('data-theme') !== before",
            arg=before,
        )
        after = page.evaluate(
            "() => document.documentElement.getAttribute('data-theme')"
        )

        assert after != before, (
            "clicking [data-toggle-theme] did not change the theme — "
            "themeChange() binds on DOMContentLoaded, which a deferred bundle "
            "must still run before"
        )

    def test_a_dropdown_entry_sets_that_theme_and_it_survives_a_reload(
        self, page, live_server, mvp_config
    ):
        mvp_config("theme", "choices", THEME_CHOICES)

        page.goto(f"{live_server.url}/theme/")

        # The navbar renders a switcher for each breakpoint, so only one is
        # visible at the viewport under test. Open that one, then pick from it.
        switcher = (
            page.locator('.dropdown:has([data-set-theme="dracula"])')
            .locator("visible=true")
            .first
        )
        expect(switcher).to_be_visible()
        switcher.locator('[role="button"][tabindex="0"]').first.click()

        entry = switcher.locator('[data-set-theme="dracula"]')
        expect(entry).to_be_visible()

        # Activated from the keyboard rather than by pointer. Entries are
        # <button>, so Enter fires the click theme-change binds — which is the
        # property that makes the switcher usable without a mouse, and the one
        # a rendered-markup assertion cannot establish.
        entry.focus()
        entry.press("Enter")
        page.wait_for_function(
            "() => document.documentElement.getAttribute('data-theme') === 'dracula'"
        )

        assert (
            page.evaluate("() => document.documentElement.getAttribute('data-theme')")
            == "dracula"
        ), (
            "clicking [data-set-theme=dracula] did not apply the theme — "
            "theme-change binds data-set-theme on DOMContentLoaded, which the "
            "deferred bundle must still run before"
        )

        page.reload()
        page.wait_for_function(
            "() => document.documentElement.getAttribute('data-theme') === 'dracula'"
        )

        assert (
            page.evaluate("() => document.documentElement.getAttribute('data-theme')")
            == "dracula"
        ), (
            "the selection did not survive a reload — the pre-paint guard "
            "reads localStorage.theme, so a selection inside the configured "
            "choices must come back on the next load"
        )

    def test_a_stored_theme_the_project_no_longer_offers_stays_rejected(
        self, page, live_server, mvp_config
    ):
        mvp_config("theme", "choices", ["light", "dark"])
        # Pin the default inside this scenario's own choices. It used to be
        # "light" package-wide, so the fixture read as self-consistent without
        # saying so; the packaged default is now "mvp" (docs/adr/0012), which
        # this project does not offer. Stating it here keeps the subject of the
        # test — a dropped theme staying dropped — independent of what the
        # package happens to default to.
        mvp_config("theme", "default", "light")

        page.goto(f"{live_server.url}/theme/")
        page.evaluate("() => localStorage.setItem('theme', 'dracula')")

        page.goto(f"{live_server.url}/theme/")
        wait_for_alpine(page)

        assert (
            page.evaluate("() => document.documentElement.getAttribute('data-theme')")
            == "light"
        ), (
            "a stored theme outside the configured choices was applied — the "
            "guard must also rewrite localStorage, or theme-change restores "
            "the dropped theme on DOMContentLoaded"
        )
        assert page.evaluate("() => localStorage.getItem('theme')") == "light", (
            "the stale stored selection was left in place, so it would be "
            "restored again on the next load"
        )


# The nearest opaque background at or above the element, painted so that
# whatever notation the stylesheet used comes back as one comparable hex.
PAINTED_BACKGROUND = """selector => {
    const context = document.createElement('canvas').getContext('2d');
    let element = document.querySelector(selector);
    for (; element; element = element.parentElement) {
        context.clearRect(0, 0, 1, 1);
        context.fillStyle = getComputedStyle(element).backgroundColor;
        context.fillRect(0, 0, 1, 1);
        const [red, green, blue, alpha] = context.getImageData(0, 0, 1, 1).data;
        if (alpha === 255) {
            return '#' + [red, green, blue]
                .map(channel => channel.toString(16).padStart(2, '0'))
                .join('');
        }
    }
    return null;
}"""

THEME_COLOUR = (
    "() => document.querySelector('meta[name=\"theme-color\"]').getAttribute('content')"
)


@pytest.mark.usefixtures("pwa_enabled")
class TestThemeColourFollowsTheTheme:
    def test_a_loaded_page_takes_the_colour_of_its_header(self, page, live_server):
        page.goto(f"{live_server.url}/components/", wait_until="load")

        header = page.evaluate(PAINTED_BACKGROUND, ".mvp-header")

        assert header != "#123456", (
            "the header is the configured colour, so this page cannot tell a "
            "tag that follows the header from one that was never rewritten"
        )
        assert page.evaluate(THEME_COLOUR) == header

    def test_changing_theme_changes_the_colour_with_it(self, page, live_server):
        page.goto(f"{live_server.url}/components/", wait_until="load")
        before = page.evaluate(PAINTED_BACKGROUND, ".mvp-header")

        page.locator("[data-toggle-theme]").first.click()
        page.wait_for_function(f"before => ({THEME_COLOUR})() !== before", arg=before)

        after = page.evaluate(PAINTED_BACKGROUND, ".mvp-header")
        assert after != before, (
            "both themes draw the header in one colour, so the tag changing "
            "proves nothing here"
        )
        assert page.evaluate(THEME_COLOUR) == after

    def test_the_colour_still_follows_the_theme_after_a_boosted_sidebar_link(
        self, page, live_server, mvp_config
    ):
        """A boosted sidebar merges the next page's head, which swaps the
        rewritten tag for the server's copy. The colour has to follow both the
        new page and a theme change made after it."""
        mvp_config("layout", "sidebar", "boost", True)
        page.set_viewport_size({"width": 1280, "height": 800})
        page.goto(f"{live_server.url}/components/", wait_until="load")
        page.evaluate("() => { window.__sameDocument = true }")

        link = page.locator("aside.mvp-sidebar a[href='/theme/']").first
        if not link.is_visible():
            page.locator("aside.mvp-sidebar").get_by_text("Look & Feel").first.click()
        link.click()
        page.wait_for_url(f"{live_server.url}/theme/")
        assert page.evaluate("() => window.__sameDocument === true"), (
            "precondition: the click was boosted"
        )
        page.wait_for_function(
            f"header => ({THEME_COLOUR})() === header",
            arg=page.evaluate(PAINTED_BACKGROUND, ".mvp-header"),
        )

        before = page.evaluate(PAINTED_BACKGROUND, ".mvp-header")
        theme = page.evaluate(
            "() => document.documentElement.getAttribute('data-theme')"
        )
        page.locator("[data-toggle-theme]").first.click()
        page.wait_for_function(
            "theme => document.documentElement.getAttribute('data-theme') !== theme",
            arg=theme,
        )
        after = page.evaluate(PAINTED_BACKGROUND, ".mvp-header")
        assert after != before, (
            "precondition: the two themes colour the header differently"
        )
        page.wait_for_function(f"after => ({THEME_COLOUR})() === after", arg=after)
        assert page.locator('meta[name="theme-color"]').count() == 1

    def test_a_header_with_no_colour_of_its_own_takes_the_one_behind_it(
        self, page, live_server, mvp_config
    ):
        mvp_config("layout", "navbar", "class", "")

        page.goto(f"{live_server.url}/components/", wait_until="load")

        assert page.evaluate(THEME_COLOUR) == page.evaluate(PAINTED_BACKGROUND, "body")

    def test_a_page_with_no_header_takes_the_colour_of_the_page(
        self, page, live_server
    ):
        page.goto(f"{live_server.url}/accounts/login/", wait_until="load")

        assert page.locator(".mvp-header").count() == 0
        page_colour = page.evaluate(PAINTED_BACKGROUND, "body")
        assert page_colour != "#123456"
        assert page.evaluate(THEME_COLOUR) == page_colour


class TestHtmxRequestsCarryTheCsrfToken:
    """A POST from a button outside a form is accepted by Django's CSRF check.

    The live server enforces CSRF as a real site does, unlike the test client.
    """

    URL = "/components/list-row/answer/"

    @pytest.fixture
    def opened(self, page, live_server):
        page.goto(f"{live_server.url}/components/list-row/")
        wait_for_alpine(page)
        return page

    def test_an_htmx_post_is_not_refused_as_a_cross_site_request(self, opened):
        with opened.expect_response(f"**{self.URL}") as answer:
            opened.evaluate(f"() => htmx.ajax('POST', '{self.URL}', {{swap: 'none'}})")

        assert answer.value.status == 200

    def test_the_token_is_sent_in_the_header_and_only_on_a_change(self, opened):
        with opened.expect_request(f"**{self.URL}") as posted:
            opened.evaluate(f"() => htmx.ajax('POST', '{self.URL}', {{swap: 'none'}})")
        with opened.expect_request("**/components/list-row/") as fetched:
            opened.evaluate(
                "() => htmx.ajax('GET', '/components/list-row/', {swap: 'none'})"
            )

        assert posted.value.headers.get("x-csrftoken")
        assert "x-csrftoken" not in fetched.value.headers


FOCUSED_ID = "() => document.activeElement && document.activeElement.id"


class TestSkipLink:
    def test_the_first_tab_reaches_the_link_and_enter_moves_focus_to_main(
        self, page, live_server
    ):
        page.goto(f"{live_server.url}/components/", wait_until="load")

        page.keyboard.press("Tab")
        expect(page.locator("a[href='#mvp-main']")).to_be_focused()
        page.keyboard.press("Enter")
        page.wait_for_function(f"() => ({FOCUSED_ID})() === 'mvp-main'")

    def test_a_boosted_sidebar_link_moves_focus_to_the_new_main(
        self, page, live_server, mvp_config
    ):
        mvp_config("layout", "sidebar", "boost", True)
        page.set_viewport_size({"width": 1280, "height": 800})
        page.goto(f"{live_server.url}/components/", wait_until="load")
        page.evaluate("() => { window.__sameDocument = true }")

        link = page.locator("aside.mvp-sidebar a[href='/theme/']").first
        if not link.is_visible():
            page.locator("aside.mvp-sidebar").get_by_text("Look & Feel").first.click()
        link.click()
        page.wait_for_url(f"{live_server.url}/theme/")
        assert page.evaluate("() => window.__sameDocument === true"), (
            "precondition: the click was boosted"
        )
        page.wait_for_function(f"() => ({FOCUSED_ID})() === 'mvp-main'")
