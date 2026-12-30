"""The nav picker asks its address and lists the links, in a real browser.

Each case serves a picker from a test-only page and answers the picker's address with
``page.route``, so the test sees exactly which requests the script makes.

Source: assets/js/nav_picker.js, mvp/templates/cotton/nav_picker/
"""

import json
from urllib.parse import parse_qs, quote, urlsplit

import pytest
from django.http import HttpResponse
from django.template import engines
from django.urls import path
from django_cotton.compiler_regex import CottonCompiler
from playwright.sync_api import expect

from tests.conftest import (
    requires_browser,
    urlconf_of,
    wait_for_alpine,
    wait_until_still,
)
from tests.urls import urlpatterns as site_patterns

pytestmark = [pytest.mark.e2e, requires_browser]

ADDRESS = "/stub/links/"
PICKER = (
    f'<c-nav-picker url="{ADDRESS}" id="picker">'
    "<c-nav-picker.search /><c-nav-picker.menu /><c-nav-picker.show-more />"
    "</c-nav-picker>"
)


def picker_page(request):
    """Draw the picker markup in the query string's ``markup`` inside the shell."""
    source = (
        '{% extends "mvp/base.html" %}{% block content %}'
        f"{request.GET['markup']}"
        "{% endblock %}"
    )
    template = engines["django"].from_string(CottonCompiler().process(source))
    return HttpResponse(template.render({}, request))


@pytest.fixture(autouse=True)
def picker_urls(settings):
    settings.ROOT_URLCONF = urlconf_of(
        path("picker-test/", picker_page), *site_patterns
    )


def link(label):
    """One result as the picker's default row reads it."""
    return {"label": label, "url": f"/{label.lower()}/"}


class Server:
    """The stubbed address: the requests it received and the answers it gives."""

    def __init__(self, answer):
        self.answer = answer
        self.requests = []
        self.held = {}
        self.fault = {}

    def words(self, url):
        """The words a request's address carries, or an empty string."""
        return parse_qs(urlsplit(url).query).get("q", [""])[0]

    def hold(self, *words):
        """Keep back the answer to each request carrying one of ``words``."""
        for word in words:
            self.held[word] = None

    def fail(self, words, how):
        """Make the request carrying ``words`` fail as ``how`` says.

        Args:
            words: The words the failing request carries.
            how: ``"status"``, ``"network"`` or ``"not-json"``.
        """
        self.fault[words] = how

    def release(self, page, words):
        """Answer the request kept back for ``words``, once it has arrived."""
        for _ in range(600):
            if self.held[words] is not None:
                break
            page.evaluate("() => new Promise(done => requestAnimationFrame(done))")
        else:
            raise AssertionError(f"No request for {words!r} arrived to answer.")
        route, request = self.held.pop(words)
        self.respond(route, request)

    def handle(self, route, request):
        """Record the request, then keep it back, fail it or answer it."""
        self.requests.append(request.url)
        words = self.words(request.url)
        if words in self.held:
            self.held[words] = (route, request)
        elif words in self.fault:
            self.break_down(route, self.fault[words])
        else:
            self.respond(route, request)

    def break_down(self, route, how):
        """Answer a request the way ``how`` says a server fails."""
        if how == "network":
            route.abort()
        elif how == "status":
            route.fulfill(status=500, content_type="application/json", body="{}")
        else:
            route.fulfill(status=200, content_type="text/html", body="<p>oops</p>")

    def respond(self, route, request):
        """Fulfil a request with the answer for its address."""
        route.fulfill(
            status=200,
            content_type="application/json",
            body=json.dumps(self.answer(request.url)),
        )

    def query(self, index):
        """The query string of the ``index``-th request, as a dict of lists."""
        return parse_qs(urlsplit(self.requests[index]).query, keep_blank_values=True)


def open_picker(page, live_server, answer, markup=PICKER):
    """Open a page holding ``markup``, with every address answered by ``answer``.

    Returns:
        The ``Server`` that records the requests the picker makes.
    """
    server = Server(answer)
    page.route(lambda url: urlsplit(url).path == ADDRESS, server.handle)
    page.goto(f"{live_server.url}/picker-test/?markup={quote(markup)}")
    wait_for_alpine(page)
    return server


class TestRegistration:
    """The bundle registers the component, so the picker lists what it is told."""

    def test_lists_the_links_the_answer_holds(self, page, live_server):
        open_picker(
            page,
            live_server,
            lambda url: {"results": [link("Apples"), link("Pears")], "next": None},
        )

        expect(page.locator("#picker a")).to_have_count(2)
        expect(page.locator("#picker a").first).to_have_attribute("href", "/apples/")


class TestAddress:
    """The address is asked as the settings say, with the words under the right name."""

    def test_asks_once_on_load_with_no_words(self, page, live_server):
        server = open_picker(page, live_server, lambda url: {"results": []})

        expect(page.locator("#picker input[type=search]")).to_be_visible()
        assert len(server.requests) == 1
        assert "q" not in server.query(0)

    def test_a_fixed_parameter_goes_with_every_search(self, page, live_server):
        markup = PICKER.replace(ADDRESS, f"{ADDRESS}?page_size=5")
        server = open_picker(
            page, live_server, lambda url: {"results": [link("Apples")]}, markup
        )

        with page.expect_response(lambda response: "q=ap" in response.url):
            page.locator("#picker input[type=search]").fill("ap")

        assert server.query(0)["page_size"] == ["5"]
        assert server.query(-1)["page_size"] == ["5"]
        assert server.query(-1)["q"] == ["ap"]

    def test_a_renamed_parameter_carries_the_words(self, page, live_server):
        markup = PICKER.replace("<c-nav-picker ", '<c-nav-picker param="search" ')
        server = open_picker(page, live_server, lambda url: {"results": []}, markup)

        with page.expect_response(lambda response: "search=ap" in response.url):
            page.locator("#picker input[type=search]").fill("ap")

        assert server.query(-1)["search"] == ["ap"]
        assert "q" not in server.query(-1)

    @pytest.mark.parametrize("absolute", [False, True])
    def test_renamed_keys_list_the_links_and_name_the_next_page(
        self, page, live_server, absolute
    ):
        markup = PICKER.replace(
            "<c-nav-picker ", '<c-nav-picker results="links" next="more" '
        )
        later = f"{ADDRESS}?page=2"
        if absolute:
            later = f"{live_server.url}{later}"

        def answer(url):
            if "page=2" in url:
                return {"links": [link("Pears")], "more": None}
            return {"links": [link("Apples")], "more": later}

        server = open_picker(page, live_server, answer, markup)
        expect(page.locator("#picker a")).to_have_count(1)

        page.locator("#picker button").click()

        expect(page.locator("#picker a")).to_have_count(2)
        assert server.query(-1)["page"] == ["2"]


SEARCH = "#picker input[type=search]"
LINKS = "#picker a"
LOADING = "#picker [role=status] p:has-text('Loading')"
FAILED = "#picker [role=status] p:has-text('Could not load')"
NOTHING_FOUND = "#picker [role=status] p:has-text('Nothing matches')"


def by_words(answers, plain):
    """An answer function: the links for the words in ``answers``, else ``plain``."""

    def answer(url):
        words = parse_qs(urlsplit(url).query).get("q", [""])[0]
        return {"results": [link(label) for label in answers.get(words, plain)]}

    return answer


class TestTyping:
    """A person finds a link by typing: the pause, the latest search, clearing."""

    def test_a_burst_of_characters_sends_one_request_with_the_words(
        self, page, live_server
    ):
        server = open_picker(page, live_server, by_words({"app": ["Apples"]}, ["All"]))
        expect(page.locator(LINKS)).to_have_text("All")

        page.locator(SEARCH).evaluate(
            """box => {
                for (const value of ["a", "ap", "app"]) {
                    box.value = value;
                    box.dispatchEvent(new Event("input", {bubbles: true}));
                }
            }"""
        )

        expect(page.locator(LINKS)).to_have_text("Apples")
        assert [server.words(url) for url in server.requests] == ["", "app"]

    def test_a_later_search_wins_over_an_earlier_one_still_held(
        self, page, live_server
    ):
        server = open_picker(
            page, live_server, by_words({"a": ["Early"], "ab": ["Late"]}, ["All"])
        )
        server.hold("a")
        page.locator(SEARCH).fill("a")
        expect(page.locator(LOADING)).to_be_visible()

        page.locator(SEARCH).fill("ab")
        expect(page.locator(LINKS)).to_have_text("Late")
        server.release(page, "a")
        wait_until_still(page)

        expect(page.locator(LINKS)).to_have_text("Late")

    def test_clearing_the_box_asks_again_with_no_words(self, page, live_server):
        server = open_picker(page, live_server, by_words({"ap": ["Apples"]}, ["All"]))
        page.locator(SEARCH).fill("ap")
        expect(page.locator(LINKS)).to_have_text("Apples")

        page.locator(SEARCH).fill("")

        expect(page.locator(LINKS)).to_have_text("All")
        assert "q" not in server.query(-1)


class TestNotes:
    """The loading, nothing-found and failure notes, and the default row."""

    def test_the_loading_note_shows_while_an_answer_is_held(self, page, live_server):
        server = open_picker(page, live_server, by_words({}, ["All"]))
        server.hold("ap")

        page.locator(SEARCH).fill("ap")
        expect(page.locator(LOADING)).to_be_visible()
        server.release(page, "ap")

        expect(page.locator(LOADING)).to_be_hidden()

    @pytest.mark.parametrize("answer", [{"results": []}, {}])
    def test_an_answer_with_no_links_shows_the_nothing_found_note(
        self, page, live_server, answer
    ):
        open_picker(page, live_server, lambda url: answer)

        expect(page.locator(NOTHING_FOUND)).to_be_visible()
        expect(page.locator("#picker ul")).to_be_hidden()
        expect(page.locator(FAILED)).to_be_hidden()

    @pytest.mark.parametrize("how", ["status", "network", "not-json"])
    def test_a_failure_keeps_the_links_and_goes_with_the_next_request(
        self, page, live_server, how
    ):
        server = open_picker(page, live_server, by_words({}, ["Apples", "Pears"]))
        expect(page.locator(LINKS)).to_have_count(2)
        server.fail("bad", how)
        server.hold("good")

        page.locator(SEARCH).fill("bad")
        expect(page.locator(FAILED)).to_be_visible()
        expect(page.locator(LINKS)).to_have_count(2)
        expect(page.locator(NOTHING_FOUND)).to_be_hidden()

        page.locator(SEARCH).fill("good")
        expect(page.locator(LOADING)).to_be_visible()
        expect(page.locator(FAILED)).to_be_hidden()
        server.release(page, "good")

    def test_the_default_row_is_a_link_reached_with_tab_and_followed_with_enter(
        self, page, live_server
    ):
        open_picker(page, live_server, lambda url: {"results": [link("Apples")]})
        row = page.locator(LINKS)
        expect(row).to_have_attribute("href", "/apples/")
        expect(row).to_have_text("Apples")

        page.locator(SEARCH).focus()
        page.keyboard.press("Tab")
        expect(row).to_be_focused()
        with page.expect_navigation():
            page.keyboard.press("Enter")

        assert page.url == f"{live_server.url}/apples/"


class TestPartsApart:
    """The parts sit in a card's slots and still work as one picker."""

    CARD = (
        f'<c-nav-picker url="{ADDRESS}" id="picker"><c-card>'
        '<c-card.header title="Projects">'
        '<c-slot name="end"><c-nav-picker.search /></c-slot></c-card.header>'
        "<c-card.body><c-nav-picker.menu /></c-card.body>"
        "<c-card.footer><c-nav-picker.show-more /></c-card.footer>"
        "</c-card></c-nav-picker>"
    )

    def test_typing_narrows_the_list_and_the_footer_loads_the_next_page(
        self, page, live_server
    ):
        def answer(url):
            query = parse_qs(urlsplit(url).query)
            if query.get("q") == ["ap"]:
                if query.get("page") == ["2"]:
                    return {"results": [link("Apricots")], "next": None}
                return {"results": [link("Apples")], "next": f"{ADDRESS}?q=ap&page=2"}
            return {"results": [link("Apples"), link("Pears")], "next": None}

        server = open_picker(page, live_server, answer, self.CARD)
        expect(page.locator("#picker a")).to_have_count(2)

        page.locator("#picker input[type=search]").fill("ap")
        expect(page.locator("#picker a")).to_have_count(1)
        page.locator("#picker .mvpl-footer button").click()

        expect(page.locator("#picker a")).to_have_count(2)
        assert server.query(-1)["q"] == ["ap"]
        assert server.query(-1)["page"] == ["2"]


class TestTwoPickers:
    """Two pickers on one page keep their own lists and their own requests."""

    def test_searching_one_changes_nothing_in_the_other(self, page, live_server):
        markup = (
            '<c-nav-picker url="/stub/one/" id="one">'
            "<c-nav-picker.search /><c-nav-picker.menu /></c-nav-picker>"
            '<c-nav-picker url="/stub/two/" id="two">'
            "<c-nav-picker.search /><c-nav-picker.menu /></c-nav-picker>"
        )
        asked = {"/stub/one/": [], "/stub/two/": []}

        def handle(route, request):
            path = urlsplit(request.url).path
            asked[path].append(request.url)
            label = "One" if path == "/stub/one/" else "Two"
            route.fulfill(
                status=200,
                content_type="application/json",
                body=json.dumps({"results": [link(label)], "next": None}),
            )

        page.route(lambda url: urlsplit(url).path in asked, handle)
        page.goto(f"{live_server.url}/picker-test/?markup={quote(markup)}")
        wait_for_alpine(page)
        expect(page.locator("#two a")).to_have_count(1)
        before = list(asked["/stub/two/"])

        with page.expect_response(lambda response: "q=on" in response.url):
            page.locator("#one input[type=search]").fill("on")

        expect(page.locator("#two a")).to_have_text("Two")
        assert asked["/stub/two/"] == before


MORE = "#picker button"


def paged(live_server=None, absolute=False):
    """An answer function: two links and a next page, then one link and none.

    The next page's address carries the words ``more`` so a test can hold or fail
    it apart from the first page. Any other words answer one link and no next page.
    """
    prefix = live_server.url if absolute else ""

    def answer(url):
        query = parse_qs(urlsplit(url).query)
        words = query.get("q", [""])[0]
        if words == "more":
            return {"results": [link("Cherries")], "next": None}
        if words:
            return {"results": [link("Found")], "next": None}
        return {
            "results": [link("Apples"), link("Pears")],
            "next": f"{prefix}{ADDRESS}?q=more&page=2",
        }

    return answer


class TestShowMore:
    """A person loads more links with Show more."""

    def test_it_is_offered_only_while_the_answer_names_a_next_page(
        self, page, live_server
    ):
        open_picker(page, live_server, paged())
        expect(page.locator(MORE)).to_be_visible()

        page.locator(SEARCH).fill("ap")

        expect(page.locator(LINKS)).to_have_text(["Found"])
        expect(page.locator(MORE)).to_be_hidden()

    @pytest.mark.parametrize("absolute", [False, True])
    def test_it_appends_the_next_page_after_the_links_listed(
        self, page, live_server, absolute
    ):
        server = open_picker(page, live_server, paged(live_server, absolute))

        page.locator(MORE).click()

        expect(page.locator(LINKS)).to_have_text(["Apples", "Pears", "Cherries"])
        assert server.query(-1)["page"] == ["2"]
        expect(page.locator(MORE)).to_be_hidden()

    def test_it_is_hidden_while_the_next_page_is_awaited(self, page, live_server):
        server = open_picker(page, live_server, paged())
        server.hold("more")

        page.locator(MORE).click()

        expect(page.locator(LOADING)).to_be_visible()
        expect(page.locator(MORE)).to_be_hidden()
        server.release(page, "more")
        expect(page.locator(LINKS)).to_have_count(3)

    def test_a_new_search_starts_from_its_first_page(self, page, live_server):
        server = open_picker(page, live_server, paged())
        page.locator(MORE).click()
        expect(page.locator(LINKS)).to_have_count(3)

        page.locator(SEARCH).fill("ap")

        expect(page.locator(LINKS)).to_have_text(["Found"])
        assert "page" not in server.query(-1)

    @pytest.mark.parametrize("how", ["status", "network", "not-json"])
    def test_a_failed_next_page_shows_the_note_and_keeps_the_list(
        self, page, live_server, how
    ):
        server = open_picker(page, live_server, paged())
        server.fail("more", how)

        page.locator(MORE).click()

        expect(page.locator(FAILED)).to_be_visible()
        expect(page.locator(LINKS)).to_have_text(["Apples", "Pears"])

    def test_it_is_not_offered_after_a_new_search_fails(self, page, live_server):
        server = open_picker(page, live_server, paged())
        expect(page.locator(MORE)).to_be_visible()
        server.fail("bad", "status")

        page.locator(SEARCH).fill("bad")

        expect(page.locator(FAILED)).to_be_visible()
        expect(page.locator(LINKS)).to_have_text(["Apples", "Pears"])
        expect(page.locator(MORE)).to_be_hidden()

    def test_a_next_page_held_while_a_new_search_answers_is_dropped(
        self, page, live_server
    ):
        server = open_picker(page, live_server, paged())
        server.hold("more")
        page.locator(MORE).click()
        expect(page.locator(LOADING)).to_be_visible()

        page.locator(SEARCH).fill("ap")
        expect(page.locator(LINKS)).to_have_text(["Found"])
        server.release(page, "more")
        wait_until_still(page)

        expect(page.locator(LINKS)).to_have_text(["Found"])


GROUPED = PICKER.replace("<c-nav-picker ", '<c-nav-picker group="owner.name" ')
SECTIONS = "#picker ul.menu > li"
HEADINGS = "#picker h2:visible"


def owned(label, owner=None):
    """One result owned by ``owner``, or with no owner at all."""
    return {**link(label), **({"owner": {"name": owner}} if owner else {})}


class TestHeadings:
    """Links are listed under headings by the value at the ``group`` path."""

    def test_the_groups_are_headed_in_the_order_they_first_appear(
        self, page, live_server
    ):
        results = [owned("One", "B"), owned("Two", "A"), owned("Three", "B")]
        open_picker(page, live_server, lambda url: {"results": results}, GROUPED)

        expect(page.locator(HEADINGS)).to_have_text(["B", "A"])
        expect(page.locator(SECTIONS).first.locator("a")).to_have_text(["One", "Three"])
        expect(page.locator(SECTIONS).last.locator("a")).to_have_text(["Two"])

    def test_a_later_page_joins_a_heading_shown_and_heads_a_new_value_last(
        self, page, live_server
    ):
        def answer(url):
            if "page=2" in url:
                results = [owned("Three", "B"), owned("Four", "C")]
                return {"results": results, "next": None}
            results = [owned("One", "B"), owned("Two", "A")]
            return {"results": results, "next": f"{ADDRESS}?page=2"}

        open_picker(page, live_server, answer, GROUPED)
        expect(page.locator(LINKS)).to_have_count(2)

        page.locator(MORE).click()

        expect(page.locator(HEADINGS)).to_have_text(["B", "A", "C"])
        expect(page.locator(SECTIONS).first.locator("a")).to_have_text(["One", "Three"])
        expect(page.locator(SECTIONS).last.locator("a")).to_have_text(["Four"])

    def test_a_link_with_no_value_has_no_heading_and_keeps_its_first_place(
        self, page, live_server
    ):
        results = [
            owned("One", "A"),
            owned("Two"),
            owned("Three", "B"),
            owned("Four"),
        ]
        open_picker(page, live_server, lambda url: {"results": results}, GROUPED)

        expect(page.locator(HEADINGS)).to_have_text(["A", "B"])
        expect(page.locator(SECTIONS)).to_have_count(3)
        expect(page.locator(SECTIONS).nth(1).locator("a")).to_have_text(["Two", "Four"])

    def test_a_picker_with_no_group_draws_no_headings(self, page, live_server):
        results = [owned("One", "B"), owned("Two", "A")]
        open_picker(page, live_server, lambda url: {"results": results})

        expect(page.locator(LINKS)).to_have_count(2)
        expect(page.locator("#picker h2")).to_be_hidden()


ROW_TEMPLATE = (
    "<a :href='item.url' class='mine'>"
    "<b x-text='item.label'></b> <i x-text='item.note'></i></a>"
)


def with_row(markup):
    """``markup`` with a row template of its own in the menu part's slot."""
    return markup.replace(
        "<c-nav-picker.menu />",
        f"<c-nav-picker.menu>{ROW_TEMPLATE}</c-nav-picker.menu>",
    )


def noted(label, owner=None):
    """One result carrying a note besides its label and address."""
    return {**owned(label, owner), "note": f"About {label}"}


class TestRowTemplate:
    """A row template in the menu part draws every link, in place of the default."""

    def test_each_result_is_drawn_once_from_it_with_its_own_values(
        self, page, live_server
    ):
        results = [noted("One"), noted("Two")]
        open_picker(
            page, live_server, lambda url: {"results": results}, with_row(PICKER)
        )

        expect(page.locator("#picker a.mine")).to_have_count(2)
        expect(page.locator(LINKS)).to_have_count(2)
        expect(page.locator("#picker a.mine i")).to_have_text(
            ["About One", "About Two"]
        )
        expect(page.locator("#picker a.mine").first).to_have_attribute("href", "/one/")

    def test_the_rows_sit_under_their_headings(self, page, live_server):
        results = [noted("One", "B"), noted("Two", "A"), noted("Three", "B")]
        open_picker(
            page,
            live_server,
            lambda url: {"results": results},
            with_row(GROUPED),
        )

        expect(page.locator(HEADINGS)).to_have_text(["B", "A"])
        expect(page.locator(LINKS)).to_have_count(3)
        expect(page.locator(SECTIONS).first.locator("a.mine i")).to_have_text(
            ["About One", "About Three"]
        )
        expect(page.locator(SECTIONS).last.locator("a.mine i")).to_have_text(
            ["About Two"]
        )

    def test_links_that_show_more_adds_are_drawn_from_it(self, page, live_server):
        def answer(url):
            if "page=2" in url:
                return {"results": [noted("Three")], "next": None}
            return {
                "results": [noted("One"), noted("Two")],
                "next": f"{ADDRESS}?page=2",
            }

        open_picker(page, live_server, answer, with_row(PICKER))
        expect(page.locator("#picker a.mine")).to_have_count(2)

        page.locator(MORE).click()

        expect(page.locator("#picker a.mine")).to_have_count(3)
        expect(page.locator(LINKS)).to_have_count(3)
        expect(page.locator("#picker a.mine i").last).to_have_text("About Three")
