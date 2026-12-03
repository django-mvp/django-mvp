"""A dialog an action draws is drawn once per page, at the end of the body.

The shell draws the navbar's actions twice, in the header and under the
sidebar's brand. A dialog with a fixed id, drawn by each copy, would put two
elements on the page with the same id, so both copies send theirs to the
body portal and the page holds one.
"""

import pytest
from bs4 import BeautifulSoup

from mvp.config import MVP_CONFIG

ACTIONS = [
    "mvp.actions.theme-cycle",
    "mvp.actions.language-switcher-modal",
    "mvp.actions.search",
]


@pytest.fixture
def shell(client, monkeypatch):
    monkeypatch.setitem(MVP_CONFIG["layout"]["navbar"], "actions", ACTIONS)
    return BeautifulSoup(client.get("/theme/").content.decode(), "html.parser")


@pytest.mark.django_db
class TestActionDialogsInTheShell:
    def test_both_copies_draw_a_button(self, shell):
        assert len(shell.select("button[aria-label='Select a language']")) == 2

    @pytest.mark.parametrize("dialog_id", ["languageModal", "mvp-search"])
    def test_one_dialog_per_id(self, shell, dialog_id):
        assert len(shell.select(f"dialog#{dialog_id}")) == 1

    @pytest.mark.parametrize("dialog_id", ["languageModal", "mvp-search"])
    def test_the_dialog_is_a_direct_child_of_the_body(self, shell, dialog_id):
        assert shell.select_one(f"body > dialog#{dialog_id}") is not None

    def test_the_page_carries_no_duplicate_ids(self, shell):
        ids = [tag["id"] for tag in shell.select("[id]")]

        assert sorted({i for i in ids if ids.count(i) > 1}) == []
