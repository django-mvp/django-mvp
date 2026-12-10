"""Tests for the Configure panel and button a playground page draws.

Source: mvp/templates/cotton/mvp/playground/index.html and trigger.html
"""

import pytest
from bs4 import BeautifulSoup
from django.urls import reverse

from tests.factories import ProductFactory

pytestmark = [pytest.mark.urls("tests.test_playground.urls"), pytest.mark.django_db]

PAGES = ["basic", "list", "form", "detail", "delete"]


def page(client, name, query=""):
    """Request a test view and return its parsed page."""
    kwargs = {"pk": ProductFactory().pk} if name in {"detail", "delete"} else {}
    response = client.get(reverse(name, kwargs=kwargs) + query)
    assert response.status_code == 200
    return BeautifulSoup(response.content.decode(), "html.parser")


class TestStage:
    @pytest.mark.parametrize("name", PAGES)
    def test_the_stage_wraps_the_page_and_holds_the_trigger(self, client, name):
        soup = page(client, name)
        stage = soup.select_one("#mvp-playground-stage")
        assert stage is not None
        assert stage.select_one("[data-playground-open]") is not None

    @pytest.mark.parametrize("name", PAGES)
    def test_the_panel_is_drawn_after_the_stage_not_inside_it(self, client, name):
        soup = page(client, name)
        panel = soup.select_one("dialog#mvp-playground")
        assert panel is not None
        assert panel.find_parent(id="mvp-playground-stage") is None
        stage = soup.select_one("#mvp-playground-stage")
        assert stage.find_next("dialog", id="mvp-playground") is panel

    @pytest.mark.parametrize("name", ["plain", "unconfigured"])
    def test_a_view_that_is_not_a_playground_draws_neither(self, client, name):
        soup = page(client, name)
        assert soup.select_one("#mvp-playground-stage") is None
        assert soup.select_one("#mvp-playground") is None
        assert soup.select_one("[data-playground-open]") is None


class TestTrigger:
    def test_it_opens_the_panel(self, client):
        button = page(client, "basic").select_one("[data-playground-open]")
        assert button["aria-controls"] == "mvp-playground"
        assert button["aria-expanded"] == "false"
        assert button["type"] == "button"

    def test_it_shows_how_many_settings_changed(self, client):
        button = page(client, "basic", "?set-page_width=narrow").select_one(
            "[data-playground-open]"
        )
        badge = button.select_one(".badge")
        assert badge.text.strip() == "1"
        assert badge["aria-label"]

    def test_it_has_no_badge_when_nothing_changed(self, client):
        button = page(client, "basic").select_one("[data-playground-open]")
        assert button.select_one(".badge") is None


class TestPanel:
    def test_it_is_a_dialog_named_by_its_title(self, client):
        panel = page(client, "basic").select_one("#mvp-playground")
        assert panel.name == "dialog"
        title = panel.select_one(f"#{panel['aria-labelledby']}")
        assert title is not None
        assert title.text.strip()

    def test_it_has_a_close_button(self, client):
        panel = page(client, "basic").select_one("#mvp-playground")
        close = panel.select_one("[data-playground-close]")
        assert close["aria-label"]

    def test_its_form_asks_the_same_address_with_htmx(self, client):
        form = page(client, "basic").select_one("#mvp-playground form")
        assert form["action"] == reverse("basic")
        assert form["hx-get"] == reverse("basic")
        assert form["hx-target"] == "#mvp-playground-stage"
        assert form["hx-select-oob"] == "#mvp-playground-summary,#mvp-playground-code"
        assert "X-MVP-Playground" in form["hx-headers"]

    def test_a_toggle_is_a_switch_with_an_accessible_name(self, client):
        soup = page(client, "basic")
        switch = soup.select_one("#mvp-playground input[type=checkbox][role=switch]")
        assert switch["name"].startswith("set-")
        label = soup.select_one(f"label[for={switch['id']}]")
        assert label.text.strip()

    def test_a_toggle_that_is_on_is_checked(self, client):
        soup = page(client, "basic", "?set-hint=on")
        assert (
            soup.select_one("#mvp-playground input[name=set-hint][role=switch]")[
                "checked"
            ]
            is not None
        )

    def test_a_short_choice_is_joined_radio_buttons_in_a_named_group(self, client):
        soup = page(client, "basic")
        group = soup.select_one("#mvp-playground [role=radiogroup]")
        assert soup.select_one(f"#{group['aria-labelledby']}").text.strip()
        radios = group.select("input[type=radio]")
        assert len(radios) >= 2
        assert len({radio["name"] for radio in radios}) == 1
        assert sum(1 for radio in radios if radio.has_attr("checked")) == 1

    def test_a_long_choice_is_a_labelled_select(self, client):
        soup = page(client, "basic")
        select = soup.select_one("#mvp-playground select[name=set-many]")
        assert soup.select_one(f"label[for={select['id']}]") is not None
        assert len(select.select("option")) == 6
        assert len(select.select("option[selected]")) == 1

    def test_a_choice_badge_is_drawn_beside_its_option(self, client):
        soup = page(client, "info")
        badges = soup.select("#mvp-playground [role=radiogroup] .badge")
        assert [badge.text.strip() for badge in badges] == ["3"]

    def test_a_number_is_a_labelled_number_input(self, client):
        soup = page(client, "basic", "?set-rows=7")
        box = soup.select_one("#mvp-playground input[type=number][name=set-rows]")
        assert box["value"] == "7"
        assert soup.select_one(f"label[for={box['id']}]") is not None

    def test_a_text_is_a_labelled_input(self, client):
        soup = page(client, "basic")
        box = soup.select_one("#mvp-playground input[type=text][name=set-note]")
        assert soup.select_one(f"label[for={box['id']}]") is not None

    def test_a_text_with_a_textarea_widget_is_a_textarea(self, client):
        soup = page(client, "basic")
        area = soup.select_one("#mvp-playground textarea")
        assert area is not None
        assert area["name"].startswith("set-")

    def test_the_summary_is_a_live_region_carrying_the_address(self, client):
        summary = page(client, "basic", "?set-hint=on").select_one(
            "#mvp-playground-summary"
        )
        assert summary["aria-live"] == "polite"
        assert summary.select_one("[data-playground-url]")["data-playground-url"]

    def test_the_code_block_has_a_copy_button(self, client):
        soup = page(client, "basic")
        assert soup.select_one("#mvp-playground-code") is not None
        copy = soup.select_one("[data-playground-copy]")
        assert copy["data-playground-copy"] == "#mvp-playground-code"

    def test_reset_and_copy_link_are_drawn(self, client):
        soup = page(client, "basic")
        assert soup.select_one("[data-playground-share]") is not None
        reset = soup.select_one("#mvp-playground a[href*=set-reset]")
        assert reset["href"] == reverse("basic") + "?set-reset=1"

    def test_the_script_and_styles_are_not_in_the_template(self, client):
        panel = page(client, "basic").select_one("#mvp-playground")
        assert panel.select_one("script") is None
        assert panel.select_one("style") is None


class TestGuideExample:
    def test_the_guides_view_draws_its_panel_and_button(self, client):
        ProductFactory()
        soup = page(client, "guide")
        assert soup.select_one("#mvp-playground-stage [data-playground-open]")
        assert soup.select_one("#mvp-playground input[name=set-paginate_by][value=off]")
        assert soup.select_one("#mvp-playground input[name=set-show_create_action]")
        assert soup.select_one("#mvp-playground-code") is not None

    def test_the_guides_badge_counts_the_products(self, client):
        ProductFactory.create_batch(3)
        soup = page(client, "guide")
        badge = soup.select_one("#mvp-playground [role=radiogroup] .badge")
        assert badge.text.strip() == "3"
