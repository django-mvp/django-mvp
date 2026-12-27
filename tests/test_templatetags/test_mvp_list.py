"""Tests for ``mvp.templatetags.mvp_list``."""

from types import SimpleNamespace

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.template import Context, RequestContext, Template
from django.test import RequestFactory
from django.utils.safestring import mark_safe


def _render(template_str, context_dict=None):
    """Render a template fragment with {% load mvp %} prepended."""
    t = Template(f"{{% load mvp %}}{template_str}")
    return t.render(Context(context_dict or {}))


class TestSingleMainAction:
    def test_markup_with_one_main_action_is_returned_unchanged(self):
        html = mark_safe('<a data-mvp-row-main href="/a/">A</a><a href="/b/">B</a>')

        assert _render("{{ html|single_main_action:'row' }}", {"html": html}) == html

    def test_markup_with_no_main_action_is_returned_unchanged(self):
        html = mark_safe('<a href="/b/">B</a>')

        assert _render("{{ html|single_main_action:'row' }}", {"html": html}) == html

    def test_two_main_actions_raise_naming_the_row(self):
        html = (
            '<a data-mvp-row-main href="/a/">A</a><button data-mvp-row-main>B</button>'
        )

        with pytest.raises(ImproperlyConfigured, match="orders-4"):
            _render("{{ html|single_main_action:'orders-4' }}", {"html": html})

    def test_an_empty_id_raises(self):
        html = mark_safe('<a href="/b/">B</a>')

        with pytest.raises(ImproperlyConfigured, match="id"):
            _render("{{ html|single_main_action:'' }}", {"html": html})


class TestRenderListItem:
    def test_an_item_template_sees_the_request_the_user_and_a_csrf_token(self, user):
        request = RequestFactory().get("/products/")
        request.user = user
        probe = "testapp_mounted/list_item_probe.html"

        html = Template(
            f"{{% load mvp %}}{{% render_list_item item '{probe}' %}}"
        ).render(RequestContext(request, {"item": SimpleNamespace()}))

        assert html.startswith(f"/products/|{user.username}|")
        assert "csrfmiddlewaretoken" in html
