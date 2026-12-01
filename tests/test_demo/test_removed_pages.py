"""Demo pages that no longer exist."""

import pytest


@pytest.mark.django_db
class TestTheLayoutStorePage:
    def test_the_page_about_the_layout_store_is_gone(self, client):
        assert client.get("/layout/store/").status_code == 404
