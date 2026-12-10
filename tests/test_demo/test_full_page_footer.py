"""An ordinary demo page draws the footer once."""

import pytest

ORDINARY_PAGE = "/theme/"


@pytest.mark.django_db
class TestTheFooter:
    def test_an_ordinary_page_has_one(self, client):
        response = client.get(ORDINARY_PAGE)

        assert response.status_code == 200
        assert response.content.decode().count('<footer class="mvpl-footer ') == 1
