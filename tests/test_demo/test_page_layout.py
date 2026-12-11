"""Tests for the demo's Page layout page, ``/layout/page/``.

The page draws the title in the layout named by ``?set-page_title_layout=``, so
the demo can show each one; the playgrounds read the same query.

Source: demo/views.py, demo/urls.py
"""

import pytest
from bs4 import BeautifulSoup
from django.urls import reverse

from mvp.utils import TITLE_LAYOUTS

URL = "/layout/page/"


def title_markup(client, query=""):
    """The page's response and the markup of the title it drew."""
    response = client.get(f"{URL}{query}")
    soup = BeautifulSoup(response.content, "html.parser")
    return response, str(soup.select_one("main h1").find_parent(class_="page-title"))


@pytest.mark.django_db
class TestPageLayoutDemoPage:
    def test_each_layout_in_the_query_string_draws_the_title_differently(self, client):
        drawn = {}
        for layout in TITLE_LAYOUTS:
            response, drawn[layout] = title_markup(
                client, f"?set-page_title_layout={layout}"
            )
            assert response.context["page"]["title_layout"] == layout

        assert len(set(drawn.values())) == len(TITLE_LAYOUTS)

    def test_an_unknown_layout_is_ignored(self, client):
        response, title = title_markup(client, "?set-page_title_layout=no_such_layout")
        plain_response, plain_title = title_markup(client)

        assert response.status_code == 200
        assert (
            response.context["page"]["title_layout"]
            == (plain_response.context["page"]["title_layout"])
        )
        assert title == plain_title

    def test_each_link_opens_a_playground_at_the_chosen_layout(self, client):
        response = client.get(f"{URL}?set-page_title_layout=centred")

        links = BeautifulSoup(response.content, "html.parser").select(
            'a[href^="/playground/"][href*="?set-page_title_layout"]'
        )
        assert [a["href"] for a in links] == [
            f"{reverse(f'playground-{kind}')}?set-page_title_layout=centred"
            for kind in ("list", "form", "detail", "delete")
        ]

    def test_the_form_lists_every_layout_and_marks_the_current_one(self, client):
        response = client.get(f"{URL}?set-page_title_layout=centred")

        options = BeautifulSoup(response.content, "html.parser").select(
            "select[name=set-page_title_layout] option"
        )
        assert [option["value"] for option in options] == list(TITLE_LAYOUTS)
        assert [o["value"] for o in options if o.has_attr("selected")] == ["centred"]
