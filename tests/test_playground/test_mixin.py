"""Tests for the playground mixin.

Source: mvp/playground/mixin.py
"""

import ast

import pytest
from bs4 import BeautifulSoup
from django.urls import reverse

from mvp.playground import PageSettings, PlaygroundMixin
from mvp.views.base import PageWidth
from tests.factories import ProductFactory
from tests.test_playground import views
from tests.test_playground.views import OwnSettings

pytestmark = [pytest.mark.urls("tests.test_playground.urls"), pytest.mark.django_db]


def body_of_code(code):
    """The lines of the class body of the code a playground shows."""
    tree = ast.parse(code)
    klass = next(node for node in tree.body if isinstance(node, ast.ClassDef))
    return [ast.get_source_segment(code, node) for node in klass.body]


PAGES = ["basic", "list", "form", "detail", "delete"]


@pytest.fixture
def product():
    return ProductFactory()


def address(name, product, **sent):
    """The address of a test view, carrying ``sent`` as ``set-`` values."""
    kwargs = {"pk": product.pk} if name in {"detail", "delete"} else {}
    url = reverse(name, kwargs=kwargs)
    query = "&".join(f"set-{key}={value}" for key, value in sent.items())
    return f"{url}?{query}" if query else url


def get(client, name, product, **sent):
    """Request a test view; return the view it ran and its context."""
    response = client.get(address(name, product, **sent))
    assert response.status_code == 200
    return response.context["view"], response.context


def browser_query(client, name, product, **changed):
    """The query a browser sends for the rendered form, with some values changed.

    A browser sends every named control: the selected choice, each text and
    number box, and for a switch its hidden empty value, then ``on`` when checked.
    """
    form = BeautifulSoup(
        client.get(address(name, product)).content, "html.parser"
    ).select_one("form.mvp-playground-body")
    sent = []
    for control in form.select("input, select, textarea"):
        key = control.get("name")
        kind = control.get("type")
        if control.name == "select":
            chosen = control.select_one("option[selected]") or control.select_one(
                "option"
            )
            sent.append((key, chosen["value"]))
        elif kind in {"radio", "checkbox"}:
            if control.has_attr("checked"):
                sent.append((key, control.get("value", "on")))
        elif control.name == "textarea":
            sent.append((key, control.text))
        else:
            sent.append((key, control.get("value", "")))
    changed = {f"set-{key}": value for key, value in changed.items()}
    return [(key, changed.get(key, value)) for key, value in sent]


def items(context):
    """The field items of the panel, by field name."""
    found = {}
    for section in context["playground"]["sections"]:
        for item in section["fields"]:
            found[item["name"].removeprefix("set-")] = item
    return found


class TestApplyingSentValues:
    @pytest.mark.parametrize("name", PAGES)
    def test_a_value_is_on_the_view_before_it_reads_its_settings(
        self, client, product, name
    ):
        view, context = get(client, name, product, page_lead="Sent lead")

        assert view.get_page_lead() == "Sent lead"
        assert context["page"]["title_args"]["lead"] == "Sent lead"

    def test_a_field_sets_the_attribute_of_its_own_name(self, client, product):
        view, _context = get(client, "basic", product, page_eyebrow="Sent")

        assert view.page_eyebrow == "Sent"

    def test_a_field_names_another_attribute(self, client, product):
        view, _context = get(client, "basic", product, density="loose")

        assert view.density_value == "loose"

    def test_a_field_sets_one_key_of_a_dict_and_drops_the_keys_it_replaces(
        self, client, product
    ):
        view, _context = get(client, "basic", product, columns="3")

        assert view.grid == {"md": 2, "cols": 3}
        assert views.BasicPlayground.grid == {"sm": 1, "md": 2}

    def test_a_preset_sets_several_attributes(self, client, product):
        view, _context = get(client, "basic", product, preset="two")

        assert (view.preset_a, view.preset_b) == (3, 4)

    def test_a_context_setting_goes_to_the_template_context(self, client, product):
        view, context = get(client, "basic", product, hint="on", note="Sent note")

        assert context["show_hint"] is True
        assert context["note_text"] == "Sent note"
        assert not hasattr(view, "show_hint")

    def test_a_value_maps_to_the_python_value_it_stands_for(self, client, product):
        view, _context = get(client, "basic", product, page_width="narrow")

        assert view.page_width is PageWidth.NARROW

    def test_a_value_kept_for_the_view_is_in_playground(self, client, product):
        view, _context = get(client, "basic", product, rows="7")

        assert view.playground["rows"] == 7
        assert not hasattr(view, "rows")

    def test_a_refused_value_is_ignored(self, client, product):
        view, _context = get(client, "basic", product, page_width="enormous")

        assert view.page_width is PageWidth.WIDE

    def test_an_emptied_text_wins_over_the_views_getter(self, client, product):
        view, context = get(client, "list", product, page_title="")

        assert view.get_page_title() == ""
        assert context["page"]["title"] == ""

    def test_an_emptied_text_wins_over_a_getter_the_developer_wrote(
        self, client, product
    ):
        view, _context = get(client, "getter", product, page_lead="")

        assert view.get_page_lead() == ""

    def test_a_hidden_title_wins_over_a_title_text(self, client, product):
        view, context = get(client, "list", product, page_title="Sent", hide_title="on")

        assert view.get_page_title() is False
        assert context["page"]["title"] is False

    def test_a_name_the_form_does_not_declare_changes_nothing(self, client, product):
        view, context = get(
            client,
            "basic",
            product,
            template_name="mvp/other.html",
            page_class="injected",
            extra="1",
        )

        assert view.template_name == "mvp/placeholder_view.html"
        assert view.page_class == views.BasicPlayground.page_class
        assert not hasattr(view, "extra")
        assert "extra" not in context
        assert "template_name" not in context

    def test_the_last_of_repeated_values_counts(self, client, product):
        response = client.get(
            reverse("basic") + "?set-page_lead=first&set-page_lead=last"
        )

        assert response.context["view"].page_lead == "last"

    def test_a_view_with_no_mixin_is_drawn_as_before(self, client):
        response = client.get(reverse("plain") + "?set-page_lead=Sent")

        assert "playground" not in response.context
        assert response.context["view"].page_lead == "A lead"

    def test_a_mixin_with_no_form_leaves_the_page_as_it_was(self, client):
        response = client.get(reverse("unconfigured") + "?set-page_lead=Sent")

        assert "playground" not in response.context
        assert response.context["view"].page_lead == "A lead"
        assert (
            response.context["page"]["title_args"]
            == client.get(reverse("plain")).context["page"]["title_args"]
        )


class TestStartingValues:
    def test_a_list_starts_at_the_models_plural_name(self, client, product):
        _view, context = get(client, "list", product)

        assert items(context)["page_title"]["value"] == "Products"

    def test_an_unset_title_layout_starts_at_the_one_the_config_gives(
        self, client, product
    ):
        view, context = get(client, "basic", product)

        assert items(context)["page_title_layout"]["value"] == (
            view.get_page_title_layout()
        )

    def test_an_empty_info_text_is_an_off_switch(self, client, product):
        _view, context = get(client, "basic", product)

        assert items(context)["page_info"]["value"] == ""
        assert items(context)["page_info"]["on"] is False

    def test_the_value_of_a_getter_the_developer_wrote_is_the_start(
        self, client, product
    ):
        _view, context = get(client, "getter", product)

        assert items(context)["page_lead"]["value"] == "Worked out"

    def test_a_getter_that_fails_gives_the_first_option_or_empty(self, rf, product):
        view = views.DetailPlayground()
        view.setup(rf.get("/"), pk=product.pk)
        form = view.get_playground_form()

        # The view has no object yet, so its title getter fails.
        assert view.playground_own_value("page_title", form.fields["page_title"]) == ""
        assert (
            view.playground_own_value("density", form.fields["density"]) == "tight"
        ), "the attribute is known"
        assert view.playground_own_value("columns", form.fields["columns"]) == "1"

    def test_a_value_sent_wins_over_the_start(self, client, product):
        _view, context = get(client, "list", product, page_title="Sent")

        assert items(context)["page_title"]["value"] == "Sent"

    def test_the_start_is_read_with_the_sent_values_lifted_off_the_view(
        self, client, product
    ):
        _view, context = get(client, "list", product, page_title="Sent", page_lead="x")

        assert context["playground"]["changes"] == 2
        assert items(context)["page_title"]["changed"] is True

        _view, context = get(client, "list", product, page_title="Products")

        assert items(context)["page_title"]["changed"] is False
        assert context["playground"]["changes"] == 0

    def test_a_value_set_back_to_the_start_is_no_change(self, client, product):
        _view, context = get(client, "basic", product, page_width="wide")

        assert items(context)["page_width"]["changed"] is False


class TestInfoSwitch:
    def test_a_views_own_text_starts_the_switch_on(self, client, product):
        view, context = get(client, "info", product)

        assert items(context)["page_info"]["on"] is True
        assert view.get_page_info() == "The view's own words"

    def test_sending_on_keeps_the_views_own_text(self, client, product):
        view, _context = get(client, "info", product, page_info="on")

        assert view.get_page_info() == "The view's own words"

    def test_with_no_text_of_its_own_on_shows_the_text_the_form_declares(
        self, client, product
    ):
        view, context = get(client, "basic", product, page_info="on")

        assert view.get_page_info() == "What this page is for, in a few lines."
        assert items(context)["page_info"]["changed"] is True

    def test_off_shows_no_text(self, client, product):
        view, _context = get(client, "info", product, page_info="")

        assert not view.get_page_info()


class TestBadges:
    def test_a_badge_sits_on_the_choice_it_names(self, client, product):
        _view, context = get(client, "info", product)

        choices = {c["value"]: c for c in items(context)["page_width"]["choices"]}

        assert choices["narrow"]["badge"] == "3"
        assert all(c["badge"] is None for v, c in choices.items() if v != "narrow")

    def test_other_fields_carry_none(self, client, product):
        _view, context = get(client, "info", product)

        assert all(c["badge"] is None for c in items(context)["density"]["choices"])

    def test_by_default_there_are_no_badges(self):
        assert PlaygroundMixin().get_playground_badges() == {}


class TestPanelContext:
    @pytest.mark.parametrize("name", PAGES)
    def test_each_view_holds_the_panel(self, client, product, name):
        _view, context = get(client, name, product)

        assert set(context["playground"]) >= {
            "sections",
            "changes",
            "code",
            "url",
            "reset_url",
            "action",
            "prefix",
        }

    def test_sections_follow_the_forms_order(self, client, product):
        _view, context = get(client, "basic", product)

        sections = context["playground"]["sections"]

        assert [str(section["title"]) for section in sections] == [
            str(title) for title, _names in OwnSettings.sections
        ]
        assert [field["name"] for field in sections[1]["fields"]] == ["set-page_width"]

    def test_a_field_item_carries_what_the_panel_draws(self, client, product):
        _view, context = get(client, "basic", product)
        item = items(context)["page_width"]

        assert item["kind"] == "choice"
        assert item["name"] == "set-page_width"
        assert item["id"] == "id_set-page_width"
        assert item["label"] == PageSettings.base_fields["page_width"].label
        assert item["help"] == PageSettings.base_fields["page_width"].help_text
        assert item["value"] == "wide"
        assert item["changed"] is False
        assert item["textarea"] is False
        assert item["demo_only"] is False
        assert {c["value"] for c in item["choices"]} >= {"narrow", "wide"}
        checked = [c["value"] for c in item["choices"] if c["checked"]]
        assert checked == ["wide"]
        assert set(item["choices"][0]) == {"value", "label", "checked", "badge"}

    def test_a_longer_text_is_a_textarea(self, client, product):
        _view, context = get(client, "basic", product)

        assert items(context)["page_lead"]["textarea"] is True
        assert items(context)["page_title"]["textarea"] is False

    def test_a_field_that_only_keeps_a_value_is_marked(self, client, product):
        _view, context = get(client, "basic", product)

        assert items(context)["rows"]["demo_only"] is True
        assert items(context)["density"]["demo_only"] is False

    def test_a_few_short_options_are_buttons(self, client, product):
        _view, context = get(client, "basic", product)

        assert items(context)["density"]["buttons"] is True

    def test_more_than_five_options_are_a_menu(self, client, product):
        _view, context = get(client, "basic", product)

        assert items(context)["many"]["buttons"] is False

    def test_labels_longer_than_32_characters_in_all_are_a_menu(self, client, product):
        _view, context = get(client, "basic", product)

        assert items(context)["wordy"]["buttons"] is False

    def test_a_toggle_is_a_switch(self, client, product):
        _view, context = get(client, "basic", product, hint="on")

        item = items(context)["hint"]

        assert item["kind"] == "toggle"
        assert item["on"] is True
        assert item["changed"] is True

    def test_the_count_of_changes_and_the_addresses(self, client, product):
        _view, context = get(client, "basic", product, page_lead="X", density="loose")
        panel = context["playground"]

        assert panel["changes"] == 2
        assert panel["action"] == reverse("basic")
        assert panel["prefix"] == "set"
        assert panel["reset_url"] == reverse("basic") + "?set-reset=1"
        assert panel["url"].startswith(reverse("basic") + "?")
        assert "set-page_lead=X" in panel["url"]
        assert "set-density=loose" in panel["url"]

    def test_with_no_changes_the_address_is_the_path_and_the_code_a_placeholder(
        self, client, product
    ):
        _view, context = get(client, "basic", product)

        assert context["playground"]["url"] == reverse("basic")
        assert body_of_code(context["playground"]["code"]) == ["pass"]


class RecordingSession(dict):
    """A session that counts how often it is written."""

    def __init__(self, *args):
        super().__init__(*args)
        self.writes = 0

    def __setitem__(self, key, value):
        self.writes += 1
        super().__setitem__(key, value)


def run(rf, query="", session=None):
    """Run the basic view on a request that may carry a session."""
    request = rf.get(reverse("basic") + query)
    if session is not None:
        request.session = session
    return views.BasicPlayground.as_view()(request)


class TestKeptConfiguration:
    KEY = "mvp.playground:/basic/"

    def test_the_changes_are_kept_in_the_session(self, rf):
        session = RecordingSession()

        run(rf, "?set-page_lead=X", session)

        assert session[self.KEY] == {"page_lead": "X"}

    def test_the_session_is_written_only_when_the_changes_differ(self, rf):
        session = RecordingSession({self.KEY: {"page_lead": "X"}})

        run(rf, "?set-page_lead=X", session)

        assert session.writes == 0

    def test_the_session_key_is_removed_when_there_are_no_changes(self, rf):
        session = RecordingSession({self.KEY: {"page_lead": "X"}})

        run(rf, "?set-page_lead=A+lead", session)

        assert self.KEY not in session

    def test_nothing_is_written_when_there_was_nothing_and_is_nothing(self, rf):
        session = RecordingSession()

        run(rf, "", session)

        assert session.writes == 0
        assert self.KEY not in session

    def test_a_request_with_no_values_uses_the_kept_ones(self, rf):
        session = RecordingSession({self.KEY: {"page_lead": "Kept"}})

        response = run(rf, "", session)

        assert response.context_data["view"].page_lead == "Kept"

    def test_a_site_with_no_session_works_from_the_address_alone(self, rf):
        response = run(rf, "?set-page_lead=X")

        assert response.context_data["view"].page_lead == "X"
        assert response.context_data["playground"]["changes"] == 1

    def test_a_site_with_no_session_still_draws_with_no_values(self, rf):
        response = run(rf)

        assert response.context_data["playground"]["changes"] == 0

    def test_values_in_the_address_replace_the_kept_ones(self, rf):
        session = RecordingSession(
            {self.KEY: {"page_lead": "Kept", "page_eyebrow": "E"}}
        )

        response = run(rf, "?set-page_lead=New", session)

        view = response.context_data["view"]
        assert view.page_lead == "New"
        assert view.page_eyebrow != "E"
        assert session[self.KEY] == {"page_lead": "New"}

    def test_two_pages_keep_their_configurations_apart(self, rf):
        session = RecordingSession()

        run(rf, "?set-page_lead=X", session)
        request = rf.get(reverse("getter") + "?set-page_lead=Y")
        request.session = session
        views.GetterPlayground.as_view()(request)

        assert session[self.KEY] == {"page_lead": "X"}
        assert session["mvp.playground:/getter/"] == {"page_lead": "Y"}

    def test_a_page_keeps_one_configuration_per_session(self, rf):
        first, second = RecordingSession(), RecordingSession()

        run(rf, "?set-page_lead=X", first)
        response = run(rf, "", second)

        assert self.KEY not in second
        assert response.context_data["playground"]["changes"] == 0


class TestReset:
    KEY = "mvp.playground:/basic/"

    def test_reset_draws_the_views_own_settings(self, rf):
        session = RecordingSession({self.KEY: {"page_lead": "Kept"}})

        response = run(rf, "?set-reset=1", session)

        context = response.context_data
        assert context["view"].page_lead == "A lead"
        assert context["playground"]["changes"] == 0
        assert {
            item["changed"]
            for section in context["playground"]["sections"]
            for item in section["fields"]
        } == {False}

    def test_reset_clears_the_kept_configuration(self, rf):
        session = RecordingSession({self.KEY: {"page_lead": "Kept"}})

        run(rf, "?set-reset=1", session)

        assert self.KEY not in session

    def test_reset_wins_over_other_values_in_the_address(self, rf):
        session = RecordingSession({self.KEY: {"page_lead": "Kept"}})

        response = run(rf, "?set-page_lead=New&set-reset=1", session)

        assert response.context_data["view"].page_lead == "A lead"
        assert self.KEY not in session

    def test_reset_on_a_site_with_no_session_draws_the_views_own_settings(self, rf):
        response = run(rf, "?set-page_lead=New&set-reset=1")

        assert response.context_data["playground"]["changes"] == 0


class TestEmptiedText:
    def test_an_emptied_list_title_draws_no_title_text(self, client, product):
        view, context = get(client, "list", product, page_title="")

        assert view.get_page_title() == ""
        assert context["page"]["title"] == ""

    def test_an_emptied_list_title_leaves_the_title_element_out(self, client, product):
        response = client.get(address("list", product, page_title=""))

        assert b"<h1" not in response.content

    def test_hide_title_sends_false_whatever_the_title_field_holds(
        self, client, product
    ):
        view, _context = get(
            client, "basic", product, page_title="Shown", hide_title="on"
        )

        assert view.page_title is False


class TestPageSizes:
    def test_the_size_offers_every_size_the_page_width_has(self, client, product):
        _view, context = get(client, "basic", product)

        offered = [
            choice["value"] for choice in items(context)["page_width"]["choices"]
        ]
        assert offered == [width.value for width in PageWidth]
        assert PageWidth.FILL.value in offered


ASKED_BY_PANEL = {"X-MVP-Playground": "1"}


class TestPushedAddress:
    def test_a_redraw_pushes_only_the_changed_values_as_a_relative_query(
        self, client, product
    ):
        response = client.get(
            address(
                "basic", product, page_lead="X", density="loose", page_width="narrow"
            ),
            headers=ASKED_BY_PANEL,
        )

        pushed = response["HX-Push-Url"]
        assert pushed.startswith("?")
        assert sorted(pushed[1:].split("&")) == [
            "set-density=loose",
            "set-page_lead=X",
            "set-page_width=narrow",
        ]

    def test_a_value_equal_to_the_views_own_is_not_pushed(self, client, product):
        response = client.get(
            address("basic", product, page_lead="A lead", density="tight"),
            headers=ASKED_BY_PANEL,
        )

        assert "set-" not in response["HX-Push-Url"]

    def test_the_pushed_address_does_not_repeat_the_path(self, client, product):
        response = client.get(
            address("detail", product, page_lead="X"), headers=ASKED_BY_PANEL
        )

        assert str(product.pk) not in response["HX-Push-Url"]

    def test_values_are_encoded_in_the_pushed_address(self, client, product):
        response = client.get(
            reverse("basic"), {"set-page_lead": "a&b=c 100%"}, headers=ASKED_BY_PANEL
        )

        assert response["HX-Push-Url"] == "?set-page_lead=a%26b%3Dc+100%25"

    def test_with_no_changes_the_pushed_address_is_the_page_itself(
        self, client, product
    ):
        response = client.get(address("basic", product), headers=ASKED_BY_PANEL)

        assert response["HX-Push-Url"] == reverse("basic")

    def test_an_ordinary_request_pushes_nothing(self, client, product):
        response = client.get(address("basic", product, page_lead="X"))

        assert "HX-Push-Url" not in response

    def test_a_view_with_no_form_pushes_nothing(self, client):
        response = client.get(reverse("unconfigured"), headers=ASKED_BY_PANEL)

        assert "HX-Push-Url" not in response


class TestOpeningALink:
    def test_a_link_with_values_draws_that_configuration_in_a_new_session(
        self, client, product
    ):
        _view, context = get(client, "basic", product, page_lead="Shared")
        fields = items(context)

        assert fields["page_lead"]["value"] == "Shared"
        assert fields["page_lead"]["changed"] is True
        assert context["playground"]["changes"] == 1

    def test_a_link_with_no_values_draws_the_views_own_settings(self, client, product):
        client.get(address("basic", product, page_lead="Shared"))
        client.cookies.clear()

        _view, context = get(client, "basic", product)

        assert context["playground"]["changes"] == 0
        assert items(context)["page_lead"]["value"] == "A lead"

    def test_the_address_of_the_panel_reproduces_the_configuration(
        self, client, product
    ):
        _view, context = get(client, "basic", product, page_lead="X", density="loose")
        client.cookies.clear()

        response = client.get(context["playground"]["url"])

        assert response.context["playground"]["changes"] == 2
        assert items(response.context)["density"]["value"] == "loose"


class TestASubmittedForm:
    """The form as a browser sends it: every field, a hidden value per switch."""

    def test_only_the_field_that_changed_is_applied(self, client, product):
        query = browser_query(client, "basic", product, page_width="narrow")

        response = client.get(reverse("basic"), query)
        view = response.context["view"]

        assert view.playground_applied == {"page_width": PageWidth.NARROW}
        assert response.context["playground"]["changes"] == 1
        assert view.grid == {"sm": 1, "md": 2}
        assert (view.preset_a, view.preset_b) == (0, 0)
        assert view.get_page_title() == "Basic"

    def test_nothing_changed_applies_nothing(self, client, product):
        query = browser_query(client, "basic", product)

        response = client.get(reverse("basic"), query)

        assert response.context["view"].playground_applied == {}
        assert response.context["playground"]["changes"] == 0

    def test_an_emptied_switch_alone_changes_nothing(self, client, product):
        response = client.get(reverse("basic") + "?set-hide_title=")

        assert response.context["playground"]["changes"] == 0
        assert response.context["view"].get_page_title() == "Basic"

    def test_the_address_keeps_only_the_change(self, client, product):
        query = browser_query(client, "basic", product, page_width="narrow")

        response = client.get(
            reverse("basic"), query, headers={"X-MVP-Playground": "1"}
        )

        assert response["HX-Push-Url"] == "?set-page_width=narrow"


class TestANumberSentWithADecimalPoint:
    def test_five_point_zero_is_five(self, client, product):
        response = client.get(address("basic", product, rows="5.0"))

        assert response.status_code == 200
        assert response.context["view"].playground["rows"] == 5


class TestAContextKeyNamedPlayground:
    def test_a_view_without_a_settings_form_draws_no_panel(self, client):
        response = client.get(reverse("stray"))

        assert response.status_code == 200
        assert b'id="mvp-playground' not in response.content
        assert b"mvp-playground-trigger" not in response.content


class TestASwitchSentAsFalseText:
    @pytest.mark.parametrize("sent", ["false", "False", "0"])
    def test_it_is_off_and_the_title_is_not_hidden(self, client, product, sent):
        view, context = get(client, "basic", product, hide_title=sent)

        assert view.get_page_title() == "Basic"
        assert items(context)["hide_title"]["on"] is False


class TestAPathNeedingEncoding:
    def test_a_path_with_a_non_ascii_character_is_percent_encoded(self, rf, product):
        request = rf.get("/produkte/\u20ac/", headers={"X-MVP-Playground": "1"})
        view = views.BasicPlayground()
        view.setup(request)
        view.playground_resolve()

        response = view.render_to_response({})

        assert response["HX-Push-Url"] == "/produkte/%E2%82%AC/"
