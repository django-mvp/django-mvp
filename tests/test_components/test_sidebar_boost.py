"""Boosted sidebar navigation, in a real browser (issue #188).

``hx-boost`` replaces a full page load with an htmx swap of the body. Whether
that leaves the page in a working state is not visible in the server-rendered
markup: it depends on what survives the swap, what re-initialises afterwards,
and what quietly stops responding. ``test_layout_config.py`` pins the markup
contract; these tests pin the behaviour that markup is supposed to buy.

Three things have to hold, and each has already failed in some project
somewhere:

1. the navigation really is boosted — no document load, the URL still changes;
2. the mobile drawer is not left covering the page it just navigated to;
3. controls outside the swapped-in markup still work afterwards.
"""

import pytest
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import expect

from mvp.config import MVP_CONFIG
from tests.conftest import requires_browser

pytestmark = [pytest.mark.e2e, requires_browser]

MOBILE = {"width": 800, "height": 900}
DESKTOP = {"width": 1280, "height": 800}


@pytest.fixture
def boosted(monkeypatch):
    monkeypatch.setitem(MVP_CONFIG["layout"]["sidebar"], "boost", True)


def _mark_document(page):
    """Tag the current document so a later check can tell a boosted swap from
    a full page load — the marker only survives if the document did."""
    page.evaluate("() => { window.__sameDocument = true }")


def _document_survived(page):
    return page.evaluate("() => window.__sameDocument === true")


def _layout_link(page):
    """The sidebar's own link to the demo's /theme/ page."""
    link = page.locator("aside.mvp-sidebar a[href='/theme/']").first
    if not link.is_visible():
        page.locator("aside.mvp-sidebar").get_by_text("Look & Feel").first.click()
    return link


def _theme_changes_on_one_click(page):
    """Whether a single click on the theme toggle leaves a different theme.

    False covers both ways the control can be broken: no listener at all, and
    two listeners cancelling each other out. The wait is for the change itself,
    so a slow click handler cannot turn a working control into a failure, and a
    broken one fails when the wait runs out.
    """
    before = page.evaluate("() => document.documentElement.getAttribute('data-theme')")
    page.locator("[data-toggle-theme]").first.click()
    try:
        page.wait_for_function(
            "before => document.documentElement.getAttribute('data-theme') !== before",
            arg=before,
            timeout=3000,
        )
    except PlaywrightTimeoutError:
        return False
    return True


@pytest.mark.django_db
class TestBoostedSidebarNavigation:
    def test_a_sidebar_link_navigates_without_a_document_load(
        self, page, live_server, boosted
    ):
        page.set_viewport_size(DESKTOP)
        page.goto(f"{live_server.url}/")
        _mark_document(page)

        _layout_link(page).click()
        page.wait_for_url(f"{live_server.url}/theme/")

        assert _document_survived(page), (
            "the sidebar link triggered a full document load — hx-boost was "
            "not applied, or htmx is not running on the page"
        )


@pytest.mark.django_db
class TestBoostedNavigationClosesTheDrawer:
    def _open_the_drawer(self, page):
        page.locator(
            "button[data-mvpl-toggle='left'][aria-label='Open sidebar']"
        ).click()
        expect(page.locator("aside.mvp-sidebar")).to_have_attribute(
            "data-mvpl-overlay", "open"
        )

    @pytest.mark.usefixtures("mobile_navbar_toggle")
    def test_the_overlay_drawer_closes_after_a_boosted_click(
        self, page, live_server, boosted
    ):
        page.set_viewport_size(MOBILE)
        page.goto(f"{live_server.url}/")
        self._open_the_drawer(page)
        _mark_document(page)

        _layout_link(page).click()
        page.wait_for_url(f"{live_server.url}/theme/")

        assert _document_survived(page), "precondition: the click was boosted"
        expect(page.locator("aside.mvp-sidebar")).not_to_have_attribute(
            "data-mvpl-overlay", "open"
        )

    def test_the_desktop_sidebar_stays_open_after_a_boosted_click(
        self, page, live_server, boosted
    ):
        page.set_viewport_size(DESKTOP)
        page.goto(f"{live_server.url}/")
        expect(page.locator("aside.mvp-sidebar")).to_have_attribute(
            "data-mvpl-state", "open"
        )
        _mark_document(page)

        _layout_link(page).click()
        page.wait_for_url(f"{live_server.url}/theme/")

        assert _document_survived(page), "precondition: the click was boosted"
        expect(page.locator("aside.mvp-sidebar")).to_have_attribute(
            "data-mvpl-state", "open"
        )


@pytest.mark.django_db
class TestControlsStillWorkAfterABoostedSwap:
    def test_the_theme_toggle_still_works_after_a_boosted_navigation(
        self, page, live_server, boosted
    ):
        page.set_viewport_size(DESKTOP)
        page.goto(f"{live_server.url}/")
        _mark_document(page)

        _layout_link(page).click()
        page.wait_for_url(f"{live_server.url}/theme/")
        assert _document_survived(page), "precondition: the click was boosted"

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

        assert (
            page.evaluate("() => document.documentElement.getAttribute('data-theme')")
            != before
        ), (
            "the theme control stopped responding after a boosted swap — its "
            "listener was bound to elements htmx replaced"
        )

    def test_a_partial_swap_does_not_double_bind_the_theme_toggle(
        self, page, live_server
    ):
        page.goto(f"{live_server.url}/")
        page.evaluate(
            """() => {
                const el = document.createElement('div');
                document.body.appendChild(el);
                document.dispatchEvent(new CustomEvent('htmx:afterSettle', {
                    detail: { target: el },
                }));
            }"""
        )

        assert _theme_changes_on_one_click(page), (
            "a partial swap rebound controls it never replaced, so the theme "
            "toggle now fires twice per click and lands where it started"
        )


@pytest.mark.django_db
class TestBoostedSidebarForms:
    def test_the_language_switcher_still_switches_when_boosted(
        self, page, live_server, boosted
    ):
        page.set_viewport_size(MOBILE)
        page.goto(f"{live_server.url}/")
        _mark_document(page)

        # Below the breakpoint the header's actions are drawn in the sidebar's
        # own row, inside the boosted root, behind a dropdown: open the drawer
        # and the dropdown before the language buttons are reachable.
        page.evaluate("MvpLayout.open('mvp-app', 'left')")
        switcher = page.locator("aside.mvp-sidebar .mvp-sidebar-actions .dropdown")
        switcher = switcher.filter(has=page.locator("button[name='language']"))
        switcher.locator("> [role='button'], > .btn").first.click()
        switcher.locator("button[name='language'][value='de']").click()
        page.wait_for_function("() => document.cookie.includes('django_language=de')")

        assert _document_survived(page), (
            "the boosted language form fell back to a full page load"
        )
        cookies = {c["name"]: c["value"] for c in page.context.cookies()}
        assert cookies.get("django_language") == "de", (
            "the boosted POST to set_language did not set the language cookie"
        )


@pytest.mark.django_db
class TestFormsetAfterABoostedNavigation:
    def test_the_add_control_works_on_a_formset_page_reached_by_a_boosted_link(
        self, page, live_server, boosted
    ):
        page.set_viewport_size(DESKTOP)
        page.goto(f"{live_server.url}/theme/")
        _mark_document(page)
        page.evaluate(
            """() => {
                const link = document.createElement("a");
                link.id = "to-formset";
                link.href = "/components/formset/";
                link.textContent = "Formset";
                link.setAttribute("hx-boost", "true");
                document.body.appendChild(link);
                window.htmx.process(link);
            }"""
        )

        page.locator("#to-formset").click()
        page.wait_for_url(f"{live_server.url}/components/formset/")
        assert _document_survived(page), "precondition: the click was boosted"
        rows = page.locator("[x-data^='mvpFormsetRow']")
        before = rows.count()
        page.get_by_role("button", name="Add row").first.click()

        expect(rows).to_have_count(before + 1, timeout=3000)


OWN_HEAD_STYLE = '<style id="page-own-head">:root { --page-own-head: 1; }</style>'


def serve_theme_with_its_own_head(page, live_server):
    """Serve /theme/ with a style of its own in <head>, as a page with form
    media or its own script would."""

    def handle(route):
        response = route.fetch()
        body = response.text().replace("</head>", f"{OWN_HEAD_STYLE}</head>", 1)
        route.fulfill(response=response, body=body)

    page.route(f"{live_server.url}/theme/", handle)


def has_own_head_style(page):
    return page.evaluate("() => document.head.querySelector('#page-own-head') !== null")


@pytest.mark.django_db
class TestBoostedSidebarMergesTheHead:
    def test_a_sidebar_link_brings_the_new_pages_head_across(
        self, page, live_server, boosted
    ):
        page.set_viewport_size(DESKTOP)
        page.goto(f"{live_server.url}/")
        serve_theme_with_its_own_head(page, live_server)
        _mark_document(page)

        _layout_link(page).click()
        page.wait_for_url(f"{live_server.url}/theme/")
        assert _document_survived(page), "precondition: the click was boosted"

        page.wait_for_function(
            "() => document.head.querySelector('#page-own-head') !== null",
            timeout=3000,
        )
        assert (
            page.evaluate(
                "() => getComputedStyle(document.documentElement)"
                ".getPropertyValue('--page-own-head').trim()"
            )
            == "1"
        ), "the merged style is in <head> but does not apply"

    def test_a_boosted_link_outside_the_sidebar_leaves_the_head_alone(
        self, page, live_server, boosted
    ):
        page.set_viewport_size(DESKTOP)
        page.goto(f"{live_server.url}/")
        serve_theme_with_its_own_head(page, live_server)
        _mark_document(page)
        page.evaluate(
            """() => {
                const link = document.createElement("a");
                link.id = "to-theme";
                link.href = "/theme/";
                link.textContent = "Theme";
                link.setAttribute("hx-boost", "true");
                document.body.appendChild(link);
                window.htmx.process(link);
            }"""
        )

        page.locator("#to-theme").click()
        page.wait_for_url(f"{live_server.url}/theme/")
        page.wait_for_function(
            "() => document.querySelector("
            "\"aside.mvp-sidebar a[href='/theme/']\") !== null"
        )
        assert _document_survived(page), "precondition: the click was boosted"

        assert not has_own_head_style(page), (
            "a boosted link that does not enable head-support merged the new "
            "page's head"
        )
