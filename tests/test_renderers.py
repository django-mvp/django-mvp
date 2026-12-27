"""Tests for the menu renderers.

The markup each renderer draws is asserted on the rendered menu, with no browser.
"""

import pytest
from bs4 import BeautifulSoup
from django.contrib.auth.models import AnonymousUser, User
from django.test import RequestFactory
from flex_menu import Menu, MenuItem
from flex_menu.renderers import get_renderer

from mvp.menus import MenuCollapse, MenuGroup
from mvp.renderers import LocalNavigationRenderer, SidebarRenderer


def named(soup, selector, label):
    """The first element matching ``selector`` whose own text is ``label``.

    A sidebar link or summary is named by what it contains: the label is drawn
    in it, and the icon rail only hides it from sight.
    """
    return next(
        (el for el in soup.select(selector) if el.get_text(strip=True) == label), None
    )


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

    def test_a_top_level_link_is_named_by_what_it_holds_badge_included(self):
        link = self.link(self.render(), "home")

        assert link.get("aria-label") is None
        assert link["data-tip"] == "Home"
        assert link.get_text(" ", strip=True) == "Home 3"

    def test_a_group_summary_is_named_by_what_it_holds(self):
        summary = self.render().select_one("details > summary")

        assert summary.get("aria-label") is None

    def test_no_rail_class_of_the_project_is_used(self):
        html = str(self.render())

        assert "mvp-rail-hide" not in html
        assert "mvp-rail-only" not in html


class TestTheMenuAsADeveloperDeclaresIt:
    """What a declared menu draws: order, parts of an entry, checks and failures."""

    @staticmethod
    def render(items, path="/", user=None, label="Main navigation"):
        menu = Menu("DeclaredMenu", extra_context={"label": label}, children=items)
        request = RequestFactory().get(path)
        request.user = user or AnonymousUser()
        html = SidebarRenderer().render(menu.process(request))
        return BeautifulSoup(html, "html.parser")

    @staticmethod
    def entry(name, path, **extra):
        return MenuItem(name=name, url=path, extra_context=extra or None)

    def test_entries_are_listed_in_the_order_they_were_added(self):
        soup = self.render(
            [
                self.entry("b", "/b/"),
                self.entry("a", "/a/"),
                self.entry("c", "/c/"),
            ]
        )

        assert [a["href"] for a in soup.select("a")] == ["/b/", "/a/", "/c/"]

    def test_an_entry_shows_its_icon_label_and_badge(self):
        soup = self.render(
            [self.entry("p", "/p/", label="Products", icon="home", badge="3")]
        )

        link = soup.select_one('a[href="/p/"]')

        assert link.select_one("svg, i")
        assert "Products" in link.get_text()
        assert link.select_one(".badge").get_text(strip=True) == "3"

    def test_an_entry_with_no_label_shows_its_name(self):
        soup = self.render([self.entry("product-list", "/p/")])

        assert soup.select_one("a").get_text(strip=True) == "product-list"

    def test_a_group_heading_is_not_a_link(self):
        soup = self.render(
            [
                MenuGroup(
                    name="group",
                    extra_context={"label": "Group"},
                    children=[self.entry("p", "/p/")],
                )
            ]
        )

        assert soup.select_one("li.menu-title").select_one("a") is None
        assert [a["href"] for a in soup.select("a")] == ["/p/"]

    def test_a_failed_check_leaves_out_the_entry_and_everything_under_it(self):
        soup = self.render(
            [
                MenuCollapse(
                    name="hidden",
                    check=lambda request: False,
                    extra_context={"label": "Hidden"},
                    children=[self.entry("inside", "/inside/")],
                ),
                self.entry("shown", "/shown/"),
            ]
        )

        assert [a["href"] for a in soup.select("a")] == ["/shown/"]
        assert soup.select_one("details") is None

    def test_a_check_on_the_user_hides_an_entry_from_an_anonymous_visitor(self):
        def signed_in(request):
            return request.user.is_authenticated

        items = [MenuItem(name="mine", url="/mine/", check=signed_in)]

        assert self.render(items).select_one("a") is None
        assert self.render(items, user=User()).select_one("a")

    def test_an_entry_that_does_not_reverse_is_left_out_and_logged(
        self, caplog, settings
    ):
        settings.FLEX_MENUS = {**settings.FLEX_MENUS, "log_url_failures": True}
        broken = MenuItem(name="broken", view_name="no-such-view")

        with caplog.at_level("WARNING", logger="flex_menu.menu"):
            soup = self.render([broken, self.entry("fine", "/fine/")])

        assert [a["href"] for a in soup.select("a")] == ["/fine/"]
        assert any(r.name == "flex_menu.menu" for r in caplog.records)

    def test_an_entry_that_does_not_reverse_is_left_out_without_logging_when_off(
        self, caplog, settings
    ):
        settings.FLEX_MENUS = {**settings.FLEX_MENUS, "log_url_failures": False}

        with caplog.at_level("WARNING", logger="flex_menu.menu"):
            soup = self.render([MenuItem(name="broken", view_name="no-such-view")])

        assert soup.select_one("a") is None
        assert not caplog.records

    @pytest.mark.parametrize("container", [MenuGroup, MenuCollapse])
    def test_a_container_whose_children_are_all_hidden_is_left_out(self, container):
        hidden = MenuItem(name="inside", url="/inside/", check=lambda request: False)

        soup = self.render(
            [
                container(
                    name="section",
                    extra_context={"label": "Section"},
                    children=[hidden],
                ),
                self.entry("shown", "/shown/"),
            ]
        )

        assert [a["href"] for a in soup.select("a")] == ["/shown/"]
        assert soup.select_one("details, li.menu-title") is None

    def test_a_renderer_missing_from_the_settings_names_the_ones_there_are(
        self, settings
    ):
        settings.FLEX_MENUS = {
            "renderers": {"local": "mvp.renderers.LocalNavigationRenderer"}
        }

        with pytest.raises(ValueError, match="local"):
            get_renderer("sidebar")

    def test_the_page_an_entry_points_at_is_highlighted_and_marked_current(self):
        soup = self.render(
            [self.entry("one", "/one/"), self.entry("two", "/two/")], path="/two/"
        )

        current = soup.select_one('a[href="/two/"]')
        other = soup.select_one('a[href="/one/"]')

        assert current["aria-current"] == "page"
        assert "menu-active" in current["class"]
        assert not other.has_attr("aria-current")
        assert "menu-active" not in other["class"]

    def test_the_menu_is_a_navigation_landmark_named_by_the_menus_label(self):
        soup = self.render([self.entry("one", "/one/")], label="Site pages")

        assert soup.select_one("nav")["aria-label"] == "Site pages"

    def test_every_link_and_section_summary_has_an_accessible_name(self):
        soup = self.render(
            [
                self.entry("one", "/one/", label="One", icon="home"),
                MenuCollapse(
                    name="section",
                    extra_context={"label": "Section", "icon": "home"},
                    children=[self.entry("two", "/two/", label="Two")],
                ),
            ]
        )

        named = soup.select("a, summary")

        assert len(named) == 3
        assert all(element.get_text(strip=True) for element in named)
        assert not any(element.get("aria-label") for element in named)


class TestSidebarRendererLinkedSections:
    """A section that is a page of its own, and sections nested inside sections."""

    @staticmethod
    def entry(name, path, label=None):
        return MenuItem(
            name=name, url=path, extra_context={"label": label or name.title()}
        )

    @classmethod
    def menu(cls):
        """A linked section, a plain one, and a linked chain three levels deep."""
        return [
            MenuCollapse(
                name="reports",
                url="/reports/",
                extra_context={"label": "Reports", "icon": "home"},
                children=[cls.entry("sales", "/reports/sales/")],
            ),
            MenuCollapse(
                name="plain",
                extra_context={"label": "Plain", "icon": "home"},
                children=[cls.entry("plain-child", "/plain/child/")],
            ),
            MenuCollapse(
                name="outer",
                url="/outer/",
                extra_context={"label": "Outer"},
                children=[
                    MenuCollapse(
                        name="middle",
                        url="/outer/middle/",
                        extra_context={"label": "Middle"},
                        children=[
                            MenuGroup(
                                name="inner-group",
                                extra_context={"label": "Inner group"},
                                children=[
                                    MenuCollapse(
                                        name="inner",
                                        extra_context={"label": "Inner"},
                                        children=[
                                            cls.entry("leaf", "/outer/middle/leaf/")
                                        ],
                                    )
                                ],
                            )
                        ],
                    )
                ],
            ),
        ]

    @classmethod
    def render(cls, path="/", items=None):
        menu = Menu("LinkedSectionsMenu", children=items or cls.menu())
        request = RequestFactory().get(path)
        html = SidebarRenderer().render(menu.process(request))
        return BeautifulSoup(html, "html.parser")

    @staticmethod
    def toggle(soup, label):
        """The button that opens the section called ``label``."""
        return named(soup, "a", label).parent.find("button")

    @staticmethod
    def link(soup, label):
        return named(soup, "a", label)

    @staticmethod
    def row(soup, label):
        return TestSidebarRendererLinkedSections.link(soup, label).parent

    def test_the_heading_is_a_link_and_a_toggle_sits_in_the_same_row(self):
        soup = self.render()

        link = self.link(soup, "Reports")
        toggle = self.toggle(soup, "Reports")

        assert link["href"] == "/reports/"
        assert toggle.parent is link.parent

    def test_the_toggle_names_the_list_it_opens_and_is_named_itself(self):
        soup = self.render()

        toggle = self.toggle(soup, "Reports")
        controlled = soup.find(id=toggle["aria-controls"])

        assert toggle["aria-expanded"] == "false"
        assert toggle.get("aria-label")
        assert [a["href"] for a in controlled.select("a")] == ["/reports/sales/"]

    def test_every_toggle_controls_a_list_of_its_own(self):
        soup = self.render()

        controls = [button["aria-controls"] for button in soup.select("button")]

        assert len(controls) == len(set(controls)) == 3

    def test_a_linked_section_with_no_visible_child_is_a_plain_link(self):
        hidden = MenuItem(name="sales", url="/reports/sales/", check=lambda r: False)
        soup = self.render(
            items=[
                MenuCollapse(
                    name="reports",
                    url="/reports/",
                    extra_context={"label": "Reports"},
                    children=[hidden],
                )
            ]
        )

        assert soup.select_one('a[href="/reports/"]')
        assert soup.select_one("button") is None
        assert soup.select_one("ul ul") is None

    def test_a_linked_section_is_closed_away_from_its_pages(self):
        soup = self.render("/elsewhere/")

        assert self.toggle(soup, "Reports")["aria-expanded"] == "false"
        assert self.link(soup, "Reports").get("aria-current") is None

    def test_on_its_own_page_the_section_is_open_and_its_row_highlighted(self):
        soup = self.render("/reports/")

        assert self.toggle(soup, "Reports")["aria-expanded"] == "true"
        assert self.link(soup, "Reports")["aria-current"] == "page"
        assert "menu-active" in self.row(soup, "Reports")["class"]

    def test_on_a_page_under_it_the_section_is_open_and_its_row_is_not_highlighted(
        self,
    ):
        soup = self.render("/reports/sales/")

        assert self.toggle(soup, "Reports")["aria-expanded"] == "true"
        assert self.link(soup, "Reports").get("aria-current") is None
        assert "menu-active" not in self.row(soup, "Reports")["class"]
        assert soup.select_one('a[href="/reports/sales/"]')["aria-current"] == "page"

    def test_every_section_above_the_current_page_is_open(self):
        soup = self.render("/outer/middle/leaf/")

        assert self.toggle(soup, "Outer")["aria-expanded"] == "true"
        assert self.toggle(soup, "Middle")["aria-expanded"] == "true"
        assert named(soup, "details[open] > summary", "Inner")

    def test_each_level_is_drawn_inside_the_list_of_the_one_above(self):
        soup = self.render("/outer/middle/leaf/")

        outer = soup.find(id=self.toggle(soup, "Outer")["aria-controls"])
        middle = soup.find(id=self.toggle(soup, "Middle")["aria-controls"])

        assert outer.select_one("button") is self.toggle(soup, "Middle")
        assert named(middle, "details summary", "Inner")
        assert middle.select_one('a[href="/outer/middle/leaf/"]')

    def test_a_group_inside_a_section_draws_its_heading_under_it(self):
        soup = self.render("/outer/middle/leaf/")

        middle = soup.find(id=self.toggle(soup, "Middle")["aria-controls"])

        assert middle.select_one("li.menu-title")

    def test_a_section_without_a_link_is_still_a_details_element(self):
        soup = self.render("/plain/child/")

        summary = named(soup, "details[open] > summary", "Plain")

        assert summary
        assert summary.select_one("a") is None
        assert summary.parent.select_one("button") is None

    def test_a_section_without_a_link_stays_closed_away_from_its_pages(self):
        soup = self.render("/elsewhere/")

        assert named(soup, "details > summary", "Plain")
        assert soup.select_one("details[open]") is None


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


class TestActiveState:
    """Which item django-flex-menus marks active, as docs/navigation.md describes it."""

    @staticmethod
    def selected(request_path, **items):
        """Return which of the named items are selected for the request at the path."""
        from django.urls import resolve

        request = RequestFactory().get(request_path)
        request.resolver_match = resolve(request.path)
        children = [MenuItem(name=name, **options) for name, options in items.items()]
        menu = Menu("ActiveStateTestMenu", children=children).process(request)
        return {child.name for child in menu.children if child.selected}

    def test_a_view_name_matches_the_resolved_view_whatever_its_arguments(self):
        selected = self.selected(
            "/products/?status=draft",
            first={"view_name": "product-list", "params": {"status": "draft"}},
            second={"view_name": "product-list", "params": {"status": "live"}},
            other={"view_name": "product-create"},
        )

        assert selected == {"first", "second"}

    def test_a_url_matches_its_path_ignoring_query_string_and_trailing_slash(self):
        selected = self.selected(
            "/products/",
            query={"url": "/products/?tab=2"},
            slashless={"url": "/products"},
            elsewhere={"url": "/categories/"},
        )

        assert selected == {"query", "slashless"}

    def test_a_detail_page_does_not_light_the_list_item(self):
        assert (
            self.selected("/products/1/", entry={"view_name": "product-list"}) == set()
        )
