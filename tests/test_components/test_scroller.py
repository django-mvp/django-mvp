"""Tests for the <c-mvp.scroller> component."""

import re
from pathlib import Path

import pytest
from django import template
from django.template.context import Context
from django_cotton.compiler_regex import CottonCompiler

compiler = CottonCompiler()

STYLESHEET = Path(__file__).resolve().parents[2] / "mvp/static/css/django-mvp.css"


def render(source, **context):
    """Compile a Cotton source string and render it."""
    return template.Template(compiler.process(source)).render(Context(context))


class TestScroller:
    def test_default_is_one_div_holding_the_items(self):
        html = render(
            "<c-mvp.scroller><button>A</button><button>B</button></c-mvp.scroller>"
        )
        assert html.count("<div") == 1
        assert 'class="mvp-scroller mvp-scroller-gap-2' in html
        assert "<button>A</button><button>B</button>" in html

    @pytest.mark.parametrize("gap", ["1", "4"])
    def test_gap_picks_the_gap_class(self, gap):
        html = render(f'<c-mvp.scroller gap="{gap}">x</c-mvp.scroller>')
        assert f"mvp-scroller-gap-{gap}" in html

    def test_class_and_attributes_are_passed_through(self):
        html = render(
            '<c-mvp.scroller class="extra" aria-label="Filters" tabindex="0">'
            "x</c-mvp.scroller>"
        )
        assert "extra" in html
        assert 'aria-label="Filters"' in html
        assert 'tabindex="0"' in html

    def test_a_row_of_buttons_needs_no_tab_stop_of_its_own(self):
        html = render("<c-mvp.scroller><button>A</button></c-mvp.scroller>")

        assert "tabindex" not in html
        assert "role=" not in html

    def test_a_row_of_plain_chips_is_a_named_tab_stop(self):
        html = render(
            '<c-mvp.scroller aria-label="Active filters">'
            "<span>A</span></c-mvp.scroller>"
        )

        assert 'tabindex="0"' in html
        assert 'role="region"' in html
        assert 'aria-label="Active filters"' in html

    def test_a_row_of_chips_is_named_even_when_the_caller_gives_no_label(self):
        html = render("<c-mvp.scroller><span>A</span></c-mvp.scroller>")

        assert 'role="region"' in html
        assert re.search(r'aria-label="[^"]+"', html)

    def test_a_caller_who_names_the_row_keeps_their_own_name(self):
        html = render(
            '<c-mvp.scroller aria-label="Filters"><span>A</span></c-mvp.scroller>'
        )

        assert html.count("aria-label") == 1
        assert 'aria-label="Filters"' in html

    def test_no_style_or_script_is_written(self):
        html = render("<c-mvp.scroller>x</c-mvp.scroller>")
        assert "<style" not in html
        assert "<script" not in html

    def test_it_does_not_wrap(self):
        html = render("<c-mvp.scroller wrap>x</c-mvp.scroller>")
        assert "mvp-scroller-wrap" not in html


@pytest.fixture(scope="module")
def stylesheet():
    """The committed stylesheet, with whitespace squeezed out."""
    return re.sub(r"\s+", "", STYLESHEET.read_text())


class TestScrollerStylesheet:
    def test_the_row_rules_are_built(self, stylesheet):
        expected = [
            ".mvp-scroller{",
            "scrollbar-width:none",
            ".mvp-scroller::-webkit-scrollbar{display:none",
            ".mvp-scroller>*{flex:none",
            "--fade-start",
            "--fade-end",
            "mask-image:linear-gradient",
            "@property--fade-start",
            "@property--fade-end",
            "@keyframesmvp-fade-start",
            "@keyframesmvp-fade-end",
            "--fade-start:1.25rem",
            "--fade-end:1.25rem",
            "@supports(animation-timeline:scroll())",
        ]
        missing = [rule for rule in expected if rule not in stylesheet]
        assert not missing

    @pytest.mark.parametrize("gap", ["1", "2", "3", "4"])
    def test_each_gap_class_is_built(self, stylesheet, gap):
        assert f".mvp-scroller-gap-{gap}{{gap:" in stylesheet

    def test_there_is_no_wrap_rule_and_no_transition(self, stylesheet):
        assert "mvp-scroller-wrap" not in stylesheet
        rules = re.findall(r"\.mvp-scroller[^{]*\{[^}]*\}", stylesheet)
        assert rules
        assert not [rule for rule in rules if "transition" in rule]
