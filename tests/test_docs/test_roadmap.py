"""Every roadmap item states its status in one of five forms.

The second line of an item is an italic line, and its first segment is the status.
The forms are the ones docs/ROADMAP.md lists, so a tool can read them.
"""

import re

import pytest

from tests.test_docs.documents import ROOT

ROADMAP = (ROOT / "docs" / "ROADMAP.md").read_text(encoding="utf-8")

HEADING = re.compile(r"^### (R\d+) — (.+)$", re.M)
STATUS = re.compile(
    r"^(delivered in .+|verified against .+|resolve|feature|multi-feature"
    r"|served by R\d+|rejected.*)$"
)

ITEMS = list(HEADING.finditer(ROADMAP))


def meta_line(item: re.Match) -> str:
    """Return the italic line under an item's heading."""
    following = ROADMAP[item.end() :].lstrip("\n").splitlines()[0]
    return following


class TestRoadmapStatus:
    def test_the_roadmap_has_items(self):
        assert len(ITEMS) > 25

    @pytest.mark.parametrize("item", ITEMS, ids=[m.group(1) for m in ITEMS])
    def test_an_item_states_its_status_in_one_of_the_five_forms(self, item):
        line = meta_line(item)

        assert line.startswith("*") and line.endswith("*"), f"{item.group(1)}: {line}"
        first = line.strip("*").split(" · ")[0]
        assert STATUS.match(first), f"{item.group(1)} reads {first!r}"

    @pytest.mark.parametrize("item", ITEMS, ids=[m.group(1) for m in ITEMS])
    def test_a_heading_carries_no_status_of_its_own(self, item):
        assert "delivered" not in item.group(2).lower(), item.group(1)

    def test_every_item_is_listed_once(self):
        numbers = [m.group(1) for m in ITEMS]

        assert len(numbers) == len(set(numbers))
