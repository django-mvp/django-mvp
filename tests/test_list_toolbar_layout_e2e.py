"""A visitor uses a toolbar a layout arranged, in a real browser.

FS-024 US-2.

What these tests settle happens only in a browser: an inline field applying when
it changes, a text field on Enter, a dropdown on Apply, the values of the toolbar
and the panel travelling together, and the toolbar's lines at phone and desktop
width. The markup and the server's states are tested without a browser in
tests/test_views/test_list.py.
"""

from urllib.parse import parse_qs, urlparse

import django_filters
import pytest
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout
from django import forms
from django.urls import path
from mvp_forms.layout import ToolbarDropdown, ToolbarInline
from playwright.sync_api import expect

from demo.filters import ProductFilter
from demo.models import Product
from demo.urls import urlpatterns as demo_patterns
from demo.views import ProductListView
from tests.conftest import requires_browser, urlconf_of, wait_for_alpine
from tests.factories import ProductFactory

pytestmark = [pytest.mark.e2e, requires_browser, pytest.mark.django_db]

DESKTOP = {"width": 1280, "height": 900}
PHONE = {"width": 390, "height": 844}


class ArrangedForm(forms.Form):
    """An inline select and text field, a dropdown of two, and a panel field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            ToolbarInline("status", "name"),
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
    o = ProductFilter.base_filters["o"]

    class Meta:
        model = Product
        fields: list[str] = []
        form = ArrangedForm


class ArrangedListView(ProductListView):
    """The product list arranged by the layout above."""

    filterset_class = ArrangedFilter


ARRANGED_PAGE = "/arranged/"
ARRANGED_URLCONF = urlconf_of(
    path(ARRANGED_PAGE.strip("/") + "/", ArrangedListView.as_view()),
    *demo_patterns,
)


def open_page(page, live_server, address, viewport=DESKTOP):
    page.set_viewport_size(viewport)
    page.goto(f"{live_server.url}{address}")
    wait_for_alpine(page)


def wait_for_query(page, expected):
    page.wait_for_url(
        lambda url: parse_qs(urlparse(url).query, keep_blank_values=True) == expected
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
