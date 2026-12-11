"""Tests for the playground settings forms.

Source: mvp/playground/forms.py
"""

import importlib

import pytest

from mvp import utils
from mvp.playground.fields import Choice, Text, Toggle
from mvp.playground.forms import (
    PAGE_WIDTHS,
    TITLE_LAYOUTS,
    PageSettings,
    PlaygroundForm,
)
from mvp.views.base import PageWidth


class Grouped(PlaygroundForm):
    first = Text()
    second = Text()
    third = Toggle()
    loose = Text()
    other_loose = Choice(choices=[("a", "A")])

    sections = [("One", ["second", "first"]), ("Two", ["third"])]


class TestPlaygroundFormGrouping:
    def groups(self, form_class=Grouped):
        return [
            (str(title), [field.name for field in fields])
            for title, fields in form_class().grouped()
        ]

    def test_fields_group_under_their_section_in_the_order_listed(self):
        groups = self.groups()

        assert groups[0] == ("One", ["second", "first"])
        assert groups[1] == ("Two", ["third"])

    def test_unplaced_fields_form_a_last_group_in_declared_order(self):
        groups = self.groups()

        assert len(groups) == 3
        assert groups[-1][1] == ["loose", "other_loose"]

    def test_there_is_no_last_group_when_every_field_is_placed(self):
        class Placed(PlaygroundForm):
            only = Text()
            sections = [("Only", ["only"])]

        assert self.groups(Placed) == [("Only", ["only"])]

    def test_a_section_naming_no_field_of_the_form_is_left_out(self):
        class Sparse(PlaygroundForm):
            only = Text()
            sections = [("Missing", ["gone"]), ("Only", ["only"])]

        assert self.groups(Sparse) == [("Only", ["only"])]

    def test_a_form_without_sections_has_one_group_of_all_its_fields(self):
        class Plain(PlaygroundForm):
            a = Text()
            b = Text()

        assert self.groups(Plain) == [(self.groups(Plain)[0][0], ["a", "b"])]

    def test_the_fields_are_bound_fields_of_the_form(self):
        form = Grouped()

        assert form.grouped()[0][1][0].field is form.fields["second"]


class TestTitleLayouts:
    def test_every_shipped_layout_is_offered(self):
        assert {code for code, label in TITLE_LAYOUTS} == set(utils.TITLE_LAYOUTS)


class TestPageWidths:
    def test_every_size_page_width_has_is_offered(self):
        assert [code for code, label in PAGE_WIDTHS] == [w.value for w in PageWidth]

    def test_the_size_field_offers_them_and_maps_each_to_its_member(self):
        field = PageSettings.base_fields["page_width"]

        assert [code for code, label in field.choices] == [
            code for code, label in PAGE_WIDTHS
        ]
        for width in PageWidth:
            assert field.to_python_value(width.value) is width
            assert field.from_python_value(width) == width.value


class TestPageSettings:
    def placed(self):
        return {name for title, names in PageSettings.sections for name in names}

    def test_it_offers_the_page_title_settings_and_the_size(self):
        assert self.placed() == {
            "hide_title",
            "page_eyebrow",
            "page_title",
            "page_lead",
            "page_title_layout",
            "page_info",
            "page_width",
        }

    def test_every_setting_is_in_a_section_so_no_last_group_is_drawn(self):
        assert self.placed() == set(PageSettings.base_fields)

    def test_the_page_title_section_comes_before_the_page_section(self):
        title_names, page_names = (names for heading, names in PageSettings.sections)

        assert "page_title" in title_names
        assert page_names == ["page_width"]

    def test_the_title_layout_choices_are_the_shipped_layouts(self):
        field = PageSettings.base_fields["page_title_layout"]

        assert {code for code, label in field.choices} == set(utils.TITLE_LAYOUTS)

    def test_hide_title_sets_page_title_to_false_and_off_to_none(self):
        field = PageSettings.base_fields["hide_title"]

        assert field.attribute == "page_title"
        assert field.to_python_value("on") is False
        assert field.to_python_value("") is None

    def test_hide_title_is_declared_after_the_title_so_it_is_applied_last(self):
        names = list(PageSettings.base_fields)

        assert names.index("hide_title") > names.index("page_title")

    def test_the_info_button_declares_the_text_it_shows_when_a_view_has_none(self):
        field = PageSettings.base_fields["page_info"]

        assert field.to_python_value("on")["text"]
        assert field.to_python_value("") == {}

    def test_a_subclass_can_replace_the_info_text(self):
        class Custom(PageSettings):
            page_info = Toggle(values=({}, {"text": "Custom text"}))

        assert Custom.base_fields["page_info"].to_python_value("on") == {
            "text": "Custom text"
        }
        assert PageSettings.base_fields["page_info"].to_python_value("on") != {
            "text": "Custom text"
        }

    def test_a_subclass_adds_its_own_settings_in_a_section_of_its_own(self):
        class Extra(PageSettings):
            rows = Text()
            sections = [*PageSettings.sections, ("Extra", ["rows"])]

        groups = [(str(t), [f.name for f in fs]) for t, fs in Extra().grouped()]

        assert groups[-1] == ("Extra", ["rows"])
        assert len(groups) == 3


class TestExports:
    """The names ``mvp.playground`` exports, each importable from the package."""

    @pytest.mark.parametrize(
        "name", ["PlaygroundForm", "PageSettings", "TITLE_LAYOUTS", "PAGE_WIDTHS"]
    )
    def test_the_name_imports_from_the_package(self, name):
        package = importlib.import_module("mvp.playground")

        assert hasattr(package, name)
        assert name in package.__all__
