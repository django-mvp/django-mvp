"""Tests for ``mvp.menus`` — the menu classes and shipped menu singletons.

Mirrors ``mvp/menus.py`` (the testing standard). ``MenuCollapse`` is the only class here
with behaviour of its own: it marks itself collapsible in ``extra_context``.
That is a small surface, and all three of the ways it can go wrong are silent
— a dropped label, a caller's dict changed underneath them, a missing flag —
so each gets an assertion.
"""

import pytest
from bs4 import BeautifulSoup
from django.test import RequestFactory, override_settings
from django.urls import include, path, reverse
from flex_menu import Menu, MenuItem

from mvp.menus import AccountCenterMenu, MenuCollapse, MenuGroup
from mvp.renderers import SidebarRenderer


def _urlconf():
    """``mvp.urls`` (so the landing-page entry still resolves) plus the
    fixture app's own URLs, mounted independently of ``demo/urls.py``."""
    patterns = [
        path("", include("mvp.urls")),
        path("testapp-account/", include("tests.testapp_account.urls")),
    ]
    return type("_URLConf", (), {"urlpatterns": patterns})


ACCOUNT_URLCONF = _urlconf()


class TestMenuCollapse:
    def test_marks_itself_collapsible(self):
        item = MenuCollapse(name="reports", extra_context={"label": "Reports"})
        assert item.extra_context["collapsible"] is True

    def test_keeps_context_passed_as_a_keyword(self):
        item = MenuCollapse(
            name="reports", extra_context={"label": "Reports", "icon": "chart"}
        )
        assert item.extra_context["label"] == "Reports"
        assert item.extra_context["icon"] == "chart"

    def test_keeps_context_passed_positionally(self):
        item = MenuCollapse(
            "reports", "", "", None, None, None, True, {"label": "Reports"}
        )
        assert item.extra_context["label"] == "Reports"
        assert item.extra_context["collapsible"] is True

    def test_leaves_the_callers_dict_alone(self):
        context = {"label": "Reports"}
        MenuCollapse(name="reports", extra_context=context)
        assert context == {"label": "Reports"}

    def test_works_without_any_context(self):
        item = MenuCollapse(name="reports")
        assert item.extra_context == {"collapsible": True}


class TestAMenuCollapseThatLinksToAPage:
    """A section may be a page in its own right (FS-006 US-1 scenarios 12 and 13)."""

    @staticmethod
    def section(**kwargs):
        children = kwargs.pop(
            "children", [MenuItem(name="sales", url="/reports/sales/")]
        )
        return MenuCollapse(
            name="reports",
            extra_context={"label": "Reports"},
            children=children,
            **kwargs,
        )

    @staticmethod
    def processed(item, path="/"):
        menu = Menu("LinkedSectionMenu", children=[item])
        return menu.process(RequestFactory().get(path)).children

    def test_a_url_is_kept_beside_the_children(self):
        (item,) = self.processed(self.section(url="/reports/"))

        assert item.url == "/reports/"
        assert [child.name for child in item.visible_children] == ["sales"]

    def test_a_view_name_is_resolved_beside_the_children(self):
        (item,) = self.processed(self.section(view_name="home"))

        assert item.url == reverse("home")
        assert [child.name for child in item.visible_children] == ["sales"]

    def test_it_stays_when_every_child_is_hidden(self):
        hidden = MenuItem(name="sales", url="/reports/sales/", check=lambda r: False)

        (item,) = self.processed(self.section(url="/reports/", children=[hidden]))

        assert item.visible
        assert not item.visible_children

    def test_it_is_left_out_when_its_view_name_does_not_reverse(self):
        assert self.processed(self.section(view_name="no-such-view")) == ()


def _sidebar_html(*items):
    """Process ``items`` in a throwaway menu and draw it through the sidebar
    renderer, the way ``{% render_menu %}`` does for ``AppMenu``."""
    menu = Menu("EmptyContainerMenu", children=list(items))
    request = RequestFactory().get("/")
    return SidebarRenderer().render(menu.process(request))


class TestAContainerWithNoChildrenIsHidden:
    @pytest.mark.parametrize("container", [MenuGroup, MenuCollapse])
    def test_an_empty_container_is_not_drawn(self, container):
        html = _sidebar_html(
            container(name="empty", extra_context={"label": "EmptySection"})
        )

        assert "EmptySection" not in html
        assert 'href="None"' not in html

    def test_an_empty_container_does_not_disturb_its_siblings(self):
        html = _sidebar_html(
            MenuGroup(name="empty", extra_context={"label": "EmptySection"}),
            MenuItem(name="home", url="/", extra_context={"label": "Home"}),
        )

        assert "EmptySection" not in html
        assert "Home" in html


class TestAccountMenuContribution:
    @pytest.fixture(autouse=True)
    def _account_urlconf(self):
        with override_settings(ROOT_URLCONF=ACCOUNT_URLCONF):
            yield

    def _visible_names(self, request):
        processed = AccountCenterMenu.process(request)
        return [child.name for child in processed.visible_children]

    def test_the_entries_appear_alongside_the_landing_page_entry(
        self, testapp_account_entries
    ):
        names = self._visible_names(RequestFactory().get("/"))
        assert names == ["overview", "preferences", "fixture_plain", "fixture_group"]

    def test_a_grouped_entry_renders_under_its_label(self, testapp_account_entries):
        processed = AccountCenterMenu.process(RequestFactory().get("/"))
        group = next(
            child
            for child in processed.visible_children
            if child.name == "fixture_group"
        )
        assert group.extra_context["label"] == "Fixture Group"
        assert [child.name for child in group.visible_children] == [
            "fixture_grouped_item"
        ]


def _divider_before_heading(html, heading):
    """Whether an empty ``<li>``, which DaisyUI draws as a divider, comes
    straight before the group heading reading ``heading``."""
    soup = BeautifulSoup(html, "html.parser")
    title = soup.find("li", class_="menu-title", string=lambda s: s and heading in s)
    before = title.find_previous_sibling("li")
    return before is not None and not before.get_text(strip=True) and not before.find()


class TestAGroupsDividerAboveItsHeading:
    @staticmethod
    def _group(**context):
        return MenuGroup(
            name="admin",
            extra_context={"label": "AdminSection", **context},
            children=[
                MenuItem(name="users", url="/users/", extra_context={"label": "Users"})
            ],
        )

    def test_a_group_draws_a_divider_above_its_heading_by_default(self):
        html = _sidebar_html(self._group())

        assert _divider_before_heading(html, "AdminSection")

    def test_a_group_asking_for_no_divider_draws_its_heading_alone(self):
        html = _sidebar_html(self._group(divider=False))

        assert not _divider_before_heading(html, "AdminSection")
        assert "AdminSection" in html
        assert 'href="/users/"' in html


class TestAccountCenterSections:
    """``AccountCenterMenu`` keeps its top-level entries in its sections' order:
    the landing page, then ``personal``, ``access``, ``integrations`` and
    ``account``, whatever order the entries were added in."""

    @pytest.fixture
    def added(self):
        """Entries a test adds, detached afterwards to leave the menu as shipped."""
        entries = []
        sections, labels = AccountCenterMenu.sections, dict(AccountCenterMenu._labels)
        yield entries
        for entry in entries:
            entry.parent = None
        AccountCenterMenu._sections = list(sections)
        AccountCenterMenu._labels = labels

    @staticmethod
    def _entry(name, added):
        entry = MenuItem(name=name, url=f"/{name}/")
        added.append(entry)
        return entry

    @staticmethod
    def _names():
        return [child.name for child in AccountCenterMenu.children]

    @staticmethod
    def _drawn():
        """The processed menu as drawn: a name per entry, a list per heading."""
        processed = AccountCenterMenu.process(RequestFactory().get("/elsewhere/"))
        return [
            (child.extra_context["label"], [c.name for c in child.visible_children])
            if child.name.startswith("section-")
            else child.name
            for child in processed.visible_children
        ]

    def test_an_entry_is_placed_by_its_section_not_when_it_was_added(self, added):
        AccountCenterMenu.append(self._entry("delete", added), section="account")
        AccountCenterMenu.append(
            self._entry("assistant", added), section="integrations"
        )
        AccountCenterMenu.append(self._entry("password", added), section="access")
        AccountCenterMenu.append(self._entry("profile", added), section="personal")

        assert self._names() == [
            "overview",
            "preferences",
            "profile",
            "password",
            "assistant",
            "delete",
        ]

    def test_a_headed_section_draws_its_entries_under_its_heading(self, added):
        AccountCenterMenu.append(self._entry("email", added), section="access")
        AccountCenterMenu.append(self._entry("notifications", added))
        AccountCenterMenu.append(self._entry("password", added), section="access")
        AccountCenterMenu.append(self._entry("delete", added), section="account")

        assert self._drawn() == [
            "overview",
            "preferences",
            "notifications",
            ("Access", ["email", "password"]),
            ("Account", ["delete"]),
        ]
        # The menu itself stays flat: an entry is still one of its children.
        assert AccountCenterMenu.get("email", maxlevel=1) is not None

    def test_a_section_with_nothing_visible_draws_no_heading(self, added):
        AccountCenterMenu.append(
            MenuItem(name="hidden", url="/hidden/", check=lambda request, **kw: False),
            section="integrations",
        )
        added.append(AccountCenterMenu.get("hidden"))

        assert self._drawn() == ["overview", "preferences"]

    def test_entries_in_one_section_keep_the_order_they_came_in(self, added):
        AccountCenterMenu.extend(
            [self._entry("first", added), self._entry("second", added)],
            section="access",
        )
        AccountCenterMenu.append(self._entry("third", added), section="access")

        assert self._names() == ["overview", "preferences", "first", "second", "third"]

    def test_an_entry_appended_without_a_section_joins_personal(self, added):
        AccountCenterMenu.append(self._entry("password", added), section="access")
        AccountCenterMenu.append(self._entry("unplaced", added))

        assert self._names() == ["overview", "preferences", "unplaced", "password"]

    def test_an_entry_inserted_after_another_joins_its_section(self, added):
        AccountCenterMenu.append(self._entry("email", added), section="access")
        AccountCenterMenu.insert_after(self._entry("password", added), named="email")
        AccountCenterMenu.append(self._entry("profile", added))

        assert self._names() == [
            "overview",
            "preferences",
            "profile",
            "email",
            "password",
        ]

    def test_an_entry_inserted_at_a_position_joins_the_one_before(self, added):
        AccountCenterMenu.append(self._entry("email", added), section="access")
        AccountCenterMenu.insert(self._entry("profile", added), 2)

        assert self._names() == ["overview", "preferences", "profile", "email"]

    def test_the_landing_page_entry_stays_first(self, added):
        AccountCenterMenu.insert(self._entry("early", added), 0)

        assert self._names()[:2] == ["overview", "early"]

    def test_a_new_section_goes_in_front_of_account(self, added):
        AccountCenterMenu.append(self._entry("plan", added), section="subscription")
        AccountCenterMenu.append(self._entry("delete", added), section="account")

        assert AccountCenterMenu.sections == (
            "personal",
            "access",
            "integrations",
            "subscription",
            "account",
        )
        assert self._drawn()[-2:] == [
            ("Subscription", ["plan"]),
            ("Account", ["delete"]),
        ]

    def test_a_project_places_its_own_section_and_heading(self, added):
        AccountCenterMenu.add_section("activity", "Your activity", after="personal")
        AccountCenterMenu.append(self._entry("following", added), section="activity")
        AccountCenterMenu.append(self._entry("email", added), section="access")

        assert AccountCenterMenu.sections[:3] == ("personal", "activity", "access")
        assert self._drawn()[2:] == [
            ("Your activity", ["following"]),
            ("Access", ["email"]),
        ]

    def test_adding_a_section_twice_keeps_its_first_place(self, added):
        AccountCenterMenu.add_section("activity", after="personal")
        AccountCenterMenu.add_section("activity")

        assert AccountCenterMenu.sections == (
            "personal",
            "activity",
            "access",
            "integrations",
            "account",
        )

    def test_a_section_placed_next_to_one_that_does_not_exist_is_refused(self):
        with pytest.raises(ValueError, match="personal, access, integrations, account"):
            AccountCenterMenu.add_section("activity", after="settings")
        assert "activity" not in AccountCenterMenu.sections
