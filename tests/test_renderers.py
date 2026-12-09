"""Tests for the menu renderers.

The markup each renderer draws is asserted on the rendered menu, with no browser.
"""

from bs4 import BeautifulSoup
from django.test import RequestFactory
from flex_menu import Menu, MenuItem

from mvp.menus import MenuCollapse, MenuGroup
from mvp.renderers import LocalNavigationRenderer, SidebarRenderer


class TestSidebarRenderer:
    """Which labels the icon rail hides, and how each keeps its name (FR-012)."""

    @staticmethod
    def render():
        def entry(name, label, **extra):
            return MenuItem(
                name=name, url=f"/{name}/", extra_context={"label": label, **extra}
            )

        menu = Menu(
            "RailTestMenu",
            extra_context={"label": "Rail"},
            children=[
                entry("home", "Home", icon="home", badge="3"),
                MenuGroup(
                    name="section",
                    extra_context={"label": "Section"},
                    children=[entry("inside", "Inside", icon="home", badge="9")],
                ),
                MenuCollapse(
                    name="reports",
                    extra_context={"label": "Reports", "icon": "home"},
                    children=[entry("deep", "Deep", icon="home", badge="7")],
                ),
            ],
        )
        html = SidebarRenderer().render(menu.process(RequestFactory().get("/")))
        return BeautifulSoup(html, "html.parser")

    @staticmethod
    def hidden(element):
        return "mvpl-rail-hide" in (element.get("class") or [])

    def link(self, soup, name):
        return soup.select_one(f'a[href="/{name}/"]')

    def test_a_top_level_label_and_badge_are_hidden_in_the_rail(self):
        link = self.link(self.render(), "home")

        assert self.hidden(link.select_one("span:not(.badge)"))
        assert self.hidden(link.select_one(".badge"))

    def test_a_section_title_is_hidden_in_the_rail(self):
        title = self.render().select_one("li.menu-title")

        assert self.hidden(title) or self.hidden(title.find())

    def test_a_label_inside_a_group_stays_for_the_fly_out(self):
        soup = self.render()
        summary = soup.select_one("details > summary")
        link = self.link(soup, "deep")

        assert not self.hidden(link.select_one("span:not(.badge)"))
        assert not self.hidden(link.select_one(".badge"))
        assert self.hidden(summary.select_one("span"))

    def test_a_top_level_link_is_named_by_an_attribute(self):
        link = self.link(self.render(), "home")

        assert link["aria-label"] == "Home"
        assert link["data-tip"] == "Home"

    def test_a_group_summary_is_named_by_an_attribute(self):
        summary = self.render().select_one("details > summary")

        assert summary["aria-label"] == "Reports"

    def test_no_rail_class_of_the_project_is_used(self):
        html = str(self.render())

        assert "mvp-rail-hide" not in html
        assert "mvp-rail-only" not in html


class TestLocalNavigationRenderer:
    """One row of tabs for a record's own pages, the current page marked."""

    @staticmethod
    def menu():
        return Menu(
            "LocalTestMenu",
            extra_context={"label": "Record"},
            children=[
                MenuItem(name="local-one", url="/one/", extra_context={"label": "One"}),
                MenuItem(
                    name="local-two",
                    url="/two/",
                    extra_context={"label": "Two", "icon": "edit"},
                ),
            ],
        )

    def render(self, path):
        request = RequestFactory().get(path)
        html = LocalNavigationRenderer().render(self.menu().process(request))
        return BeautifulSoup(html, "html.parser")

    def test_the_renderer_is_registered_as_local(self):
        from django.conf import settings

        registered = settings.FLEX_MENUS["renderers"]["local"]

        assert registered == "mvp.renderers.LocalNavigationRenderer"

    def test_the_row_is_a_labelled_nav_of_tabs(self):
        nav = self.render("/one/").select_one("nav.mvp-local-nav")

        assert nav["aria-label"] == "Record"
        assert nav.select_one("div.tabs") is not None

    def test_each_entry_is_one_link_in_the_row(self):
        links = self.render("/one/").select("nav.mvp-local-nav div.tabs > a.tab")

        assert [link.get_text(strip=True) for link in links] == ["One", "Two"]
        assert [link["href"] for link in links] == ["/one/", "/two/"]

    def test_the_current_page_is_marked(self):
        current = self.render("/two/").select("a[aria-current='page']")

        assert [link.get_text(strip=True) for link in current] == ["Two"]
        assert "tab-active" in current[0]["class"]

    def test_the_other_pages_are_not_marked(self):
        other = self.render("/two/").select_one("a[href='/one/']")

        assert not other.has_attr("aria-current")
        assert "tab-active" not in other["class"]
