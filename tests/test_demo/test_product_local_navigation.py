"""A product's own pages share one row of local navigation under the header."""

import pytest
from bs4 import BeautifulSoup
from django.urls import reverse

from tests.test_demo.factories import ProductFactory

PAGES = {
    "product-detail": "Overview",
    "product-order-lines": "Order lines",
    "product-update": "Edit",
}


@pytest.fixture
def product(db):
    return ProductFactory()


def tray(client, name, product):
    response = client.get(reverse(name, kwargs={"pk": product.pk}))
    assert response.status_code == 200
    soup = BeautifulSoup(response.content.decode(), "html.parser")
    return soup.select_one(".mvp-header .mvp-header-tray nav.mvp-local-nav")


@pytest.fixture
def staff(client, admin_user):
    client.force_login(admin_user)
    return client


class TestTheProductPages:
    @pytest.mark.parametrize("name", PAGES)
    def test_each_page_draws_the_row_in_the_headers_tray(self, staff, product, name):
        assert tray(staff, name, product) is not None

    @pytest.mark.parametrize("name", PAGES)
    def test_the_row_lists_overview_order_lines_and_edit(self, staff, product, name):
        links = tray(staff, name, product).select("div.tabs > a.tab")

        assert [link.get_text(strip=True) for link in links] == list(PAGES.values())

    @pytest.mark.parametrize("name", PAGES)
    def test_the_links_lead_to_this_product(self, staff, product, name):
        links = tray(staff, name, product).select("a.tab")

        assert all(f"/{product.pk}/" in link["href"] for link in links)

    @pytest.mark.parametrize("name", PAGES)
    def test_only_the_current_page_is_marked(self, staff, product, name):
        row = tray(staff, name, product)

        marked = row.select("a[aria-current='page']")

        assert [link.get_text(strip=True) for link in marked] == [PAGES[name]]
        assert "tab-active" in marked[0]["class"]
        assert len(row.select("a.tab-active")) == 1


@pytest.mark.django_db
class TestOtherPages:
    def test_a_page_without_a_local_menu_draws_no_tray(self, client):
        soup = BeautifulSoup(client.get("/theme/").content.decode(), "html.parser")

        assert soup.select_one(".mvp-header-tray") is None
        assert soup.select_one("nav.mvp-local-nav") is None


@pytest.mark.django_db
class TestTheEditTab:
    def test_a_visitor_who_cannot_edit_is_not_offered_it(self, client, product):
        row = tray(client, "product-detail", product)

        labels = [link.get_text(strip=True) for link in row.select("a.tab")]

        assert labels == ["Overview", "Order lines"]

    def test_staff_are_offered_it(self, client, product, admin_user):
        client.force_login(admin_user)

        row = tray(client, "product-detail", product)

        assert "Edit" in [link.get_text(strip=True) for link in row.select("a.tab")]
