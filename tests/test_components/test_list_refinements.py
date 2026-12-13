"""``<c-mvp.page.list.refinements>``: the applied search and filters as removable chips.

The list page no longer draws it; a project adds it back where it wants it.

Source: mvp/templates/cotton/mvp/page/list/refinements.html
"""

TAG = (
    '<c-mvp.page.list.refinements :refinements="refinements" '
    'clear_refinements_url="/products/" />'
)
SEARCH = {
    "name": "q",
    "label": "Search",
    "value": "lamp",
    "remove_url": "/products/?status=draft",
}
STATUS = {
    "name": "status",
    "label": "Status",
    "value": "Draft",
    "remove_url": "/products/?q=lamp",
}


class TestListRefinements:
    def test_nothing_is_drawn_when_nothing_is_applied(self, cotton_render_string_soup):
        soup = cotton_render_string_soup(TAG, context={"refinements": []})

        assert soup.find(class_="mvp-list-refinements") is None

    def test_each_refinement_links_to_the_list_without_it(
        self, cotton_render_string_soup
    ):
        soup = cotton_render_string_soup(TAG, context={"refinements": [SEARCH, STATUS]})

        hrefs = [
            a["href"] for a in soup.find(class_="mvp-list-refinements").find_all("a")
        ]
        assert hrefs[:2] == ["/products/?status=draft", "/products/?q=lamp"]

    def test_several_refinements_get_one_link_that_clears_them_all(
        self, cotton_render_string_soup
    ):
        soup = cotton_render_string_soup(TAG, context={"refinements": [SEARCH, STATUS]})

        links = soup.find(class_="mvp-list-refinements").find_all(
            "a", href="/products/"
        )
        assert len(links) == 1

    def test_a_single_refinement_gets_no_separate_clear_link(
        self, cotton_render_string_soup
    ):
        soup = cotton_render_string_soup(TAG, context={"refinements": [SEARCH]})

        assert len(soup.find(class_="mvp-list-refinements").find_all("a")) == 1

    def test_a_refinement_value_is_escaped(self, cotton_render_string_soup):
        unsafe = {**SEARCH, "value": "<script>alert(1)</script>"}

        soup = cotton_render_string_soup(TAG, context={"refinements": [unsafe]})

        assert soup.find(class_="mvp-list-refinements").find("script") is None
