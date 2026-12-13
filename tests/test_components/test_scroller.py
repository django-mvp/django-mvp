"""Tests for the <c-mvp.scroller> component."""

import pytest
from django import template
from django.template.context import Context
from django_cotton.compiler_regex import CottonCompiler

compiler = CottonCompiler()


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

    def test_no_style_or_script_is_written(self):
        html = render("<c-mvp.scroller>x</c-mvp.scroller>")
        assert "<style" not in html
        assert "<script" not in html

    def test_it_does_not_wrap(self):
        html = render("<c-mvp.scroller wrap>x</c-mvp.scroller>")
        assert "mvp-scroller-wrap" not in html
