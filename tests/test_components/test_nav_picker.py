"""Tests for the nav picker components as the server draws them.

What the script does with the markup is tested in ``test_nav_picker_e2e.py``.
The server promises the root's data attributes, the search box's binding and
accessible name, the row the menu draws and the parts drawn alone.

Source: mvp/templates/cotton/nav_picker/
"""

import pytest

ROW = "<a :href='item.url' class='mine' x-text='item.label'></a>"


@pytest.fixture
def root(cotton_render_string_soup):
    def render(attributes=""):
        soup = cotton_render_string_soup(f"<c-nav-picker url='/find/' {attributes} />")
        return soup.find(attrs={"x-data": "mvpNavPicker"})

    return render


class TestTheRoot:
    def test_it_carries_the_settings_with_their_defaults(self, root):
        picker = root()

        assert picker["data-url"] == "/find/"
        assert picker["data-param"] == "q"
        assert picker["data-results"] == "results"
        assert picker["data-next"] == "next"
        assert picker["data-group"] == ""

    def test_it_carries_the_settings_it_is_given(self, root):
        picker = root("param='words' results='items' next='more' group='owner.name'")

        assert picker["data-param"] == "words"
        assert picker["data-results"] == "items"
        assert picker["data-next"] == "more"
        assert picker["data-group"] == "owner.name"


class TestTheSearchBox:
    def test_it_is_a_search_input_bound_to_the_query(self, cotton_render_string_soup):
        soup = cotton_render_string_soup("<c-nav-picker.search />")

        box = soup.find("input")

        assert box["type"] == "search"
        assert box["x-model"] == "query"

    def test_its_accessible_name_is_its_placeholder(self, cotton_render_string_soup):
        soup = cotton_render_string_soup("<c-nav-picker.search placeholder='Find' />")

        box = soup.find("input")

        assert box["placeholder"] == "Find"
        assert box["aria-label"] == box["placeholder"]

    def test_without_a_placeholder_it_still_has_an_accessible_name(
        self, cotton_render_string_soup
    ):
        soup = cotton_render_string_soup("<c-nav-picker.search />")

        box = soup.find("input")

        assert box["aria-label"]
        assert box["aria-label"] == box["placeholder"]


class TestTheMenu:
    def test_it_draws_the_default_row_without_a_slot(self, cotton_render_string_soup):
        soup = cotton_render_string_soup("<c-nav-picker.menu />")

        link = soup.find("a")

        assert link[":href"] == "item.url"
        assert link.find("span")["x-text"] == "item.label"

    def test_it_draws_the_slots_row_in_its_place(self, cotton_render_string_soup):
        soup = cotton_render_string_soup(
            f"<c-nav-picker.menu>{ROW}</c-nav-picker.menu>"
        )

        assert soup.find("a", class_="mine")
        assert len(soup.find_all(attrs={"x-text": "item.label"})) == 1

    def test_its_three_notes_sit_in_one_status_region(self, cotton_render_string_soup):
        soup = cotton_render_string_soup("<c-nav-picker.menu />")

        notes = soup.select("p[x-show]")
        regions = soup.select("[role=status]")

        assert len(notes) == 3
        assert len(regions) == 1
        assert all(
            note.find_parent(attrs={"role": "status"}) is regions[0] for note in notes
        )
        assert not any(note.has_attr("role") for note in notes)
        assert "x-show" not in regions[0].attrs
        assert "hidden" not in regions[0].attrs

    def test_the_nothing_found_note_has_a_default_and_takes_its_own_text(
        self, cotton_render_string_soup
    ):
        default = cotton_render_string_soup("<c-nav-picker.menu />")
        given = cotton_render_string_soup("<c-nav-picker.menu empty='No pages' />")

        assert default.select("p[x-show]")[2].get_text(strip=True)
        assert given.select("p[x-show]")[2].get_text(strip=True) == "No pages"


class TestTheRowTemplate:
    def test_the_slots_row_is_the_whole_row_and_reads_item(
        self, cotton_render_string_soup
    ):
        row = (
            "<a :href='item.url' class='mine'>"
            "<b x-text='item.label'></b><i x-text='item.note'></i></a>"
        )
        soup = cotton_render_string_soup(
            f"<c-nav-picker.menu>{row}</c-nav-picker.menu>"
        )

        rows = soup.find_all("a", class_="mine")

        assert len(rows) == 1
        assert rows[0].parent.name == "li"
        assert rows[0].find("b")["x-text"] == "item.label"
        assert rows[0].find("i")["x-text"] == "item.note"
        assert not soup.select("a[x-text], span[x-text='item.label']")


class TestShowMore:
    def test_it_is_a_button_with_the_label_it_is_given(self, cotton_render_string_soup):
        soup = cotton_render_string_soup("<c-nav-picker.show-more text='More' />")

        assert soup.find("button").get_text(strip=True) == "More"

    def test_without_a_label_it_still_has_one(self, cotton_render_string_soup):
        soup = cotton_render_string_soup("<c-nav-picker.show-more />")

        assert soup.find("button").get_text(strip=True)


class TestThePickerDrawsOnlyWhatIsPutInside:
    def test_it_adds_no_markup_of_its_own(self, cotton_render_string_soup):
        soup = cotton_render_string_soup(
            "<c-nav-picker url='/x/'><c-nav-picker.search /></c-nav-picker>"
        )

        picker = soup.find(attrs={"x-data": "mvpNavPicker"})

        assert picker.find("input")
        assert not picker.select("ul, button, h1, h2, h3, p")


class TestPartsDrawnAlone:
    @pytest.mark.parametrize(
        ("part", "absent"),
        [
            ("search", "ul, button"),
            ("menu", "input, button"),
            ("show-more", "input, ul"),
        ],
    )
    def test_a_part_draws_none_of_the_others_and_no_frame(
        self, cotton_render_string_soup, part, absent
    ):
        soup = cotton_render_string_soup(f"<c-nav-picker.{part} />")

        assert not soup.select(absent)
        assert not soup.select("[x-data]")
