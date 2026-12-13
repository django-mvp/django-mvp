"""The built stylesheet carries the scroller's rules."""

import re
from pathlib import Path

import pytest

STYLESHEET = Path(__file__).resolve().parent.parent / "mvp/static/css/django-mvp.css"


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
