"""Tests for ``<c-title>``: an icon, the title and what follows it.

Source: mvp/templates/cotton/title.html
"""


class TestTitle:
    def test_draws_the_icon_then_the_title_in_a_heading(
        self, cotton_render_string_soup
    ):
        soup = cotton_render_string_soup('<c-title title="Release 2.4" icon="star" />')

        heading = soup.select_one("h2")
        assert heading.get_text(strip=True) == "Release 2.4"
        assert heading.find(attrs={"aria-hidden": "true"}) is not None

    def test_what_follows_the_title_sits_beside_the_heading(
        self, cotton_render_string_soup
    ):
        soup = cotton_render_string_soup(
            '<c-title title="Release 2.4"><b id="badge">Stable</b></c-title>'
        )

        heading = soup.select_one("h2")
        assert heading.find(id="badge") is None
        assert heading.parent.find(id="badge") is not None

    def test_with_nothing_after_the_title_there_is_no_wrapper(
        self, cotton_render_string_soup
    ):
        soup = cotton_render_string_soup('<c-title title="Orders" />')

        assert soup.select_one("div") is None

    def test_level_sets_the_heading_level(self, cotton_render_string_soup):
        soup = cotton_render_string_soup('<c-title title="Orders" level="3" />')

        assert soup.select_one("h3").get_text(strip=True) == "Orders"
        assert soup.select_one("h2") is None

    def test_attributes_go_on_the_heading(self, cotton_render_string_soup):
        soup = cotton_render_string_soup('<c-title title="Orders" id="orders-title" />')

        assert soup.select_one("h2")["id"] == "orders-title"
