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
from tests.test_demo.factories import ProductFactory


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

    def test_the_filter_row_holds_the_featured_toggle_status_category_and_more(
        self, client
    ):
        _, soup = self.draw(client)

        row = soup.find(id="mvp-list-filter-row")
        names = [el["name"] for el in row.find_all(attrs={"name": True})]
        assert list(dict.fromkeys(names))[:3] == ["is_featured", "status", "category"]
        assert row.find("input", attrs={"name": "is_featured", "type": "checkbox"})
        assert row.find("select", attrs={"name": "is_featured"}) is None
        assert row.find("button", attrs={"aria-controls": "filters"}) is not None

    def test_the_panel_holds_the_rest(self, client):
        _, soup = self.draw(client)

        panel = soup.find(id="filters")
        names = {el["name"] for el in panel.find_all(attrs={"name": True})}
        assert {"priority", "sku", "price_min", "stock_min", "is_available"} <= names
        assert not names & {"is_featured", "status", "category"}

    def test_the_list_raises_no_deprecation_warning(self, client):
        with warnings.catch_warnings():
            warnings.simplefilter("error", MVPDeprecationWarning)
            self.draw(client)


@pytest.mark.django_db
class TestFeaturedOnly:
    """The product list's "Featured only" switch is on, or not applied."""

    def view(self, client, query=""):
        ProductFactory(name="Lamp", status="published", is_featured=True)
        ProductFactory(name="Desk", status="published", is_featured=False)
        response = client.get(reverse("product-list") + query)
        return response.context

    def names(self, context):
        return sorted(product.name for product in context["object_list"])

    def test_on_keeps_only_the_featured_products(self, client):
        context = self.view(client, "?is_featured=on")

        assert self.names(context) == ["Lamp"]
        assert [r["name"] for r in context["refinements"]] == ["is_featured"]

    def test_off_narrows_nothing_and_is_not_applied(self, client):
        context = self.view(client)

        assert self.names(context) == ["Desk", "Lamp"]
        assert context["refinements"] == []

    def test_a_no_in_the_address_narrows_nothing(self, client):
        context = self.view(client, "?is_featured=false")

        assert self.names(context) == ["Desk", "Lamp"]

    def test_a_no_in_the_address_is_not_applied(self, client):
        context = self.view(client, "?is_featured=false")

        assert context["refinements"] == []
        assert "clear_refinements_url" not in context
        assert context["toolbar_applied"] == 0

    @pytest.mark.parametrize(
        ("query", "ticked"), [("?is_featured=on", True), ("", False)]
    )
    def test_the_switch_is_drawn_ticked_only_while_on(self, client, query, ticked):
        ProductFactory(status="published")
        response = client.get(reverse("product-list") + query)
        soup = BeautifulSoup(response.content, "html.parser")

        switch = soup.select_one("#mvp-list-filter-row input[name=is_featured]")
        assert "toggle" in switch["class"]
        assert switch.has_attr("checked") is ticked
