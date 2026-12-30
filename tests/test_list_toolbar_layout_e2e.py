"""A visitor uses a toolbar a layout arranged, in a real browser.

FS-024 US-2.

What these tests settle happens only in a browser: an inline field applying when
it changes, a text field on Enter, a dropdown on Apply, the values of the toolbar
and the panel travelling together, and the toolbar's lines at phone and desktop
width. The markup and the server's states are tested without a browser in
tests/test_views/test_list.py.
"""

import re
from urllib.parse import parse_qs, urlparse

import django_filters
import pytest
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout
from django import forms
from django.urls import path
from mvp_forms.layout import ToolbarDropdown, ToolbarInline
from playwright.sync_api import expect

from tests.conftest import requires_browser, urlconf_of, wait_for_alpine
from tests.factories import ProductFactory
from tests.testapp_models.filters import (
    DropdownsProductFilter,
    PanelOnlyProductFilter,
    ProductFilter,
)
from tests.testapp_models.models import Product
from tests.testapp_models.views import ProductListView
from tests.urls import urlpatterns as site_patterns

pytestmark = [pytest.mark.e2e, requires_browser, pytest.mark.django_db]

DESKTOP = {"width": 1280, "height": 900}
PHONE = {"width": 390, "height": 844}


class ArrangedForm(forms.Form):
    """An inline select and text field, a dropdown of two, and a panel field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            ToolbarInline("status", "name", "released"),
            ToolbarDropdown("priority", "is_available", label="Rank"),
            "sku",
        )


class ArrangedFilter(django_filters.FilterSet):
    q = ProductFilter.base_filters["q"]
    status = django_filters.ChoiceFilter(choices=Product.STATUS_CHOICES, label="Status")
    name = django_filters.CharFilter(lookup_expr="icontains", label="Name")
    priority = django_filters.ChoiceFilter(
        choices=Product.PRIORITY_CHOICES, label="Priority"
    )
    is_available = django_filters.BooleanFilter(label="Available")
    sku = django_filters.CharFilter(label="SKU")
    released = django_filters.DateFilter(
        field_name="release_date",
        label="Released",
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    o = ProductFilter.base_filters["o"]

    class Meta:
        model = Product
        fields: list[str] = []
        form = ArrangedForm


class ArrangedListView(ProductListView):
    """The product list arranged by the layout above."""

    filterset_class = ArrangedFilter


class DropdownsListView(ProductListView):
    """The product list with its filters in dropdowns and the panel."""

    filterset_class = DropdownsProductFilter


class PanelOnlyListView(ProductListView):
    """The product list with every filter in the panel."""

    filterset_class = PanelOnlyProductFilter


ARRANGED_PAGE = "/arranged/"
DROPDOWNS_PAGE = "/dropdowns/"
PANEL_ONLY_PAGE = "/panel-only/"
ARRANGED_URLCONF = urlconf_of(
    path(ARRANGED_PAGE.strip("/") + "/", ArrangedListView.as_view()),
    path(DROPDOWNS_PAGE.strip("/") + "/", DropdownsListView.as_view()),
    path(PANEL_ONLY_PAGE.strip("/") + "/", PanelOnlyListView.as_view()),
    *site_patterns,
)


def open_page(page, live_server, address, viewport=DESKTOP):
    page.set_viewport_size(viewport)
    page.goto(f"{live_server.url}{address}")
    wait_for_alpine(page)


def wait_for_query(page, expected):
    page.wait_for_url(
        lambda url: parse_qs(urlparse(url).query, keep_blank_values=True) == expected
    )


def count_submits(page):
    """Count the filter form's submissions from now on, in window.mvpSubmits.

    A submission starts in the same task as the change that asks for it, so a
    count read straight after an input event says whether that input submitted.
    """
    page.evaluate(
        "window.mvpSubmits = 0;"
        "document.addEventListener('submit', () => window.mvpSubmits++, true)"
    )


@pytest.fixture
def products(db):
    return ProductFactory.create_batch(6, status="published", is_featured=False)


@pytest.mark.urls(ARRANGED_URLCONF)
class TestInlineFieldsApply:
    def test_changing_the_inline_select_updates_the_address_in_place(
        self, page, live_server, products
    ):
        open_page(page, live_server, ARRANGED_PAGE)
        page.evaluate("window.mvpProbe = true")

        page.locator(".mvp-toolbar-inline select[name=status]").select_option("draft")

        wait_for_query(page, {"status": ["draft"]})
        assert page.evaluate("window.mvpProbe === true")

    def test_typing_in_the_inline_text_field_applies_on_enter(
        self, page, live_server, products
    ):
        open_page(page, live_server, ARRANGED_PAGE)

        count_submits(page)

        field = page.locator(".mvp-toolbar-inline input[name=name]")
        field.fill("lamp")
        assert page.evaluate("window.mvpSubmits") == 0
        field.press("Enter")

        wait_for_query(page, {"name": ["lamp"]})

    def test_a_date_waits_for_enter_rather_than_applying_while_typed(
        self, page, live_server, products
    ):
        open_page(page, live_server, ARRANGED_PAGE)
        count_submits(page)

        field = page.locator(".mvp-toolbar-inline input[name=released]")
        field.fill("2026-01-31")
        assert page.evaluate("window.mvpSubmits") == 0
        field.press("Enter")

        wait_for_query(page, {"released": ["2026-01-31"]})

    def test_a_dropdown_of_two_fields_applies_both_on_apply(
        self, page, live_server, products
    ):
        open_page(page, live_server, ARRANGED_PAGE)
        page.get_by_role("button", name="Rank").click()
        panel = page.locator(".mvp-toolbar-dropdown-panel")
        panel.locator("select[name=priority]").select_option(index=1)
        panel.locator("select[name=is_available]").select_option("true")

        panel.get_by_role("button", name="Apply").click()

        priority = Product.PRIORITY_CHOICES[0][0]
        wait_for_query(page, {"priority": [str(priority)], "is_available": ["true"]})
        expect(page.locator(".toolbar-dropdown-chosen")).to_have_count(1)

    def test_clear_all_removes_toolbar_and_panel_values_and_no_chips_are_drawn(
        self, page, live_server, products
    ):
        open_page(page, live_server, f"{ARRANGED_PAGE}?status=draft&sku=ABC")
        expect(page.locator(".mvp-list-refinements")).to_have_count(0)

        page.locator(".mvp-list-status a").click()

        wait_for_query(page, {})
        expect(page.locator("#filters input[name=sku]")).to_have_value("")
        expect(page.locator(".mvp-list-status a")).to_have_count(0)

    def test_an_inline_value_not_yet_applied_travels_with_the_panels_apply(
        self, page, live_server, products
    ):
        open_page(page, live_server, ARRANGED_PAGE)
        page.locator(".mvp-toolbar-inline input[name=name]").fill("lamp")
        page.locator("#filters input[name=sku]").fill("ABC")

        page.locator("#filters button[type=submit]").click()

        wait_for_query(page, {"name": ["lamp"], "sku": ["ABC"]})

    def test_on_a_phone_the_panels_fields_are_in_the_drawer_and_the_rest_stay(
        self, page, live_server, products
    ):
        open_page(page, live_server, ARRANGED_PAGE, PHONE)
        page.locator("[data-mvp-filter-row-toggle]").click()

        toolbar = page.locator(".mvp-list-toolbar")
        expect(page.locator("#filters input[name=sku]")).to_have_count(1)
        expect(page.locator("#filters select[name=status]")).to_have_count(0)
        expect(
            toolbar.locator(".mvp-toolbar-inline select[name=status]")
        ).to_be_visible()
        expect(toolbar.get_by_role("button", name="Rank")).to_be_visible()
        expect(toolbar.locator("input[name=sku]")).to_have_count(0)


PRODUCTS_PAGE = "/products/"
# A page, and a query that applies one filter in its row and one in its panel.
LAID_OUT_PAGES = [
    pytest.param(ARRANGED_PAGE, "status=draft", "sku=ABC", id="arranged"),
    pytest.param(PRODUCTS_PAGE, "is_featured=true", "price_min=5", id="products"),
]


def box(locator):
    return locator.bounding_box()


def sideways_overflow(page):
    return page.evaluate("document.scrollingElement.scrollWidth - window.innerWidth")


@pytest.mark.urls(ARRANGED_URLCONF)
class TestToolbarOnAPhone:
    @pytest.mark.parametrize(("address", "in_row", "in_panel"), LAID_OUT_PAGES)
    def test_search_sort_and_button_share_a_line_with_the_row_below(
        self, page, live_server, products, address, in_row, in_panel
    ):
        open_page(page, live_server, address, PHONE)

        search = box(page.locator(".mvp-list-toolbar-search"))
        button = box(page.locator("[data-mvp-filter-row-toggle]"))
        sort = box(page.locator(".mvp-list-toolbar-controls"))
        assert abs(search["y"] - button["y"]) <= 6
        assert abs(search["y"] - sort["y"]) <= 6
        page.locator("[data-mvp-filter-row-toggle]").click()
        row = box(page.locator(".mvp-list-toolbar-row"))
        assert row["y"] >= search["y"] + search["height"] - 2

    @pytest.mark.parametrize(("address", "in_row", "in_panel"), LAID_OUT_PAGES)
    def test_the_button_opens_and_closes_the_row(
        self, page, live_server, products, address, in_row, in_panel
    ):
        open_page(page, live_server, address, PHONE)
        button = page.locator("[data-mvp-filter-row-toggle]")
        row = page.locator(".mvp-list-toolbar-row")
        expect(button).to_have_attribute("aria-expanded", "false")
        expect(row).to_be_hidden()

        button.click()

        expect(button).to_have_attribute("aria-expanded", "true")
        expect(row).to_be_visible()

        button.click()

        expect(button).to_have_attribute("aria-expanded", "false")
        expect(row).to_be_hidden()

    @pytest.mark.parametrize(("address", "in_row", "in_panel"), LAID_OUT_PAGES)
    def test_the_button_shows_a_dot_while_a_filter_in_the_row_is_set(
        self, page, live_server, products, address, in_row, in_panel
    ):
        open_page(page, live_server, f"{address}?{in_row}&{in_panel}", PHONE)

        expect(page.locator("[data-mvp-filter-row-toggle] ~ .status")).to_be_visible()
        expect(page.locator("[data-mvp-filter-row-toggle] .badge")).to_have_count(0)

    @pytest.mark.parametrize(("address", "in_row", "in_panel"), LAID_OUT_PAGES)
    def test_a_panel_filter_alone_puts_no_dot_on_the_button(
        self, page, live_server, products, address, in_row, in_panel
    ):
        open_page(page, live_server, f"{address}?{in_panel}", PHONE)

        expect(page.locator("[data-mvp-filter-row-toggle] ~ .status")).to_have_count(0)

    @pytest.mark.parametrize(("address", "in_row", "in_panel"), LAID_OUT_PAGES)
    def test_more_opens_the_panel_and_shows_how_many_it_has_applied(
        self, page, live_server, products, address, in_row, in_panel
    ):
        open_page(page, live_server, f"{address}?{in_row}&{in_panel}", PHONE)
        more = page.locator(".mvp-list-toolbar-row").get_by_role(
            "button", name=re.compile("^More")
        )
        expect(more.locator(".badge")).to_have_text("1")

        more.click()

        expect(page.locator("#filters-panel")).to_be_visible()

    def test_scrolling_the_row_leaves_the_search_and_sort_where_they_are(
        self, page, live_server, products
    ):
        open_page(page, live_server, f"{DROPDOWNS_PAGE}?status=draft", PHONE)
        search = page.locator(".mvp-list-toolbar-search")
        sort = page.locator(".mvp-list-toolbar-controls")
        scroller = page.locator(".mvp-list-toolbar-row .mvp-scroller")
        first = scroller.locator("> *").first
        before = (box(search), box(sort), box(first))

        scroller.evaluate("el => { el.scrollLeft = 200; }")
        page.wait_for_function("el => el.scrollLeft > 0", arg=scroller.element_handle())

        assert (box(search), box(sort)) == before[:2]
        assert box(first)["x"] < before[2]["x"]

    def test_a_list_with_only_a_panel_has_a_button_that_opens_it(
        self, page, live_server, products
    ):
        open_page(page, live_server, PANEL_ONLY_PAGE, PHONE)
        expect(page.locator(".mvp-list-toolbar-row")).to_have_count(0)

        page.locator(".mvp-list-toolbar-controls button[aria-controls=filters]").click()

        expect(page.locator("#filters-panel")).to_be_visible()


@pytest.mark.urls(ARRANGED_URLCONF)
class TestToolbarOnADesktop:
    @pytest.mark.parametrize(("address", "in_row", "in_panel"), LAID_OUT_PAGES)
    def test_search_row_and_sort_share_a_line_and_the_row_needs_no_button(
        self, page, live_server, products, address, in_row, in_panel
    ):
        open_page(page, live_server, address)

        row = page.locator(".mvp-list-toolbar-row")
        expect(row).to_be_visible()
        expect(page.locator("[data-mvp-filter-row-toggle]")).to_be_hidden()
        centres = [
            (b["y"] + b["height"] / 2)
            for b in (
                box(page.locator(".mvp-list-toolbar-search")),
                box(row.locator("> *").first),
                box(page.locator(".mvp-list-toolbar-controls")),
            )
        ]
        assert max(centres) - min(centres) <= 12


@pytest.mark.urls(ARRANGED_URLCONF)
class TestManyFiltersNeverWidenThePage:
    @pytest.mark.parametrize("viewport", [PHONE, DESKTOP], ids=["390", "1280"])
    def test_the_page_does_not_scroll_sideways(
        self, page, live_server, products, viewport
    ):
        open_page(page, live_server, DROPDOWNS_PAGE, viewport)

        assert sideways_overflow(page) <= 0
