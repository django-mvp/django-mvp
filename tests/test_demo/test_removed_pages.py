"""Demo pages that no longer exist."""

import pytest


@pytest.mark.django_db
class TestTheLayoutStorePage:
    def test_the_page_about_the_layout_store_is_gone(self, client):
        assert client.get("/layout/store/").status_code == 404


@pytest.mark.django_db
class TestThePagesLookAndFeelReplaced:
    def test_each_old_page_is_gone(self, client):
        urls = [
            "/layout/sidebar/",
            "/layout/header/",
            "/layout/title/",
            "/layout/side/",
            "/theme/preview/",
        ]

        still_there = [url for url in urls if client.get(url).status_code != 404]

        assert not still_there
