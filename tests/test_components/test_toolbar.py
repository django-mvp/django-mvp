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
