"""Tests for the component helpers in ``mvp.templatetags.mvp``."""

from importlib import import_module

import pytest
from django.template import Context, Template
from django.utils.safestring import mark_safe
from django.utils.translation import gettext_lazy
from django_cotton.templatetags import Attrs

from mvp.templatetags.mvp import (
    BREAKPOINT_WIDTHS,
    breakpoint_px,
    slot_has_focusable,
    without_attrs,
)


def _render(template_str, context_dict=None):
    """Render a template fragment with {% load mvp %} prepended."""
    t = Template(f"{{% load mvp %}}{template_str}")
    return t.render(Context(context_dict or {}))


class TestBreakpointPx:
    """``breakpoint_px`` turns a sidebar breakpoint name into its Tailwind width."""

    @pytest.mark.parametrize(("name", "px"), [("sm", 640), ("2xl", 1536)])
    def test_a_breakpoint_resolves_its_own_width(self, name, px):
        assert BREAKPOINT_WIDTHS[name] == px
        assert breakpoint_px(name) == px

    @pytest.mark.parametrize("name", ["bogus", None, "never"])
    def test_anything_else_takes_the_lg_width(self, name):
        assert breakpoint_px(name) == BREAKPOINT_WIDTHS["lg"] == 1024


class TestAppIsInstalledFilter:
    def test_installed_app_is_true_inside_an_if(self):
        result = _render('{% if "mvp"|app_is_installed %}yes{% else %}no{% endif %}')
        assert result == "yes"

    def test_absent_app_is_false_inside_an_if(self):
        result = _render(
            '{% if "not_a_real_app_anyone_installed"|app_is_installed %}'
            "yes{% else %}no{% endif %}"
        )
        assert result == "no"


class TestRootAttr:
    def _attr(self, html, name="data-x"):
        return _render("{{ html|root_attr:name }}", {"html": html, "name": name})

    def test_returns_the_attribute_of_the_first_element(self):
        assert self._attr('<div data-x="start" id="a">text</div>') == "start"

    def test_ignores_the_attribute_on_a_later_element(self):
        assert self._attr('<div id="a"></div><div data-x="end"></div>') == ""

    def test_ignores_the_attribute_on_a_nested_element(self):
        assert self._attr('<div id="a"><p data-x="end"></p></div>') == ""

    def test_ignores_the_attribute_text_inside_content(self):
        assert self._attr('<div id="a">data-x="end"</div>') == ""

    def test_ignores_leading_text_and_comments_before_the_first_element(self):
        html = '  <!-- note -->  text <div data-x="start"></div>'
        assert self._attr(html) == "start"

    def test_a_missing_attribute_is_empty(self):
        assert self._attr('<div id="a"></div>') == ""

    @pytest.mark.parametrize("html", ["", "just text"])
    def test_input_with_no_element_is_empty(self, html):
        assert self._attr(html) == ""

    def test_a_non_string_is_empty(self):
        assert self._attr(None) == ""

    def test_the_attribute_is_read_from_markup_marked_safe(self):

        assert self._attr(mark_safe('<aside data-x="start"></aside>')) == "start"


class TestThemeChoicesFilter:
    @staticmethod
    def render(choices):
        return Template("{% load mvp %}{{ choices|theme_choices }}").render(
            Context({"choices": choices})
        )

    def test_a_plain_name_is_its_own_label(self):
        assert self.render(["forest"]) == "[(&#x27;forest&#x27;, &#x27;forest&#x27;)]"

    def test_a_pair_keeps_its_name_and_label(self):
        from mvp.templatetags.mvp import theme_choices

        assert theme_choices([("dracula", "Night")]) == [("dracula", "Night")]

    def test_a_list_pair_reads_like_a_tuple_pair(self):
        from mvp.templatetags.mvp import theme_choices

        assert theme_choices([["dracula", "Night"]]) == [("dracula", "Night")]

    def test_a_mixed_list_keeps_its_order(self):
        from mvp.templatetags.mvp import theme_choices

        assert theme_choices(["forest", ("dracula", "Night")]) == [
            ("forest", "forest"),
            ("dracula", "Night"),
        ]

    def test_a_lazy_label_is_kept_lazy(self):
        from mvp.templatetags.mvp import theme_choices

        label = gettext_lazy("Night")

        assert theme_choices([("dracula", label)])[0][1] is label

    def test_no_choices_is_an_empty_list(self):
        from mvp.templatetags.mvp import theme_choices

        assert theme_choices([]) == []


class TestSlotHasFocusable:
    def test_only_what_the_keyboard_reaches_counts(self):
        reached = [
            '<a href="/x">X</a>',
            "<button>X</button>",
            '<input type="search">',
            "<select></select>",
            '<span tabindex="0">X</span>',
        ]
        not_reached = [
            "<span>X</span>",
            "<a>X</a>",
            "<button disabled>X</button>",
            '<input type="hidden">',
            '<span tabindex="-1">X</span>',
            '<a href="/x" tabindex="-1">X</a>',
            "",
        ]

        wrong = [m for m in reached if not slot_has_focusable(m)]
        wrong += [m for m in not_reached if slot_has_focusable(m)]

        assert wrong == []


class TestWithoutAttrs:
    def test_it_drops_the_named_attributes_and_keeps_the_rest(self):
        attrs = Attrs({"data-a": True, "x-data": "mine", "x-ref": "r"})

        assert without_attrs(attrs, "x-data, data-b") == {"data-a": True, "x-ref": "r"}

    def test_no_attributes_give_an_empty_dict(self):
        assert without_attrs(None, "x-data") == {}


class TestLoadMvpCarriesTheSplitLibraries:
    """``{% load mvp %}`` keeps every tag and filter that moved to a library of its own."""

    LIBRARIES = ("mvp_brand", "mvp_docs", "mvp_filtering", "mvp_formsets", "mvp_list")

    def test_every_tag_and_filter_of_each_library_is_in_mvp(self):
        merged = import_module("mvp.templatetags.mvp").register
        missing = []
        for name in self.LIBRARIES:
            library = import_module(f"mvp.templatetags.{name}").register
            missing += [
                f"{name}.{key}" for key in library.tags.keys() - merged.tags.keys()
            ]
            missing += [
                f"{name}.{key}"
                for key in library.filters.keys() - merged.filters.keys()
            ]

        assert missing == []

    def test_a_library_loads_on_its_own(self):
        rendered = Template("{% load mvp_brand %}{% logo_url height=40 %}").render(
            Context({})
        )

        assert rendered.endswith("logo.svg")
