"""Tests for the demo's rows-only page, which shows FS-004 US-2.

It is dispatched through real HTTP requests (the test client against
``demo/urls.py``), not ``as_view()`` directly, since the acceptance is that
the page renders and accepts a submission through the actual routing.

Source: demo/views.py (``ProductOrderLinesRowsOnlyView``)
Spec: specs/004-form-pages/spec.md — US-2
"""

import pytest
from bs4 import BeautifulSoup
from django.urls import reverse

from demo.models import OrderLine
from tests.test_demo.factories import ProductFactory


def _has_field(html, field_name):
    """Whether an input, textarea or select named ``field_name`` is present."""
    soup = BeautifulSoup(html, "html.parser")
    return soup.find(attrs={"name": field_name}) is not None


@pytest.mark.django_db
class TestProductOrderLinesRowsOnlyViewRendersNoParentField:
    def test_renders_200(self, client):
        product = ProductFactory()

        response = client.get(
            reverse("product-order-lines-rows-only", kwargs={"pk": product.pk})
        )

        assert response.status_code == 200

    def test_renders_no_parent_field(self, client):
        product = ProductFactory()

        response = client.get(
            reverse("product-order-lines-rows-only", kwargs={"pk": product.pk})
        )
        html = response.content.decode()

        assert not _has_field(html, "name")
        assert not _has_field(html, "category")

    def test_still_renders_the_order_line_set(self, client):
        product = ProductFactory()

        response = client.get(
            reverse("product-order-lines-rows-only", kwargs={"pk": product.pk})
        )
        html = response.content.decode()

        assert _has_field(html, "order_lines-TOTAL_FORMS")
        assert _has_field(html, "order_lines-0-quantity")


@pytest.mark.django_db
class TestProductOrderLinesRowsOnlyViewSubmission:
    def test_submission_saves_rows_and_leaves_the_products_own_fields_unchanged(
        self, client
    ):
        product = ProductFactory(name="Original name")

        response = client.post(
            reverse("product-order-lines-rows-only", kwargs={"pk": product.pk}),
            data={
                "order_lines-TOTAL_FORMS": "1",
                "order_lines-INITIAL_FORMS": "0",
                "order_lines-MIN_NUM_FORMS": "0",
                "order_lines-MAX_NUM_FORMS": "1000",
                "order_lines-0-quantity": "4",
            },
        )

        assert response.status_code == 302
        product.refresh_from_db()
        assert product.name == "Original name"
        assert OrderLine.objects.filter(product=product, quantity=4).exists()

    def test_submission_touches_the_products_auto_now_field(self, client):
        product = ProductFactory()
        original_updated_at = product.updated_at

        client.post(
            reverse("product-order-lines-rows-only", kwargs={"pk": product.pk}),
            data={
                "order_lines-TOTAL_FORMS": "1",
                "order_lines-INITIAL_FORMS": "0",
                "order_lines-MIN_NUM_FORMS": "0",
                "order_lines-MAX_NUM_FORMS": "1000",
                "order_lines-0-quantity": "2",
            },
        )

        product.refresh_from_db()
        assert product.updated_at > original_updated_at


class TestProductOrderLinesWorkedExample:
    @pytest.mark.django_db
    def test_get_renders_the_parent_form_and_its_existing_rows(self, client):
        from tests.test_demo.factories import OrderLineFactory, ProductFactory

        product = ProductFactory()
        OrderLineFactory(product=product, quantity=3)

        response = client.get(f"/products/{product.pk}/order-lines/")

        assert response.status_code == 200
        content = response.content.decode()
        assert 'value="3"' in content

    @pytest.mark.django_db
    def test_post_saves_the_parent_and_its_rows_in_one_submission(self, client):
        from tests.test_demo.factories import ProductFactory

        product = ProductFactory(name="Original")
        data = {
            "name": "Renamed via the worked example",
            "order_lines-TOTAL_FORMS": "1",
            "order_lines-INITIAL_FORMS": "0",
            "order_lines-MIN_NUM_FORMS": "0",
            "order_lines-MAX_NUM_FORMS": "1000",
            "order_lines-0-quantity": "5",
        }

        response = client.post(f"/products/{product.pk}/order-lines/", data=data)

        assert response.status_code == 302
        product.refresh_from_db()
        assert product.name == "Renamed via the worked example"
        assert list(product.order_lines.values_list("quantity", flat=True)) == [5]
