"""The dialogs' close buttons, the dialog openers and the compact pager, under a
Content-Security-Policy that refuses inline event handlers.

A site that leaves ``'unsafe-inline'`` out of ``script-src`` gets no ``onclick``
or ``onchange`` attribute run, so each of these controls has to work from the
bundled script alone. Only a browser enforces the policy, so each case loads a
test-only page, ``/dialog-controls-test/``, sent with such a policy.
"""

import pytest
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.template import engines
from django.urls import path
from django_cotton.compiler_regex import CottonCompiler
from playwright.sync_api import expect

from tests.conftest import requires_browser, urlconf_of, wait_for_alpine
from tests.urls import urlpatterns as site_patterns

pytestmark = [pytest.mark.e2e, requires_browser]

DESKTOP = {"width": 1280, "height": 800}

# Alpine evaluates its expressions with Function(), so 'unsafe-eval' stays: what
# this policy refuses is inline script, handlers included.
POLICY = "script-src 'self' 'unsafe-eval'"

PAGE = """
{% extends "mvp/base.html" %}
{% block content %}
<c-mvp.page.info :info="info" title="About this page" />

<button type="button" id="open-corner" data-mvp-dialog-open="corner">
  Open corner
</button>
<c-modal id="corner" closable>
  <c-modal.body>A closable dialog with no header.</c-modal.body>
</c-modal>

<form id="outer" method="get" action="/dialog-controls-test/submitted/">
  <input type="hidden" name="sent" value="1">
  <button type="button" id="open-in-form" data-mvp-dialog-open="in-form">Open</button>
  <c-modal id="in-form" closable>
    <c-modal.header title="Inside a form" />
    <c-modal.body>Closing must not submit the form around it.</c-modal.body>
    <c-modal.footer>
      <c-slot name="end">
        <c-button type="button" id="cancel" text="Cancel" data-mvp-dialog-close />
      </c-slot>
    </c-modal.footer>
  </c-modal>
</form>

<c-bottom-sheet id="sheet" title="A sheet">
  <p>What the sheet holds.</p>
</c-bottom-sheet>

<c-mvp.pagination.compact :page_obj="page_obj" />
{% endblock %}
"""


def render_page(source, request, **context):
    """Render a Cotton page source with the request, under the strict policy."""
    template = engines["django"].from_string(CottonCompiler().process(source))
    response = HttpResponse(template.render(context, request))
    response["Content-Security-Policy"] = POLICY
    return response


def controls_page(request):
    """Draw every control on one page."""
    number = request.GET.get("page", "1")
    return render_page(
        PAGE,
        request,
        info={"text": "What this page is for.", "id": "about"},
        page_obj=Paginator(range(50), 10).page(number),
    )


def submitted(request):
    """The page the outer form would reach, had a close button submitted it."""
    return HttpResponse("submitted")


@pytest.fixture(autouse=True)
def dialog_controls_urls(settings):
    settings.ROOT_URLCONF = urlconf_of(
        path("dialog-controls-test/", controls_page),
        path("dialog-controls-test/submitted/", submitted),
        *site_patterns,
    )


@pytest.fixture
def blocked():
    """Every inline handler the browser refuses, as the console reports it."""
    return []


@pytest.fixture
def controls(page, live_server, blocked):
    def record(message):
        if "inline event handler" in message.text:
            blocked.append(message.text)

    page.on("console", record)
    page.set_viewport_size(DESKTOP)
    page.goto(f"{live_server.url}/dialog-controls-test/")
    wait_for_alpine(page)
    return page


def is_open(page, dialog_id):
    return page.evaluate(f"document.getElementById('{dialog_id}').open")


def show(page, dialog_id):
    page.evaluate(f"document.getElementById('{dialog_id}').showModal()")
    expect(page.locator(f"#{dialog_id}")).to_be_visible()


class TestDialogsOpenUnderThePolicy:
    def test_the_page_info_button_opens_its_dialog(self, controls, blocked):
        controls.get_by_role("button", name="About this page").click()

        expect(controls.locator("#about")).to_be_visible()
        assert blocked == []

    def test_a_button_naming_a_dialog_opens_it(self, controls, blocked):
        controls.locator("#open-corner").click()

        expect(controls.locator("#corner")).to_be_visible()
        assert blocked == []


class TestDialogsCloseUnderThePolicy:
    def test_the_corner_button_of_a_dialog_with_no_header_closes_it(
        self, controls, blocked
    ):
        show(controls, "corner")

        controls.locator("#corner .modal-box > button[aria-label='Close']").click()

        expect(controls.locator("#corner")).to_be_hidden()
        assert blocked == []

    def test_the_header_close_button_closes_without_submitting_the_form_around_it(
        self, controls, blocked
    ):
        show(controls, "in-form")

        header = controls.locator("#in-form [data-modal-part='header']")
        header.get_by_role("button", name="Close").click()

        expect(controls.locator("#in-form")).to_be_hidden()
        assert controls.url.endswith("/dialog-controls-test/")
        assert blocked == []

    def test_a_footer_button_marked_to_close_closes_without_submitting(
        self, controls, blocked
    ):
        show(controls, "in-form")

        controls.locator("#cancel").click()

        expect(controls.locator("#in-form")).to_be_hidden()
        assert controls.url.endswith("/dialog-controls-test/")
        assert blocked == []

    def test_a_click_outside_the_box_closes_the_dialog(self, controls, blocked):
        show(controls, "corner")

        controls.mouse.click(10, 10)

        expect(controls.locator("#corner")).to_be_hidden()
        assert blocked == []

    def test_the_sheet_close_button_closes_the_sheet(self, controls, blocked):
        show(controls, "sheet")

        controls.locator("#sheet [data-mvp-sheet-head] [data-mvp-sheet-close]").click()

        expect(controls.locator("#sheet")).to_be_hidden()
        assert not is_open(controls, "sheet")
        assert blocked == []


class TestCompactPagerUnderThePolicy:
    def test_choosing_a_page_goes_to_it(self, controls, blocked):
        controls.get_by_label("Go to page").select_option("3")

        controls.wait_for_url("**/dialog-controls-test/?page=3")
        expect(controls.get_by_label("Go to page")).to_have_value("?page=3")
        assert blocked == []
