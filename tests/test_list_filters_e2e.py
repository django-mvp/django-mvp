"""A user narrows a list from the toolbar and the filter panel, in a real browser.

FS-005 US-3, FS-003 US-3.

What these tests settle happens only in a browser: a pick or a toggle that
submits the form, the address a GET form builds once list_view.js has
dropped the fields nobody set, the filter panel's fields joining the
toolbar's form from outside it and the panel showing each response's state,
and a toolbar field of several values, or
a developer's own widget, applying once when focus leaves it changed. The
context and markup behind them are tested without a browser in
tests/test_views/test_list.py and tests/test_components/test_list_filter_field.py.
"""

from urllib.parse import parse_qs, urlparse

import django_filters
import pytest
from django import forms
from django.urls import path
from playwright.sync_api import expect

from tests.conftest import (
    frames,
    requires_browser,
    urlconf_of,
    wait_for_alpine,
    wait_until_still,
)
from tests.factories import CategoryFactory, ProductFactory
from tests.testapp_models.filters import ProductFilter
from tests.testapp_models.models import Category, Product
from tests.testapp_models.views import ProductListView
from tests.urls import urlpatterns as site_patterns

pytestmark = [pytest.mark.e2e, requires_browser, pytest.mark.django_db]

DESKTOP = {"width": 1440, "height": 900}
LIST_PAGE = "/products/"
STATUS_LABELS = dict(Product.STATUS_CHOICES)
SORT_LABELS = {
    key: str(label) for key, label, _ in ProductFilter.base_filters["o"].options
}


def _open(page, live_server, path):
    page.set_viewport_size(DESKTOP)
    page.goto(f"{live_server.url}{path}")
    wait_for_alpine(page)


def _query(page):
    return parse_qs(urlparse(page.url).query, keep_blank_values=True)


def _wait_for_query(page, expected):
    page.wait_for_url(
        lambda url: parse_qs(urlparse(url).query, keep_blank_values=True) == expected
    )


def _pick(page, name, text):
    dropdown = page.locator(
        "[data-mvp-dropdown]", has=page.locator(f"input[type=hidden][name={name}]")
    )
    dropdown.locator("[role=button]").first.click()
    dropdown.locator(".dropdown-content").get_by_text(text, exact=True).click()


@pytest.fixture
def products(db):
    return ProductFactory.create_batch(15, status="published", is_featured=False)


class NoLayoutFilter(ProductFilter):
    """The demo's filterset on a plain form, so the form lays nothing out.

    Its "Featured only" is a plain ``BooleanFilter``, which ``toolbar_filters``
    draws as a switch. The demo's own gives it a checkbox widget, which the
    toolbar draws as any widget a developer chose.
    """

    is_featured = django_filters.BooleanFilter(label="Featured only")

    class Meta(ProductFilter.Meta):
        form = forms.Form


class NoLayoutListView(ProductListView):
    """The product list drawn from ``toolbar_filters``, with no layout."""

    filterset_class = NoLayoutFilter
    toolbar_filters = ["q", "status", "category", "is_featured", "o"]


NO_LAYOUT_PAGE = "/no-layout/"
NO_LAYOUT_URLCONF = urlconf_of(
    path(NO_LAYOUT_PAGE.strip("/") + "/", NoLayoutListView.as_view()),
    *site_patterns,
)


@pytest.mark.urls(NO_LAYOUT_URLCONF)
class TestToolbarApplies:
    def test_picking_a_choice_updates_the_address(self, page, live_server, products):
        _open(page, live_server, NO_LAYOUT_PAGE)

        _pick(page, "status", STATUS_LABELS["draft"])

        _wait_for_query(page, {"status": ["draft"]})

    def test_the_toggle_updates_the_address(self, page, live_server, products):
        _open(page, live_server, NO_LAYOUT_PAGE)

        page.locator("input[name=is_featured]").click()

        _wait_for_query(page, {"is_featured": ["true"]})

    def test_choosing_a_sort_updates_the_address(self, page, live_server, products):
        _open(page, live_server, NO_LAYOUT_PAGE)

        _pick(page, "o", SORT_LABELS["-price"])

        _wait_for_query(page, {"o": ["-price"]})

    def test_the_dropdowns_are_upgraded_again_after_a_change(
        self, page, live_server, products
    ):
        _open(page, live_server, NO_LAYOUT_PAGE)
        sort = page.locator(
            "[data-mvp-dropdown]", has=page.locator("input[type=hidden][name=o]")
        )
        expect(sort.locator(".dropdown-content")).to_have_attribute("popover", "auto")

        _pick(page, "o", SORT_LABELS["-price"])
        _wait_for_query(page, {"o": ["-price"]})

        expect(sort.locator(".dropdown-content")).to_have_attribute("popover", "auto")
        expect(sort.locator("[role=button]").first).to_have_attribute(
            "aria-expanded", "false"
        )

    def test_enter_in_the_search_submits_it(self, page, live_server, products):
        _open(page, live_server, NO_LAYOUT_PAGE)

        page.locator("input[name=q]").fill("lamp")
        page.locator("input[name=q]").press("Enter")

        _wait_for_query(page, {"q": ["lamp"]})

    def test_a_typed_search_for_the_word_unknown_reaches_the_address(
        self, page, live_server, products
    ):
        """Only a choice's ``unknown`` is dropped from the address, never typed text."""
        _open(page, live_server, NO_LAYOUT_PAGE)

        page.locator("input[name=q]").fill("unknown")
        page.locator("input[name=q]").press("Enter")

        _wait_for_query(page, {"q": ["unknown"]})

    def test_a_change_on_page_two_lands_on_page_one(self, page, live_server, products):
        _open(page, live_server, f"{NO_LAYOUT_PAGE}?page=2")

        page.locator("input[name=is_featured]").click()

        _wait_for_query(page, {"is_featured": ["true"]})


NARROW = {"width": 390, "height": 844}


def _panel(page):
    return page.locator("#filters")


def _apply(page):
    _panel(page).locator("button[type=submit]").click()


def _clear(page):
    return _panel(page).locator(".mvp-filter-panel-foot a")


class PanelBehindTheButtonListView(ProductListView):
    """The product list with the filter panel a drawer at every width."""

    filter_panel_attrs = {"position": "start", "align": "content", "breakpoint": False}


BEHIND_THE_BUTTON_PAGE = "/behind-the-button/"
BEHIND_THE_BUTTON_URLCONF = urlconf_of(
    path(
        BEHIND_THE_BUTTON_PAGE.strip("/") + "/", PanelBehindTheButtonListView.as_view()
    ),
    *site_patterns,
)


class DevelopersInput(forms.TextInput):
    """A widget a developer chose for a text filter, in place of its default."""


class DevelopersWidgetFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(
        lookup_expr="icontains", label="Name", widget=DevelopersInput
    )

    class Meta:
        model = Product
        fields: list[str] = []


class DevelopersWidgetPanelListView(ProductListView):
    """A filter with the developer's own widget, in the panel."""

    filterset_class = DevelopersWidgetFilter
    toolbar_filters: list[str] = []


DEVELOPERS_WIDGET_PAGE = "/developers-widget/"
DEVELOPERS_WIDGET_URLCONF = urlconf_of(
    path(
        DEVELOPERS_WIDGET_PAGE.strip("/") + "/", DevelopersWidgetPanelListView.as_view()
    ),
    *site_patterns,
)


@pytest.fixture
def lamps(db):
    ProductFactory(name="Lamp cheap", price="3.00", status="published")
    return ProductFactory.create_batch(
        11, name="Lamp dear", price="20.00", status="published"
    )


class TestFilterPanel:
    def test_applying_narrows_the_list_and_keeps_the_search_and_the_sort(
        self, page, live_server, lamps
    ):
        _open(page, live_server, f"{LIST_PAGE}?q=lamp&o=price")
        expect(
            page.locator("#mvp-list").get_by_role("heading", name="Lamp cheap")
        ).to_have_count(1)

        page.locator("#filters input[name=price_min]").fill("10")
        _apply(page)

        _wait_for_query(page, {"q": ["lamp"], "o": ["price"], "price_min": ["10"]})
        expect(
            page.locator("#mvp-list").get_by_role("heading", name="Lamp cheap")
        ).to_have_count(0)

    def test_applying_on_page_two_lands_on_page_one(self, page, live_server, lamps):
        _open(page, live_server, f"{LIST_PAGE}?q=lamp&o=price&page=2")

        page.locator("#filters input[name=price_min]").fill("10")
        _apply(page)

        _wait_for_query(page, {"q": ["lamp"], "o": ["price"], "price_min": ["10"]})

    @pytest.mark.urls(NO_LAYOUT_URLCONF)
    def test_a_toolbar_change_keeps_the_panels_values(
        self, page, live_server, products
    ):
        _open(page, live_server, NO_LAYOUT_PAGE)
        page.locator("#filters input[name=price_min]").fill("10")

        page.locator("#filterForm input[name=is_featured]").click()

        _wait_for_query(page, {"price_min": ["10"], "is_featured": ["true"]})

    def test_the_panels_clear_removes_its_filters_and_keeps_the_toolbar_and_the_sort(
        self, page, live_server, lamps
    ):
        _open(page, live_server, f"{LIST_PAGE}?q=lamp&o=-price&price_min=5")

        _clear(page).click()

        _wait_for_query(page, {"q": ["lamp"], "o": ["-price"]})

    def test_the_panel_shows_the_state_of_each_response(
        self, page, live_server, products
    ):
        _open(page, live_server, LIST_PAGE)
        expect(_clear(page)).to_have_count(0)

        page.locator("#filters input[name=price_min]").fill("5")
        _apply(page)

        _wait_for_query(page, {"price_min": ["5"]})
        expect(_clear(page)).to_have_count(1)

        _clear(page).click()

        _wait_for_query(page, {})
        expect(_clear(page)).to_have_count(0)
        expect(page.locator("#filters input[name=price_min]")).to_have_value("")

    @pytest.mark.urls(BEHIND_THE_BUTTON_URLCONF)
    def test_a_breakpoint_of_false_puts_the_filters_behind_the_button_at_a_wide_width(
        self, page, live_server, products
    ):
        _open(page, live_server, BEHIND_THE_BUTTON_PAGE)
        button = page.locator("button[aria-controls=filters]")
        expect(page.locator("#filters-panel")).to_be_hidden()

        button.click()

        expect(page.locator("#filters-panel")).to_be_visible()
        expect(button).to_have_attribute("aria-expanded", "true")

    def test_scrolling_the_page_keeps_apply_and_clear_in_view(
        self, page, live_server, products
    ):
        page.set_viewport_size({"width": 1440, "height": 500})
        page.goto(f"{live_server.url}{LIST_PAGE}?price_min=1")
        wait_for_alpine(page)

        for position in (0, 200, 400):
            page.evaluate(f"window.scrollTo(0, {position})")

            expect(_panel(page).locator("button[type=submit]")).to_be_in_viewport()
            expect(_clear(page)).to_be_in_viewport()

    def test_after_applying_a_filter_the_new_panel_holds_its_foot_in_view(
        self, page, live_server
    ):
        # The results must be taller than the panel, or the panel ends with them.
        ProductFactory.create_batch(40, status="published", is_featured=False)
        page.set_viewport_size({"width": 1440, "height": 500})
        page.goto(f"{live_server.url}{LIST_PAGE}")
        wait_for_alpine(page)
        _panel(page).locator("input[name=price_min]").fill("1")
        _apply(page)
        _wait_for_query(page, {"price_min": ["1"]})
        wait_until_still(page)
        page.wait_for_function(
            "() => document.getElementById('filters').style.getPropertyValue('--mvp-page-side-top') !== ''"
        )

        page.evaluate("window.scrollTo(0, 1000)")
        page.wait_for_function("() => window.scrollY >= 1000")
        frames(page, 2)

        bottom = page.locator("#filters-panel").evaluate(
            "el => el.getBoundingClientRect().bottom"
        )
        assert bottom == pytest.approx(500 - 16, abs=2)

    @pytest.mark.urls(DEVELOPERS_WIDGET_URLCONF)
    def test_a_developers_own_widget_in_the_panel_is_submitted(
        self, page, live_server, products
    ):
        _open(page, live_server, DEVELOPERS_WIDGET_PAGE)

        page.locator("#filters input[name=name]").fill("lamp")
        _apply(page)

        _wait_for_query(page, {"name": ["lamp"]})

    def test_a_tom_select_control_in_the_panel_is_submitted(
        self, page, live_server, products
    ):
        _open(page, live_server, LIST_PAGE)

        _panel(page).locator("select[name=priority] + .ts-wrapper .ts-control").click()
        page.locator(".ts-dropdown .option", has_text="High").click()
        _apply(page)

        _wait_for_query(page, {"priority": ["high"]})

    def test_the_tom_select_on_the_page_is_the_copy_the_form_pack_ships(
        self, page, live_server, products
    ):
        _open(page, live_server, LIST_PAGE)

        loaded = page.evaluate(
            """() => performance.getEntriesByType('resource')
                .map((entry) => new URL(entry.name).pathname)
                .filter((path) => /tom-?select/i.test(path))
                .filter((path) => !path.includes('/mvp_forms/tomselect.'))"""
        )
        assert sorted(loaded) == [
            "/static/mvp_forms/vendor/tom-select/tom-select.complete.min.js",
            "/static/mvp_forms/vendor/tom-select/tom-select.min.css",
        ]
        assert page.evaluate("typeof window.TomSelect") == "function"

    def test_applying_from_an_open_drawer_leaves_it_closed_and_nothing_inert(
        self, page, live_server, products
    ):
        page.set_viewport_size(NARROW)
        page.goto(f"{live_server.url}{LIST_PAGE}")
        wait_for_alpine(page)
        page.locator("[data-mvp-filter-row-toggle]").click()
        page.locator("#mvp-list-filter-row button[aria-controls=filters]").click()
        expect(page.locator("#filters-panel")).to_be_visible()
        page.locator("#filters input[name=price_min]").fill("5")

        _apply(page)

        _wait_for_query(page, {"price_min": ["5"]})
        expect(
            page.locator("#mvp-list-filter-row button[aria-controls=filters]")
        ).to_have_attribute("aria-expanded", "false")
        expect(page.locator("#filters-panel")).to_be_hidden()
        expect(page.locator("[inert]")).to_have_count(0)


class SeveralValuesFilter(NoLayoutFilter):
    """The demo's filterset with its category on the default multi-select widget."""

    class Meta(NoLayoutFilter.Meta):
        form = forms.Form

    category = django_filters.ModelMultipleChoiceFilter(
        queryset=Category.objects.order_by("name"), label="Category"
    )


class SeveralValuesListView(ProductListView):
    """The product list with a default multi-select in the toolbar."""

    filterset_class = SeveralValuesFilter
    toolbar_filters = ["q", "status", "category", "is_featured", "o"]


SEVERAL_VALUES_PAGE = "/several-values/"
SEVERAL_VALUES_URLCONF = urlconf_of(
    path(SEVERAL_VALUES_PAGE.strip("/") + "/", SeveralValuesListView.as_view()),
    *site_patterns,
)


@pytest.fixture
def categories(db):
    found = CategoryFactory.create_batch(3)
    for category in found:
        ProductFactory.create_batch(2, category=category, status="published")
    return found


def _count_page_loads(page):
    """Return a list that gains an entry for every time the list is fetched from now on.

    A filter swaps the list in place with htmx, so a fetch counts as well as a
    page load.
    """
    loads = []
    page.on(
        "request",
        lambda request: (
            loads.append(request.url)
            if request.resource_type in ("document", "xhr", "fetch")
            else None
        ),
    )
    return loads


def _settle(page):
    wait_until_still(page)
    # A submit is queued a task after focus leaves; two frames let it fire.
    frames(page, 2)
    page.wait_for_load_state("load")
    wait_until_still(page)


def _move_focus_away(page):
    page.locator("h1").first.click()


@pytest.mark.urls(SEVERAL_VALUES_URLCONF)
class TestSeveralValuesApplyOnClose:
    def _dropdown(self, page):
        return page.locator('[data-mvp-toolbar-field="category"]')

    def test_ticking_two_values_and_leaving_updates_the_address_once(
        self, page, live_server, categories
    ):
        _open(page, live_server, SEVERAL_VALUES_PAGE)
        loads = _count_page_loads(page)
        dropdown = self._dropdown(page)
        dropdown.locator("[role=button]").click()
        first, second = categories[0], categories[2]

        dropdown.locator(f"input[name=category][value='{first.pk}']").check()
        dropdown.locator(f"input[name=category][value='{second.pk}']").check()
        _move_focus_away(page)

        page.wait_for_url(
            lambda url: (
                sorted(parse_qs(urlparse(url).query).get("category", []))
                == sorted([str(first.pk), str(second.pk)])
            )
        )
        assert set(_query(page)) == {"category"}
        _settle(page)
        assert len(loads) == 1
        ticked = self._dropdown(page).locator("input[name=category]:checked")
        expect(ticked).to_have_count(2)

    def test_opening_and_leaving_without_a_change_does_not_update(
        self, page, live_server, categories
    ):
        _open(page, live_server, f"{SEVERAL_VALUES_PAGE}?category={categories[1].pk}")
        address = page.url
        loads = _count_page_loads(page)
        dropdown = self._dropdown(page)
        dropdown.locator("[role=button]").click()
        expect(dropdown.locator("input[name=category]").first).to_be_visible()

        _move_focus_away(page)

        _settle(page)
        assert loads == []
        assert page.url == address

    def test_ticking_and_unticking_the_same_value_does_not_update(
        self, page, live_server, categories
    ):
        _open(page, live_server, SEVERAL_VALUES_PAGE)
        loads = _count_page_loads(page)
        dropdown = self._dropdown(page)
        dropdown.locator("[role=button]").click()
        box = dropdown.locator(f"input[name=category][value='{categories[0].pk}']")

        box.check()
        box.uncheck()
        _move_focus_away(page)

        _settle(page)
        assert loads == []


@pytest.mark.urls(NO_LAYOUT_URLCONF)
class TestDevelopersWidgetInADropdown:
    def button(self, page):
        return page.locator("button[popovertarget]", has_text="Category")

    def panel(self, page):
        return page.locator(".mvp-toolbar-dropdown-panel")

    def choose(self, page, name):
        self.button(page).click()
        self.panel(page).locator(".ts-control").click()
        page.locator(".ts-dropdown .option", has_text=name).first.click()
        self.panel(page).locator(".mvp-toolbar-dropdown-body").click(
            position={"x": 2, "y": 2}
        )

    def test_a_chosen_value_updates_the_address_once_on_apply(
        self, page, live_server, categories
    ):
        _open(page, live_server, NO_LAYOUT_PAGE)
        loads = _count_page_loads(page)
        chosen = categories[1]

        self.choose(page, chosen.name)
        self.panel(page).get_by_role("button", name="Apply").click()

        _wait_for_query(page, {"category": [str(chosen.pk)]})
        _settle(page)
        assert len(loads) == 1

    def test_closing_the_panel_with_a_changed_value_updates_the_address_once(
        self, page, live_server, categories
    ):
        _open(page, live_server, NO_LAYOUT_PAGE)
        loads = _count_page_loads(page)
        chosen = categories[1]

        self.choose(page, chosen.name)
        page.keyboard.press("Escape")

        _wait_for_query(page, {"category": [str(chosen.pk)]})
        _settle(page)
        assert len(loads) == 1

    def test_closing_the_panel_unchanged_does_not_update(
        self, page, live_server, categories
    ):
        _open(page, live_server, NO_LAYOUT_PAGE)
        address = page.url
        loads = _count_page_loads(page)
        self.button(page).click()
        expect(self.panel(page)).to_be_visible()

        page.keyboard.press("Escape")

        _settle(page)
        assert loads == []
        assert page.url == address


class TwoTextFilters(django_filters.FilterSet):
    name = django_filters.CharFilter(lookup_expr="icontains", label="Name")
    description = django_filters.CharFilter(
        lookup_expr="icontains", label="Description"
    )

    class Meta:
        model = Product
        fields: list[str] = []


class TwoTextFiltersListView(ProductListView):
    """Two text filters in the toolbar and nothing else: no search, no modal."""

    filterset_class = TwoTextFilters
    toolbar_filters = ["name", "description"]


TWO_TEXT_FILTERS_PAGE = "/two-text-filters/"
TWO_TEXT_FILTERS_URLCONF = urlconf_of(
    path(TWO_TEXT_FILTERS_PAGE.strip("/") + "/", TwoTextFiltersListView.as_view()),
    *site_patterns,
)


@pytest.mark.urls(TWO_TEXT_FILTERS_URLCONF)
class TestEnterInAToolbarTextField:
    def test_enter_updates_the_address_when_nothing_else_submits_the_form(
        self, page, live_server, products
    ):
        _open(page, live_server, TWO_TEXT_FILTERS_PAGE)

        field = page.locator("#filterForm input[name=name]")
        field.fill("lamp")
        field.press("Enter")

        _wait_for_query(page, {"name": ["lamp"]})


def _mark_the_document(page):
    page.evaluate("window.mvpProbe = true")


def _same_document(page):
    return page.evaluate("window.mvpProbe === true")


class TestTheListUpdatesInPlace:
    """A filter, the pager or a column heading swaps the list region, never the page (#557)."""

    def test_a_search_updates_the_list_without_loading_the_page(
        self, page, live_server, products
    ):
        ProductFactory(name="Lamp", status="published")
        _open(page, live_server, LIST_PAGE)
        _mark_the_document(page)

        field = page.locator("#filterForm input[name=q]")
        field.fill("lamp")
        field.press("Enter")

        _wait_for_query(page, {"q": ["lamp"]})
        expect(page.locator(".mvp-list-status a")).to_have_count(1)
        assert _same_document(page)

    @pytest.mark.urls(NO_LAYOUT_URLCONF)
    def test_the_back_button_returns_to_the_list_before_the_filter(
        self, page, live_server, products
    ):
        _open(page, live_server, NO_LAYOUT_PAGE)
        _pick(page, "status", STATUS_LABELS["draft"])
        _wait_for_query(page, {"status": ["draft"]})

        page.go_back()

        _wait_for_query(page, {})
        expect(page.locator(".mvp-list-status a")).to_have_count(0)


def boosted_visit(page, href):
    """Follow a boosted link to ``href`` as the sidebar's links do, with no load."""
    page.evaluate(
        """(href) => {
            const box = document.createElement('div');
            box.setAttribute('hx-boost', 'true');
            box.innerHTML = `<a id="boosted-go" href="${href}">go</a>`;
            document.body.append(box);
            htmx.process(box);
        }""",
        href,
    )
    page.locator("#boosted-go").click()
    page.wait_for_url(f"**{href}")
    wait_until_still(page)


class TestTheFilterRowToggleAfterABoostedRoundTrip:
    def test_it_still_opens_the_row_after_going_away_and_back(
        self, page, live_server, products
    ):
        page.set_viewport_size({"width": 375, "height": 800})
        page.goto(f"{live_server.url}{LIST_PAGE}")
        wait_for_alpine(page)
        page.evaluate("() => { window.neverReloaded = true; }")

        boosted_visit(page, "/theme/")
        boosted_visit(page, LIST_PAGE)

        assert page.evaluate("() => window.neverReloaded")
        toggle = page.locator("[data-mvp-filter-row-toggle]")
        expect(toggle).to_have_attribute("aria-expanded", "false")
        toggle.click()
        expect(toggle).to_have_attribute("aria-expanded", "true")


class PhoneToolbarFilter(django_filters.FilterSet):
    """Two choice filters and a sort, every one of them in the toolbar (#560)."""

    q = ProductFilter.base_filters["q"]
    category = django_filters.ModelChoiceFilter(
        queryset=Category.objects.order_by("name"), label="Category"
    )
    status = django_filters.ChoiceFilter(choices=Product.STATUS_CHOICES, label="Status")
    o = ProductFilter.base_filters["o"]

    class Meta:
        model = Product
        fields: list[str] = []


class PhoneToolbarPanelListView(ProductListView):
    """One choice filter and the sort in the toolbar, the category in the panel."""

    filterset_class = PhoneToolbarFilter
    toolbar_filters = ["q", "status", "o"]


PHONE_TOOLBAR_PANEL_PAGE = "/phone-toolbar-panel/"
PHONE_TOOLBAR_PANEL_URLCONF = urlconf_of(
    path(
        PHONE_TOOLBAR_PANEL_PAGE.strip("/") + "/", PhoneToolbarPanelListView.as_view()
    ),
    *site_patterns,
)


@pytest.mark.urls(PHONE_TOOLBAR_PANEL_URLCONF)
class TestTheFiltersButtonOnAPhone:
    def filters_button(self, page, live_server, query=""):
        page.set_viewport_size({"width": 375, "height": 800})
        page.goto(f"{live_server.url}{PHONE_TOOLBAR_PANEL_PAGE}{query}")
        wait_for_alpine(page)
        return page.locator(".mvp-list-toolbar [data-mvp-filter-row-toggle]")

    def test_it_is_drawn_as_its_icon_alone(self, page, live_server, products):
        button = self.filters_button(page, live_server)

        box = button.bounding_box()
        assert box["width"] == pytest.approx(box["height"], abs=1)
        expect(button).to_have_accessible_name("Filters")

    def test_it_shows_a_dot_and_no_count_while_a_filter_in_the_row_is_set(
        self, page, live_server, products
    ):
        button = self.filters_button(page, live_server, "?status=draft")

        dot = page.locator(".mvp-list-toolbar [data-mvp-filter-row-toggle] ~ .status")
        expect(dot).to_be_visible()
        expect(button.locator(".badge")).to_have_count(0)
        expect(button).not_to_have_accessible_name("Filters")


PHONE = {"width": 390, "height": 844}


@pytest.fixture
def many_products(db):
    # Enough results that the page is several screens tall at either width.
    return ProductFactory.create_batch(
        40, status="published", is_featured=False, price="5.00"
    )


def in_view(page, selector):
    """Whether the element's box sits below the shell's header and above the fold."""
    return page.evaluate(
        """(selector) => {
            const el = document.querySelector(selector);
            const header = document.querySelector('.mvp-header');
            const top = header ? Math.max(0, header.getBoundingClientRect().bottom) : 0;
            const box = el.getBoundingClientRect();
            return box.top >= top - 1 && box.bottom <= window.innerHeight + 1;
        }""",
        selector,
    )


def open_the_filter_row(page):
    """Open the toolbar's filter row where a phone keeps it closed; whether it was."""
    toggle = page.locator("[data-mvp-filter-row-toggle]")
    if not toggle.is_visible():
        return False
    toggle.click()
    return True


def settle_on(page, expected):
    _wait_for_query(page, expected)
    wait_until_still(page)
    frames(page, 2)


class TestTheListStaysInViewAfterAChange:
    """After a filter changes, the toolbar and the count are in view."""

    @pytest.mark.parametrize("size", [PHONE, DESKTOP], ids=["phone", "desktop"])
    def test_a_toolbar_pick_from_the_top(self, page, live_server, many_products, size):
        page.set_viewport_size(size)
        page.goto(f"{live_server.url}{LIST_PAGE}")
        wait_for_alpine(page)

        open_the_filter_row(page)
        page.locator("#filterForm input[name=is_featured]").click()
        settle_on(page, {"is_featured": ["on"]})

        assert page.evaluate("window.scrollY") == 0
        assert in_view(page, ".mvp-list-toolbar")

    @pytest.mark.parametrize("size", [PHONE, DESKTOP], ids=["phone", "desktop"])
    def test_clear_all_from_the_top(self, page, live_server, many_products, size):
        page.set_viewport_size(size)
        page.goto(f"{live_server.url}{LIST_PAGE}?price_min=1&is_featured=false")
        wait_for_alpine(page)

        clear_all = page.locator(".mvp-list-status a", has_text="Clear all")
        cleared = parse_qs(urlparse(clear_all.get_attribute("href")).query)
        clear_all.click()
        settle_on(page, cleared)

        assert page.evaluate("window.scrollY") == 0
        assert in_view(page, ".mvp-list-toolbar")
        assert in_view(page, ".mvp-list-status")

    @pytest.mark.parametrize("size", [PHONE, DESKTOP], ids=["phone", "desktop"])
    def test_applying_the_panel_from_far_down_the_list(
        self, page, live_server, many_products, size
    ):
        page.set_viewport_size(size)
        page.goto(f"{live_server.url}{LIST_PAGE}")
        wait_for_alpine(page)
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        frames(page, 2)
        if open_the_filter_row(page):
            page.locator("#mvp-list-filter-row button[aria-controls=filters]").click()
            expect(page.locator("#filters-panel")).to_be_visible()

        page.locator("#filters input[name=price_min]").fill("1")
        _apply(page)
        settle_on(page, {"price_min": ["1"]})

        assert in_view(page, ".mvp-list-toolbar")
        assert in_view(page, ".mvp-list-status")

    @pytest.mark.parametrize("size", [PHONE, DESKTOP], ids=["phone", "desktop"])
    def test_the_next_page_from_the_foot_of_the_list(
        self, page, live_server, many_products, size
    ):
        page.set_viewport_size(size)
        page.goto(f"{live_server.url}{LIST_PAGE}")
        wait_for_alpine(page)
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        frames(page, 2)

        page.locator(".mvp-list-footer a[href*='page=2']:visible").first.click()
        settle_on(page, {"page": ["2"]})

        assert in_view(page, ".mvp-list-toolbar")
