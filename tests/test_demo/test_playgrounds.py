"""Tests for the demo's page playgrounds: one page per kind of view.

Each playground is a packaged view with a Configure panel. These tests read the
view's context and the saved data, so they hold what a configuration does, not
how the page is worded.

Source: demo/playgrounds.py, demo/urls.py, demo/menus.py
"""

import pytest
from bs4 import BeautifulSoup
from django.http import Http404
from django.urls import reverse

from demo.models import Product, Project
from demo.playgrounds import pick_product
from tests.test_demo.factories import OrderLineFactory, ProductFactory

KINDS = ["page", "list", "form", "detail", "delete"]


def playground_url(kind, query=""):
    """Return a playground's address with the panel's settings in its query."""
    return f"{reverse(f'playground-{kind}')}{query}"


@pytest.mark.django_db
class TestEveryPlayground:
    def test_every_playground_draws_with_a_configure_panel(self, client):
        ProductFactory()

        failed = [
            kind
            for kind in KINDS
            if not (
                (response := client.get(playground_url(kind))).status_code == 200
                and response.context["playground"]
            )
        ]

        assert failed == []


@pytest.mark.django_db
class TestBasicPlayground:
    def test_the_fill_size_gives_the_page_the_shells_height(self, client):
        response = client.get(playground_url("page", "?set-page_width=fill"))

        assert response.context["page"]["fill"]

    def test_a_hidden_title_draws_no_title(self, client):
        response = client.get(playground_url("page", "?set-hide_title=on"))

        soup = BeautifulSoup(response.content, "html.parser")
        assert soup.select_one("main h1") is None


@pytest.mark.django_db
class TestListPlayground:
    def test_the_view_s_own_settings_draw_the_toolbar_and_the_panel(self, client):
        ProductFactory()

        response = client.get(playground_url("list"))

        toolbar, panel = placed_fields(response.content)
        assert toolbar == ["q", "is_featured", "status", "category"]
        assert "priority" in panel
        assert not set(toolbar) & set(panel)

    def test_the_filters_choice_offers_five_presets(self, client):
        ProductFactory()

        response = client.get(playground_url("list"))

        field = next(
            item
            for section in response.context["playground"]["sections"]
            for item in section["fields"]
            if item["label"] == "Filters"
        )
        assert [choice["label"] for choice in field["choices"]] == [
            "Both",
            "Inline",
            "Dropdowns",
            "Panel only",
            "None",
        ]

    def test_the_inline_preset_draws_one_inline_group_and_the_rest_in_the_panel(
        self, client
    ):
        ProductFactory()

        response = client.get(playground_url("list", "?set-filters=inline"))

        toolbar, panel = placed_fields(response.content)
        assert toolbar == ["q", "status", "is_featured", "is_available"]
        assert {"category", "priority", "price_min"} <= set(panel)

    def test_the_dropdowns_preset_draws_a_scrolling_row_of_dropdowns(self, client):
        ProductFactory()

        response = client.get(playground_url("list", "?set-filters=dropdowns"))

        soup = BeautifulSoup(response.content, "html.parser")
        row = soup.find(id="mvp-list-filter-row")
        assert row.find(class_="mvp-scroller") is not None
        assert len(row.find_all(class_="mvp-toolbar-dropdown-panel")) == 7
        toolbar, panel = placed_fields(response.content)
        assert "priority" in toolbar
        assert {"price_min", "stock_min"} <= set(panel)

    def test_the_panel_only_preset_draws_no_toolbar_field_but_the_search(self, client):
        ProductFactory()

        response = client.get(playground_url("list", "?set-filters=panel"))

        toolbar, panel = placed_fields(response.content)
        assert toolbar == ["q"]
        assert panel[:3] == ["status", "category", "is_featured"]
        assert 'aria-controls="filters"' in response.content.decode()

    def test_the_old_toolbar_preset_is_gone(self, client):
        ProductFactory()

        response = client.get(playground_url("list", "?set-filters=toolbar"))

        assert response.status_code == 200
        assert response.context["playground"]["changes"] == 0

    def test_turning_the_collapsible_row_off_draws_no_row_button(self, client):
        ProductFactory()

        on = client.get(playground_url("list"))
        off = client.get(playground_url("list", "?set-toolbar_collapsible="))

        assert 'aria-controls="mvp-list-filter-row"' in on.content.decode()
        assert 'aria-controls="mvp-list-filter-row"' not in off.content.decode()

    def test_turning_wrap_on_draws_a_wrapping_row_and_no_scroller(self, client):
        ProductFactory()

        response = client.get(playground_url("list", "?set-toolbar_wrap=on"))

        row = BeautifulSoup(response.content, "html.parser").find(
            id="mvp-list-filter-row"
        )
        assert row.find(class_="mvp-scroller") is None
        assert row.find(class_="flex-wrap") is not None

    def test_the_code_names_the_presets_filterset_class(self, client):
        ProductFactory()

        response = client.get(playground_url("list", "?set-filters=dropdowns"))

        assert "DropdownsProductFilter" in response.context["playground"]["code"]

    def test_the_code_names_the_two_settings_when_changed(self, client):
        ProductFactory()

        response = client.get(
            playground_url("list", "?set-toolbar_wrap=on&set-toolbar_collapsible=")
        )

        code = response.context["playground"]["code"]
        assert "toolbar_wrap = True" in code
        assert "toolbar_collapsible = False" in code

    def test_no_filters_draw_neither(self, client):
        ProductFactory()

        response = client.get(playground_url("list", "?set-filters=none"))

        assert placed_fields(response.content) == ([], [])

    @pytest.mark.parametrize(
        ("records", "shown"), [("none", 0), ("few", 5), ("all", 7)]
    )
    def test_limit_records_changes_how_many_products_the_page_lists(
        self, client, records, shown
    ):
        ProductFactory.create_batch(7)

        response = client.get(playground_url("list", f"?set-records={records}"))

        assert len(response.context["object_list"]) == shown

    def test_items_per_page_sets_the_page_size(self, client):
        ProductFactory.create_batch(7)

        response = client.get(playground_url("list", "?set-paginate_by=3"))

        assert len(response.context["object_list"]) == 3
        assert response.context["is_paginated"]

    def test_the_columns_come_from_the_panel(self, client):
        ProductFactory()

        response = client.get(
            playground_url("list", "?set-grid_mobile=2&set-grid_desktop=4")
        )

        grid = response.context["grid_config"]
        assert (grid["cols"], grid["lg"]) == (2, 4)
        assert "md" not in grid
        assert "xl" not in grid


@pytest.mark.django_db
class TestFormPlayground:
    def test_a_row_set_preset_draws_the_row_set(self, client):
        response = client.get(playground_url("form", "?set-form=rows"))

        assert has_field(response.content, "order_lines-TOTAL_FORMS")

    def test_two_row_sets_are_both_drawn(self, client):
        response = client.get(playground_url("form", "?set-form=two_sets"))

        assert has_field(response.content, "tasks-TOTAL_FORMS")
        assert has_field(response.content, "notes-TOTAL_FORMS")

    def test_posting_two_row_sets_saves_nothing(self, client):
        data = {
            "name": "Website revamp",
            "tasks-TOTAL_FORMS": "1",
            "tasks-INITIAL_FORMS": "0",
            "tasks-MIN_NUM_FORMS": "0",
            "tasks-MAX_NUM_FORMS": "1000",
            "tasks-0-title": "Design mockups",
            "notes-TOTAL_FORMS": "1",
            "notes-INITIAL_FORMS": "0",
            "notes-MIN_NUM_FORMS": "0",
            "notes-MAX_NUM_FORMS": "1000",
            "notes-0-text": "Kickoff meeting notes",
        }

        response = client.post(playground_url("form", "?set-form=two_sets"), data=data)

        assert response.status_code == 302
        assert not Project.objects.exists()

    def test_a_form_with_a_layout_helper_is_wrapped_in_one_form_tag(self, client):
        response = client.get(playground_url("form", "?set-form=laid_out"))

        # <c-mvp.form> is the only real <form> around the fields: the helper's
        # form_tag=False must stop crispy nesting a second one inside it.
        assert response.content.decode().count('<form x-data="{form: {}}"') == 1

    def test_the_errors_state_draws_the_forms_errors(self, client):
        response = client.get(playground_url("form", "?set-state=errors"))

        assert response.context["form"].errors

    def test_the_errors_state_draws_a_laid_out_row_sets_errors(self, client):
        response = client.get(
            playground_url("form", "?set-form=laid_out_rows&set-state=errors")
        )

        (formset,) = response.context["inlines"]
        assert formset.forms[0].errors["quantity"]

    def test_a_valid_submission_goes_back_to_the_page_and_saves_nothing(self, client):
        category = ProductFactory().category
        before = Product.objects.count()
        data = {
            "name": "Kettle",
            "slug": "kettle",
            "category": category.pk,
            "price": "10.00",
            "stock": "3",
            "status": "published",
        }

        response = client.post(playground_url("form"), data=data)

        assert response.status_code == 302
        assert Product.objects.count() == before

    def test_an_invalid_submission_draws_the_page_again(self, client):
        response = client.post(playground_url("form"), data={})

        assert response.status_code == 200
        assert response.context["form"].errors


@pytest.mark.django_db
class TestDetailPlayground:
    def test_the_page_shows_the_product_the_panel_chose(self, client):
        ordered = OrderLineFactory().product
        ProductFactory()

        response = client.get(playground_url("detail", "?set-record=ordered"))

        assert response.context["object"] == ordered

    def test_the_tabs_under_the_header_can_be_switched_off(self, client):
        ProductFactory()

        with_tabs = client.get(playground_url("detail"))
        without = client.get(playground_url("detail", "?set-local_menu="))

        assert with_tabs.context["local_menu"] == "ProductMenu"
        assert not without.context["local_menu"]


@pytest.mark.django_db
class TestDeletePlayground:
    def test_confirming_deletes_nothing(self, client):
        product = ProductFactory()

        response = client.post(playground_url("delete"))

        assert response.status_code == 302
        assert Product.objects.filter(pk=product.pk).exists()

    def test_typing_the_name_is_required_when_the_panel_asks_for_it(self, client):
        ProductFactory()

        response = client.post(playground_url("delete", "?set-require_confirmation=on"))

        assert response.status_code == 200
        assert response.context["form"].errors


@pytest.mark.django_db
class TestAnEmptyCatalogue:
    @pytest.mark.parametrize("kind", ["detail", "delete"])
    def test_the_record_playgrounds_answer_404(self, client, kind):
        response = client.get(playground_url(kind))

        assert response.status_code == 404


@pytest.mark.django_db
class TestPickProduct:
    def test_a_long_record_has_the_most_text(self):
        ProductFactory(name="Short", description="x")
        long = ProductFactory(name="Long", description="x" * 200)

        assert pick_product("long") == long

    def test_a_bare_record_has_the_shortest_description_in_its_category(self):
        bare = ProductFactory(description="")
        ProductFactory(category=bare.category, description="Something to say")

        assert pick_product("bare") == bare

    def test_an_ordered_record_has_the_most_order_lines(self):
        ProductFactory()
        busy = ProductFactory()
        OrderLineFactory.create_batch(2, product=busy)
        OrderLineFactory()

        assert pick_product("ordered") == busy

    def test_a_catalogue_with_no_orders_gives_the_first_product(self):
        first = ProductFactory()
        ProductFactory()

        assert pick_product("ordered") == first

    def test_no_products_is_a_404(self):
        with pytest.raises(Http404):
            pick_product("typical")


@pytest.mark.django_db
class TestTheProductCard:
    def test_the_whole_card_opens_the_product_and_delete_still_works(self, client):
        product = ProductFactory(description="Sturdy and quiet.")

        response = client.get(reverse("product-list"))

        soup = BeautifulSoup(response.content, "html.parser")
        detail = reverse("product-detail", args=[product.pk])
        delete = reverse("product-delete", args=[product.pk])
        links = soup.select(f"a[href='{detail}']")
        assert links
        assert all(link.get_text(strip=True) for link in links)
        assert soup.select_one(f"a[href='{delete}']")

    def test_the_card_draws_the_description_when_there_is_one(self, client):
        ProductFactory(description="Sturdy and quiet.")

        response = client.get(reverse("product-list"))

        assert "Sturdy and quiet." in response.content.decode()


def has_field(html, field_name):
    """Whether an input, textarea or select named ``field_name`` is present."""
    return BeautifulSoup(html, "html.parser").find(attrs={"name": field_name})


def placed_fields(content):
    """Return the field names in the toolbar's form and in the filter panel."""
    soup = BeautifulSoup(content, "html.parser")

    def names(element):
        if element is None:
            return []
        found = (el["name"] for el in element.find_all(attrs={"name": True}))
        return list(dict.fromkeys(found))

    return names(soup.find(id="filterForm")), names(soup.find(id="filters"))
