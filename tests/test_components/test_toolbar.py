"""``<c-toolbar>``: a row with a group at the start and a group at the end."""

import re
from pathlib import Path

import pytest

STYLESHEET = Path(__file__).resolve().parents[2] / "mvp/static/css/django-mvp.css"


class TestToolbar:
    def test_the_default_slot_and_the_end_slot_are_two_groups(
        self, cotton_render_string_soup
    ):
        soup = cotton_render_string_soup(
            "<c-toolbar><b id='start'>a</b>"
            "<c-slot name='end'><b id='end'>b</b></c-slot></c-toolbar>"
        )

        groups = soup.find("div").find_all("div", recursive=False)
        assert [g.find("b")["id"] for g in groups] == ["start", "end"]
        assert "ms-auto" in groups[1]["class"]

    def test_an_empty_group_is_not_drawn(self, cotton_render_string_soup):
        soup = cotton_render_string_soup(
            "<c-toolbar><c-slot name='end'><b>b</b></c-slot></c-toolbar>"
        )

        assert len(soup.find("div").find_all("div", recursive=False)) == 1

    def test_class_is_added_to_the_row(self, cotton_render_string_soup):
        soup = cotton_render_string_soup("<c-toolbar class='extra'>a</c-toolbar>")

        classes = soup.find("div")["class"]
        assert "extra" in classes
        assert "flex" in classes

    def test_nothing_is_drawn_when_both_groups_are_empty(
        self, cotton_render_string_soup
    ):
        soup = cotton_render_string_soup(
            "<c-toolbar> <c-slot name='end'> </c-slot></c-toolbar>"
        )

        assert soup.find("div") is None

    def test_row_stacks_below_the_breakpoint_and_pushes_apart_above(
        self, cotton_render_string_soup
    ):
        soup = cotton_render_string_soup(
            "<c-toolbar row='lg'><b id='start'>a</b>"
            "<c-slot name='end'><b id='end'>b</b></c-slot></c-toolbar>"
        )

        row = soup.find("div")
        classes = row["class"]
        assert "flex-col" in classes
        assert "lg:flex-row" in classes
        assert "lg:justify-between" in classes
        groups = row.find_all("div", recursive=False)
        assert [g.find("b")["id"] for g in groups] == ["start", "end"]

    def test_row_true_is_side_by_side_at_every_width(self, cotton_render_string_soup):
        soup = cotton_render_string_soup("<c-toolbar :row='True'>a</c-toolbar>")

        classes = soup.find("div")["class"]
        assert "flex-row" in classes
        assert "flex-col" not in classes

    def test_gap_sets_the_space_between_the_groups_with_row(
        self, cotton_render_string_soup
    ):
        soup = cotton_render_string_soup("<c-toolbar row='md' gap='4'>a</c-toolbar>")

        assert "gap-4" in soup.find("div")["class"]


class TestDeprecatedToolbars:
    """``<c-mvp.toolbar>`` and ``<c-mvp.page.toolbar>`` draw ``<c-toolbar>``."""

    def test_the_mvp_toolbar_draws_a_row_at_md_with_actions_at_the_end(
        self, cotton_render_string_soup
    ):
        soup = cotton_render_string_soup(
            "<c-mvp.toolbar class='extra'><b id='start'>a</b>"
            "<c-slot name='actions'><b id='end'>b</b></c-slot></c-mvp.toolbar>"
        )

        row = soup.find("div")
        assert "md:flex-row" in row["class"]
        assert "extra" in row["class"]
        groups = row.find_all("div", recursive=False)
        assert [g.find("b")["id"] for g in groups] == ["start", "end"]

    def test_the_mvp_toolbar_passes_row_on(self, cotton_render_string_soup):
        soup = cotton_render_string_soup("<c-mvp.toolbar row='xl'>a</c-mvp.toolbar>")

        assert "xl:flex-row" in soup.find("div")["class"]

    def test_the_page_toolbar_draws_its_children_at_the_start(
        self, cotton_render_string_soup
    ):
        soup = cotton_render_string_soup(
            "<c-mvp.page.toolbar class='extra'><b id='start'>a</b></c-mvp.page.toolbar>"
        )

        row = soup.find("div")
        assert "extra" in row["class"]
        assert row.find("b")["id"] == "start"

    def test_the_page_toolbar_draws_nothing_without_children(
        self, cotton_render_string_soup
    ):
        soup = cotton_render_string_soup("<c-mvp.page.toolbar> </c-mvp.page.toolbar>")

        assert soup.find("div") is None


class TestListToolbarBare:
    """``<c-mvp.page.list.toolbar bare>``: the slot is the row itself."""

    def test_bare_draws_the_bare_class_and_no_utility_layout(
        self, cotton_render_string_soup
    ):
        soup = cotton_render_string_soup(
            "<c-mvp.page.list.toolbar :result_count='3' bare>"
            "x</c-mvp.page.list.toolbar>"
        )

        classes = soup.select_one(".mvp-list-toolbar")["class"]
        assert "mvp-list-toolbar-bare" in classes
        assert "flex-wrap" not in classes

    def test_not_bare_keeps_its_utility_classes(self, cotton_render_string_soup):
        soup = cotton_render_string_soup(
            "<c-mvp.page.list.toolbar :result_count='3'>"
            "<c-slot name='summary'>s</c-slot>x</c-mvp.page.list.toolbar>"
        )

        classes = soup.select_one(".mvp-list-toolbar")["class"]
        assert "mvp-list-toolbar-bare" not in classes
        assert "flex-wrap" in classes

    def test_bare_writes_no_inline_style(self, cotton_render_string_soup):
        soup = cotton_render_string_soup(
            "<c-mvp.page.list.toolbar :result_count='3' bare>"
            "x</c-mvp.page.list.toolbar>"
        )

        assert soup.find("style") is None


@pytest.fixture(scope="module")
def stylesheet():
    """The committed stylesheet, with whitespace squeezed out."""
    return re.sub(r"\s+", "", STYLESHEET.read_text())


class TestListToolbarStylesheet:
    def test_the_bare_rules_are_built(self, stylesheet):
        expected = [
            ".mvp-list-toolbar-bare{",
            ".mvp-list-toolbar-bare.mvp-list-toolbar-search{",
            ".mvp-list-toolbar-bare.mvp-list-toolbar-controls{",
            ".mvp-list-toolbar-bare.mvp-list-toolbar-row{",
            ".mvp-list-toolbar-bare.mvp-list-toolbar-row[data-collapsed]{",
            "grid-template-rows:0fr",
            "@media(min-width:48rem){.mvp-list-toolbar-bare",
            "flex:018rem;min-width:12rem",
            "@media(prefers-reduced-motion:reduce)",
        ]
        missing = [rule for rule in expected if rule not in stylesheet]
        assert not missing
