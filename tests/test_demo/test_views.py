"""Tests for demo.views.UtilityClassesView.

Source: demo/views.py, demo/urls.py

Renders docs/utility-classes.md inside the demo app so the page behaves like
its sibling component-doc pages instead of linking out to GitHub.
"""

import warnings

import pytest
from bs4 import BeautifulSoup
from django.urls import reverse

from demo.views import ProductListView
from mvp.warnings import MVPDeprecationWarning
from tests.factories import ProductFactory


@pytest.mark.django_db
class TestUtilityClassesView:
    def test_drops_the_markdown_h1_so_the_page_has_one_heading(self, client):
        response = client.get(reverse("utility-classes"))
        content = response.content.decode()

        # The page chrome supplies the heading, so the file's own H1 must not
        # be rendered on top of it.
        assert content.count("<h1") == 1


@pytest.mark.django_db
class TestProductListView:
    """The product list arranges its filters with a layout on its filter form."""

    def draw(self, client):
        ProductFactory(status="published")
        response = client.get(reverse("product-list"))
        return response, BeautifulSoup(response.content, "html.parser")

    def test_the_view_names_no_toolbar_filters(self):
        assert not getattr(ProductListView, "toolbar_filters", None)

    def test_the_filter_row_holds_the_featured_select_status_category_and_more(
        self, client
    ):
        _, soup = self.draw(client)

        row = soup.find(id="mvp-list-filter-row")
        names = [el["name"] for el in row.find_all(attrs={"name": True})]
        assert list(dict.fromkeys(names))[:3] == ["is_featured", "status", "category"]
        assert row.find("select", attrs={"name": "is_featured"}) is not None
        assert row.find("button", attrs={"aria-controls": "filters"}) is not None

    def test_the_panel_holds_the_rest_inside_its_fieldsets(self, client):
        _, soup = self.draw(client)

        panel = soup.find(id="filters")
        legends = [legend.get_text(strip=True) for legend in panel.find_all("legend")]
        assert "Catalogue" in legends
        assert "Price and stock" in legends
        names = {el["name"] for el in panel.find_all(attrs={"name": True})}
        assert {"priority", "sku", "price_min", "stock_min", "is_available"} <= names
        assert not names & {"is_featured", "status", "category"}

    def test_the_list_raises_no_deprecation_warning(self, client):
        with warnings.catch_warnings():
            warnings.simplefilter("error", MVPDeprecationWarning)
            self.draw(client)
