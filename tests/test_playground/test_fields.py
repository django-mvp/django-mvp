"""Tests for the playground fields.

Source: mvp/playground/fields.py
"""

import enum
import importlib

import pytest
from django.core.exceptions import ValidationError

from mvp.playground.fields import SAME_NAME, Choice, Number, Text, Toggle

CHOICES = [("a", "A"), ("b", "B"), ("c", "C")]


class Colour(enum.Enum):
    RED = "red"
    BLUE = "blue"


class Sample:
    """A class a choice can stand for."""


class TestTargets:
    def test_a_field_aims_at_the_attribute_of_its_own_name_by_default(self):
        field = Choice(choices=CHOICES)

        assert field.attribute is SAME_NAME
        assert field.attributes is False
        assert field.context is None
        assert field.key is None
        assert field.drops == ()

    def test_attribute_names_another_attribute(self):
        assert Text(attribute="page_title").attribute == "page_title"

    def test_attribute_false_keeps_the_value_for_the_view(self):
        assert Number(attribute=False).attribute is False

    def test_key_and_drops_aim_at_one_key_of_a_dict(self):
        field = Choice(choices=CHOICES, key="cols", drops=["md", "xl"])

        assert field.key == "cols"
        assert field.drops == ("md", "xl")

    def test_attributes_marks_a_preset_of_several_attributes(self):
        assert Choice(choices=CHOICES, attributes=True).attributes is True

    def test_context_names_a_template_variable(self):
        assert Toggle(context="local_menu").context == "local_menu"

    def test_a_field_is_not_required(self):
        for field in (Choice(choices=CHOICES), Toggle(), Text(), Number()):
            assert field.required is False


class TestChoice:
    def test_a_value_it_offers_is_accepted(self):
        assert Choice(choices=CHOICES).clean("b") == "b"

    def test_a_value_it_does_not_offer_is_refused(self):
        with pytest.raises(ValidationError):
            Choice(choices=CHOICES).clean("z")

    def test_without_values_the_view_gets_the_string(self):
        assert Choice(choices=CHOICES).to_python_value("b") == "b"

    @pytest.mark.parametrize(
        ("python", "raw"),
        [
            (None, "off"),
            (25, "25"),
            (Colour.RED, "red"),
            ([1, 2], "pair"),
            ({"a": 1}, "map"),
            (Sample, "cls"),
        ],
    )
    def test_values_map_both_ways(self, python, raw):
        field = Choice(
            choices=[
                ("off", "Off"),
                ("25", "25"),
                ("red", "Red"),
                ("pair", "Pair"),
                ("map", "Map"),
                ("cls", "Class"),
            ],
            values={
                "off": None,
                "25": 25,
                "red": Colour.RED,
                "pair": [1, 2],
                "map": {"a": 1},
                "cls": Sample,
            },
        )

        assert field.to_python_value(raw) == python
        assert field.from_python_value(python) == raw

    def test_a_value_the_view_holds_without_a_mapping_is_its_own_string(self):
        field = Choice(choices=[("1", "One"), ("2", "Two")])

        assert field.from_python_value(2) == "2"

    def test_a_value_matching_no_choice_has_no_form_value(self):
        assert Choice(choices=CHOICES).from_python_value("z") is None
        assert Choice(choices=CHOICES).from_python_value(None) is None


class TestToggle:
    def test_it_converts_to_a_boolean(self):
        field = Toggle()

        assert field.to_python_value("on") is True
        assert field.to_python_value("") is False

    def test_it_converts_back_to_the_form_value(self):
        field = Toggle()

        assert field.from_python_value(True) == "on"
        assert field.from_python_value(False) == ""

    def test_values_give_the_off_and_on_python_values(self):
        field = Toggle(values=("", "Some text"))

        assert field.to_python_value("on") == "Some text"
        assert field.to_python_value("") == ""

    def test_a_pair_of_values_converts_back(self):
        field = Toggle(values=(None, False))

        assert field.from_python_value(False) == "on"
        assert field.from_python_value(None) == ""

    def test_any_other_value_reads_as_on_when_it_is_as_truthy_as_the_on_value(self):
        field = Toggle(values=("", "Some text"))

        assert field.from_python_value("Other text") == "on"
        assert field.from_python_value("") == ""

    def test_a_callable_has_no_form_value(self):
        assert Toggle().from_python_value(lambda: 1) is None

    def test_values_that_differ_in_type_only_are_told_apart(self):
        field = Toggle(values=(0, False))

        assert field.from_python_value(False) == "on"
        assert field.from_python_value(0) == ""


class TestText:
    def test_it_keeps_what_it_is_sent_including_nothing(self):
        field = Text()

        assert field.to_python_value("Hello") == "Hello"
        assert field.to_python_value("") == ""

    def test_it_converts_back_to_text(self):
        field = Text()

        assert field.from_python_value("Hello") == "Hello"
        assert field.from_python_value(None) == ""
        assert field.from_python_value(12) == "12"

    def test_it_can_be_emptied(self):
        assert Text().clean("") == ""


class TestNumber:
    def test_it_converts_to_a_number(self):
        assert Number().to_python_value("12") == 12

    def test_an_empty_box_gives_none(self):
        assert Number().to_python_value("") is None
        assert Number().to_python_value("  ") is None

    def test_it_converts_back_to_text(self):
        assert Number().from_python_value(12) == "12"
        assert Number().from_python_value(None) == ""

    def test_a_number_below_the_minimum_is_refused(self):
        with pytest.raises(ValidationError):
            Number(min_value=5).clean("4")

    def test_the_minimum_defaults_to_one(self):
        with pytest.raises(ValidationError):
            Number().clean("0")

    def test_text_that_is_not_a_number_is_refused(self):
        with pytest.raises(ValidationError):
            Number().clean("many")


class TestExports:
    """The names ``mvp.playground`` exports, each importable from the package."""

    @pytest.mark.parametrize("name", ["Choice", "Toggle", "Text", "Number"])
    def test_the_name_imports_from_the_package(self, name):
        package = importlib.import_module("mvp.playground")

        assert hasattr(package, name)
        assert name in package.__all__
