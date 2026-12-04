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

from demo import urls as demo_urls
from tests.conftest import requires_browser, urlconf_of, wait_for_alpine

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
        path("picker-test/", picker_page), *demo_urls.urlpatterns
    )


def link(label):
    """One result as the picker's default row reads it."""
    return {"label": label, "url": f"/{label.lower()}/"}


class Server:
    """The stubbed address: the requests it received and the answers it gives."""

    def __init__(self, answer):
        self.answer = answer
        self.requests = []

    def handle(self, route, request):
        """Record the request and fulfil it with the answer for its address."""
        self.requests.append(request.url)
        route.fulfill(
            status=200,
            content_type="application/json",
            body=json.dumps(self.answer(request.url)),
        )

    def query(self, index):
        """The query string of the ``index``-th request, as a dict of lists."""
        return parse_qs(urlsplit(self.requests[index]).query)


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
