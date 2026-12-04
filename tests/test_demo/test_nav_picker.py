"""The demo's project search, the address the nav picker page asks.

Source: demo/nav_picker.py, demo/urls.py
"""

import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db


class TestProjectSearch:
    def test_it_answers_a_page_and_the_address_of_the_next_one(self, client):
        address = reverse("nav-picker-search")

        first = client.get(address, {"q": "lab", "page_size": 2}).json()
        following = client.get(first["next"]).json()

        assert len(first["results"]) == 2
        assert first["next"].startswith("http://testserver" + address)
        assert following["results"]
        assert following["results"] != first["results"]


class TestNavPickerPage:
    def test_the_component_page_answers(self, client):
        response = client.get(reverse("component-doc", kwargs={"slug": "nav-picker"}))

        assert response.status_code == 200
