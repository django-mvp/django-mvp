"""``<c-toolbar>``: a row with a group at the start and a group at the end."""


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
