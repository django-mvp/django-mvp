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

