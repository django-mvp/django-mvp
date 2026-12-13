"""Tests for the sheet components: ``<c-bottom-sheet>``, its view, trigger and menu.

Rendered-markup tests: roles, names, relationships and the hooks the sheet's
script reads. Placement, height and focus are proved in a real browser.

Source: mvp/templates/cotton/bottom_sheet/index.html
"""

import pytest

SHEET = """
<c-bottom-sheet id="more" title="Orders" {attrs}>
  <p id="body">The body</p>
  {slots}
</c-bottom-sheet>
"""


@pytest.fixture
def render_sheet(cotton_render_string_soup):
    """Render a sheet with extra attributes and slots."""

    def render(attrs="", slots=""):
        return cotton_render_string_soup(SHEET.format(attrs=attrs, slots=slots))

    return render


class TestSheetStack:
    def test_the_box_is_stacked_with_the_head_body_and_foot_as_its_parts(
        self, render_sheet
    ):
        soup = render_sheet()

        box = soup.select_one(".modal-box")
        assert "hbf" in box["class"]
        assert box.select_one(":scope > .mvpl-header [data-mvp-sheet-head]") is not None
        assert box.select_one(":scope > .mvpl-body #body") is not None
        assert box.select_one(":scope > .mvpl-footer[data-mvp-sheet-foot]") is not None


class TestSheetDialog:
    def test_it_is_a_closed_modal_dialog_named_by_its_title(self, render_sheet):
        soup = render_sheet()

        dialog = soup.select_one("dialog#more")
        assert dialog is not None
        assert dialog.has_attr("open") is False
        title = soup.select_one("#more-title")
        assert dialog["aria-labelledby"] == "more-title"
        assert title.name == "h2"
        assert title.get_text(strip=True) == "Orders"

    def test_the_title_and_the_line_under_it_sit_in_a_div(self, render_sheet):
        soup = render_sheet(attrs='lead="Three open"')

        names = soup.select_one("[data-mvp-sheet-head] h2").parent
        assert names.name == "div"
        assert names.select_one("h2") is not None

    def test_a_fixed_sheets_grab_bar_is_not_a_button(self, render_sheet):
        soup = render_sheet(attrs="fixed")

        grab = soup.select_one("[data-mvp-sheet-grab]")
        assert grab.name != "button"
        assert grab["aria-hidden"] == "true"
        assert not grab.has_attr("tabindex")

    def test_the_grab_bar_is_a_button_with_a_name(self, render_sheet):
        soup = render_sheet()

        grab = soup.select_one("[data-mvp-sheet-grab]")
        assert grab.name == "button"
        assert grab["type"] == "button"
        assert grab["aria-label"]

    def test_the_script_hooks_are_present(self, render_sheet):
        soup = render_sheet()

        dialog = soup.select_one("dialog#more")
        assert dialog.has_attr("data-mvp-sheet")
        assert dialog["x-data"] == "mvpSheet"
        assert soup.select_one("dialog [data-mvp-sheet-head]") is not None
        assert soup.select_one("dialog [data-mvp-sheet-body] #body") is not None

    def test_the_body_slot_is_in_the_scrolling_body(self, render_sheet):
        soup = render_sheet()

        assert soup.select_one("#body").find_parent(attrs={"data-mvp-sheet-body": True})


class TestSheetHead:
    def test_lead_and_icon_are_in_the_head(self, render_sheet):
        soup = render_sheet('lead="Order 14" icon="more"')

        head = soup.select_one("[data-mvp-sheet-head]")
        assert head.select_one("[data-mvp-sheet-lead]").get_text(strip=True) == (
            "Order 14"
        )
        assert head.select_one("h2 [aria-hidden=true], h2 ~ * [aria-hidden=true]")

    def test_the_art_slot_is_in_the_head_and_hidden_from_assistive_technology(
        self, render_sheet
    ):
        soup = render_sheet(slots='<c-slot name="art"><img id="cover" alt=""></c-slot>')

        art = soup.select_one("[data-mvp-sheet-head] #cover")
        assert art.find_parent(attrs={"aria-hidden": "true"}) is not None

    def test_the_lead_sits_in_an_element_with_an_id_derived_from_the_sheets(
        self, render_sheet
    ):
        soup = render_sheet('lead="Order 14"')

        lead = soup.select_one("[data-mvp-sheet-head] #more-lead")
        assert lead.has_attr("data-mvp-sheet-lead")
        assert not lead.has_attr("hidden")
        assert lead.get_text(strip=True) == "Order 14"

    def test_a_sheet_with_no_lead_still_holds_an_empty_hidden_line(self, render_sheet):
        soup = render_sheet()

        lead = soup.select_one("[data-mvp-sheet-head] #more-lead")
        assert lead.has_attr("hidden")
        assert lead.get_text(strip=True) == ""

    def test_the_title_and_the_lead_have_ids_to_swap_by(self, render_sheet):
        soup = render_sheet('lead="Order 14"')

        head = soup.select_one("[data-mvp-sheet-head]")
        assert head.select_one("h2#more-title") is not None
        assert head.select_one("#more-lead") is not None

    def test_no_art_draws_no_art_tile(self, render_sheet):
        soup = render_sheet()

        assert soup.select_one("[data-mvp-sheet-art]") is None

    def test_the_description_slot_describes_the_dialog(self, render_sheet):
        soup = render_sheet(
            slots='<c-slot name="description"><span id="why">Why</span></c-slot>'
        )

        dialog = soup.select_one("dialog#more")
        description = soup.select_one("#more-description")
        assert dialog["aria-describedby"] == "more-description"
        assert description.select_one("#why") is not None

    def test_without_a_description_nothing_describes_the_dialog(self, render_sheet):
        soup = render_sheet()

        assert not soup.select_one("dialog#more").get("aria-describedby")
        assert soup.select_one("#more-description") is None

    def test_without_a_description_the_attribute_is_left_off(self, render_sheet):
        soup = render_sheet()

        assert not soup.select_one("dialog#more").has_attr("aria-describedby")


class TestSheetAttributes:
    def test_attributes_the_sheet_does_not_declare_reach_the_dialog(self, render_sheet):
        soup = render_sheet('data-player-speed-sheet x-ref="speed" aria-live="polite"')

        dialog = soup.select_one("dialog#more")
        assert dialog.has_attr("data-player-speed-sheet")
        assert dialog["x-ref"] == "speed"
        assert dialog["aria-live"] == "polite"

    def test_the_sheets_own_hooks_cannot_be_overridden(self, render_sheet):
        soup = render_sheet(
            'data-mvp-sheet="other" x-data="other" aria-labelledby="other" '
            'aria-describedby="other" data-mvp-sheet-full="other" '
            'data-mvp-sheet-fixed="other"',
        )

        dialog = soup.select_one("dialog#more")
        assert dialog["data-mvp-sheet"] == ""
        assert dialog["x-data"] == "mvpSheet"
        assert dialog["aria-labelledby"] == "more-title"
        assert not dialog.has_attr("aria-describedby")
        assert not dialog.has_attr("data-mvp-sheet-full")
        assert not dialog.has_attr("data-mvp-sheet-fixed")

    def test_a_passed_class_is_added_to_the_dialogs_classes(self, render_sheet):
        soup = render_sheet('class="mine"')

        classes = soup.select_one("dialog#more")["class"]
        assert "mine" in classes
        assert "mvp-sheet" in classes

    def test_lang_goes_on_the_title_and_on_the_lead(self, render_sheet):
        soup = render_sheet('lang="ja" lead="Second line"')

        assert soup.select_one("#more-title")["lang"] == "ja"
        assert soup.select_one("#more-lead")["lang"] == "ja"
        assert not soup.select_one("dialog#more").has_attr("lang")

    def test_without_lang_neither_the_title_nor_the_lead_has_one(self, render_sheet):
        soup = render_sheet('lead="Second line"')

        assert not soup.select_one("#more-title").has_attr("lang")
        assert not soup.select_one("#more-lead").has_attr("lang")


class TestSheetFoot:
    def test_the_foot_is_empty_without_actions(self, render_sheet):
        soup = render_sheet()

        assert soup.select("[data-mvp-sheet-foot] button") == []

    def test_the_head_holds_an_icon_only_close_button_that_submits_nothing(
        self, render_sheet
    ):
        soup = render_sheet()

        buttons = soup.select("[data-mvp-sheet-head] [data-mvp-sheet-close]")
        assert len(buttons) == 1
        assert buttons[0]["type"] == "button"
        assert buttons[0]["aria-label"] == "Close"
        assert buttons[0].get_text(strip=True) == ""

    def test_the_actions_slot_fills_the_foot(self, render_sheet):
        soup = render_sheet(
            slots='<c-slot name="actions"><button id="save" type="submit">'
            "Save</button></c-slot>"
        )

        foot = soup.select_one("[data-mvp-sheet-foot]")
        assert foot.select_one("#save") is not None
        assert len(foot.select("button")) == 1

    def test_no_closing_control_submits_a_form_around_the_sheet(
        self, cotton_render_string_soup
    ):
        soup = cotton_render_string_soup(
            '<form id="outer" method="post"><c-bottom-sheet id="s" title="T">'
            "x</c-bottom-sheet></form>"
        )

        dialog = soup.select_one("#outer dialog")
        assert dialog.find("form") is None
        for button in dialog.select("button"):
            assert button["type"] == "button"


class TestSheetOptions:
    def test_by_default_none_of_the_options_are_set(self, render_sheet):
        dialog = render_sheet().select_one("dialog#more")

        assert dialog.has_attr("data-mvp-sheet-full") is False
        assert dialog.has_attr("data-mvp-sheet-fixed") is False

    def test_full_sets_its_data_attribute(self, render_sheet):
        dialog = render_sheet("full").select_one("dialog#more")

        assert dialog.has_attr("data-mvp-sheet-full")
        assert dialog.has_attr("data-mvp-sheet-fixed") is False

    def test_fixed_sets_its_data_attribute(self, render_sheet):
        dialog = render_sheet("fixed").select_one("dialog#more")

        assert dialog.has_attr("data-mvp-sheet-fixed")
        assert dialog.has_attr("data-mvp-sheet-full") is False


class TestSheetView:
    def test_a_view_is_shown_while_the_sheet_is_on_it(self, render_sheet):
        soup = render_sheet(
            slots='<c-bottom-sheet.view name="confirm"><p id="ask">Sure?</p>'
            "</c-bottom-sheet.view>"
        )

        view = soup.select_one("[data-mvp-sheet-view=confirm]")
        assert view.has_attr("x-show")
        assert "view" in view["x-show"]
        assert view.select_one("#ask") is not None


TRIGGER = (
    '<c-bottom-sheet.trigger for="more" label="Orders" {attrs}>'
    "{slot}</c-bottom-sheet.trigger>"
)


@pytest.fixture
def render_trigger(cotton_render_string_soup):
    """Render a trigger with extra attributes and a slot."""

    def render(attrs="", slot=""):
        return cotton_render_string_soup(TRIGGER.format(attrs=attrs, slot=slot))

    return render


class TestSheetTrigger:
    def test_with_an_address_it_is_a_link_that_announces_a_dialog(self, render_trigger):
        soup = render_trigger('href="/orders/1/"')

        link = soup.select_one("a")
        assert link["href"] == "/orders/1/"
        assert link["aria-haspopup"] == "dialog"
        assert soup.select_one("button") is None

    def test_without_an_address_it_is_a_button(self, render_trigger):
        soup = render_trigger()

        button = soup.select_one("button")
        assert button["type"] == "button"
        assert button["aria-haspopup"] == "dialog"
        assert soup.select_one("a") is None

    def test_the_icon_only_trigger_is_named_for_its_item(self, render_trigger):
        soup = render_trigger()

        button = soup.select_one("button")
        assert "Orders" in button["aria-label"]
        assert button.get_text(strip=True) == ""

    def test_a_worded_trigger_keeps_its_words_and_names_its_item(self, render_trigger):
        soup = render_trigger(slot="Rename")

        button = soup.select_one("button")
        assert "Rename" in button.get_text()
        assert "Orders" in button.get_text()

    def test_it_carries_what_the_script_reads(self, render_trigger):
        soup = render_trigger(
            'href="/x/" view="confirm" returns="back" id="opener"',
        )

        link = soup.select_one("a")
        assert link["data-for"] == "more"
        assert link["data-view"] == "confirm"
        assert link["data-returns"] == "back"
        assert link["id"] == "opener"
        assert link["x-data"] == "mvpSheetTrigger"

    def test_the_icon_is_hidden_from_assistive_technology(self, render_trigger):
        soup = render_trigger()

        assert soup.select_one("button [aria-hidden=true]") is not None
