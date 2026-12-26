"""Tests for ``<c-mvp.addons.share-dropdown>``.

Source: mvp/templates/cotton/mvp/addons/share_dropdown.html
"""

from django.test import RequestFactory

from mvp.config import MVP_CONFIG


class TestShareDropdownMenu:
    def test_the_menu_has_an_accessible_name(self, cotton_render_string_soup):
        soup = cotton_render_string_soup(
            '<c-mvp.addons.share-dropdown url="https://example.com/page/" />',
            context={"mvp_config": MVP_CONFIG},
        )

        assert soup.select_one("ul.menu")["aria-label"].strip()


class TestShareDropdownLinks:
    PAGE = "https://example.com/page/?a=1&b=2"

    def links(self, cotton_render_string_soup):
        soup = cotton_render_string_soup(
            f'<c-mvp.addons.share-dropdown url="{self.PAGE}" title="My page" />',
            context={"mvp_config": MVP_CONFIG},
        )
        return soup.select("ul.menu a[href]")

    def test_every_network_link_carries_the_page_url_with_its_query_encoded(
        self, cotton_render_string_soup
    ):
        links = [
            link
            for link in self.links(cotton_render_string_soup)
            if link["href"].startswith("https://")
        ]

        assert len(links) == 4
        for link in links:
            assert "example.com/page/%3Fa%3D1%26b%3D2" in link["href"]

    def test_links_that_open_another_site_cannot_reach_back_to_this_page(
        self, cotton_render_string_soup
    ):
        links = [
            link
            for link in self.links(cotton_render_string_soup)
            if link.get("target") == "_blank"
        ]

        assert links
        for link in links:
            assert {"noopener", "noreferrer"} <= set(link["rel"])


class TestShareDropdownDefaults:
    """With no url or title given, the page's own are shared, encoded once."""

    def hrefs(self, cotton_render_string_soup):
        request = RequestFactory().get("/things/?a=1&b=2")
        soup = cotton_render_string_soup(
            "<c-mvp.addons.share-dropdown />",
            context={
                "mvp_config": MVP_CONFIG,
                "request": request,
                "page": {"title": "Q&A \"with\" 'quotes'"},
            },
        )
        return [link["href"] for link in soup.select("ul.menu a[href]")]

    def test_the_address_is_encoded_from_the_text_not_from_its_html(
        self, cotton_render_string_soup
    ):
        facebook = self.hrefs(cotton_render_string_soup)[0]

        assert "%3Fa%3D1%26b%3D2" in facebook
        assert "amp" not in facebook

    def test_a_title_with_markup_characters_is_encoded_from_the_text(
        self, cotton_render_string_soup
    ):
        twitter = self.hrefs(cotton_render_string_soup)[1]

        assert "text=Q%26A%20%22with%22%20%27quotes%27" in twitter


class TestShareDropdownCopyLink:
    def copied_text(self, soup):
        """The address the Copy link row hands to the clipboard."""
        return soup.select_one("[data-copy-label]")["data-url"]

    def test_it_copies_the_url_it_was_given(self, cotton_render_string_soup):
        url = "https://example.com/shared/?a=1&b='2'"
        soup = cotton_render_string_soup(
            '<c-mvp.addons.share-dropdown :url="url" />',
            context={"mvp_config": MVP_CONFIG, "url": url},
        )

        assert self.copied_text(soup) == url

    def test_it_copies_the_page_address_when_given_no_url(
        self, cotton_render_string_soup
    ):
        request = RequestFactory().get("/notes/?q=x")
        soup = cotton_render_string_soup(
            "<c-mvp.addons.share-dropdown />",
            context={"mvp_config": MVP_CONFIG, "request": request},
        )

        assert self.copied_text(soup) == request.build_absolute_uri()


class TestShareSheetIds:
    SOURCE = "<c-mvp.addons.share-dropdown {attrs} />"

    def sheets_and_triggers(self, soup):
        return soup.select("dialog[data-mvp-sheet]"), soup.select("[data-for]")

    def test_each_share_sheet_has_an_id_of_its_own(self, cotton_render_string_soup):
        soup = cotton_render_string_soup(
            self.SOURCE.format(attrs="") * 2, context={"mvp_config": MVP_CONFIG}
        )

        sheets, triggers = self.sheets_and_triggers(soup)
        assert len(sheets) == 2
        assert len({sheet["id"] for sheet in sheets}) == 2
        assert {trigger["data-for"] for trigger in triggers} == {
            sheet["id"] for sheet in sheets
        }

    def test_the_id_can_be_set(self, cotton_render_string_soup):
        soup = cotton_render_string_soup(
            self.SOURCE.format(attrs='id="share-here"'),
            context={"mvp_config": MVP_CONFIG},
        )

        sheets, triggers = self.sheets_and_triggers(soup)
        assert [sheet["id"] for sheet in sheets] == ["share-here"]
        assert [trigger["data-for"] for trigger in triggers] == ["share-here"]
