"""
Tests for mvp templatetags: logo_url and icon_url.

Covers:
  T003 — logo_url default resolver (US1)
  T005 — icon_url default resolver (US2)
  T007 — custom resolver paths (US3)
  T008 — height argument forwarding (US4)
"""

import re
from importlib import import_module
from types import SimpleNamespace

import pytest
from crispy_forms.layout import Fieldset, Layout
from django import forms
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.template import Context, RequestContext, Template
from django.test import RequestFactory
from django.urls import path
from django.utils.safestring import SafeData, mark_safe
from django.utils.translation import gettext_lazy
from django.views.generic import TemplateView
from django_cotton.templatetags import Attrs
from mvp_forms.layout import ToolbarDropdown

from mvp.templatetags.mvp import (
    BREAKPOINT_WIDTHS,
    breakpoint_px,
    slot_has_focusable,
    without_attrs,
)
from tests.conftest import urlconf_of


def _custom_logo_resolver(request, height, theme):
    """Deterministic URL — encodes height and theme so tests can assert both."""
    return f"/custom/logo/{theme}/{height}.svg"


def _custom_icon_resolver(request, height, theme):
    """Deterministic URL — encodes height and theme so tests can assert both."""
    return f"/custom/icon/{theme}/{height}.svg"


def _none_returning_resolver(request, height, theme):
    """Returns None — tag must output empty string."""
    return None


def _raising_resolver(request, height, theme):
    """Always raises — tag must output empty string silently."""
    raise RuntimeError("resolver error")


_CUSTOM_LOGO = "tests.test_templatetags._custom_logo_resolver"
_CUSTOM_ICON = "tests.test_templatetags._custom_icon_resolver"
_NONE_RESOLVER = "tests.test_templatetags._none_returning_resolver"
_RAISING_RESOLVER = "tests.test_templatetags._raising_resolver"
_BAD_IMPORT_PATH = "tests.test_templatetags.nonexistent_function_xyz_abc"


def _render(template_str, context_dict=None):
    """Render a template fragment with {% load mvp %} prepended."""
    t = Template(f"{{% load mvp %}}{template_str}")
    return t.render(Context(context_dict or {}))


def _patch_logo(monkeypatch, resolver):
    """Monkeypatch MVP_CONFIG['brand']['logo_resolver'] to *resolver*."""
    from mvp.config import MVP_CONFIG

    monkeypatch.setitem(MVP_CONFIG["brand"], "logo_resolver", resolver)


def _patch_icon(monkeypatch, resolver):
    """Monkeypatch MVP_CONFIG['brand']['icon_resolver'] to *resolver*."""
    from mvp.config import MVP_CONFIG

    monkeypatch.setitem(MVP_CONFIG["brand"], "icon_resolver", resolver)


class TestBreakpointPx:
    """``breakpoint_px`` turns a sidebar breakpoint name into its Tailwind width."""

    @pytest.mark.parametrize(("name", "px"), [("sm", 640), ("2xl", 1536)])
    def test_a_breakpoint_resolves_its_own_width(self, name, px):
        assert BREAKPOINT_WIDTHS[name] == px
        assert breakpoint_px(name) == px

    @pytest.mark.parametrize("name", ["bogus", None, "never"])
    def test_anything_else_takes_the_lg_width(self, name):
        assert breakpoint_px(name) == BREAKPOINT_WIDTHS["lg"] == 1024


class TestLogoUrlDefaultResolver:
    def test_dark_theme_returns_logo_dark_svg(self):
        result = _render('{% logo_url height=40 theme="dark" %}')
        assert result.endswith("logo_dark.svg")

    def test_dark_theme_falls_back_to_logo_svg_when_no_dark_asset(self, monkeypatch):
        monkeypatch.setattr("mvp.utils.finders.find", lambda path: None)

        result = _render('{% logo_url height=40 theme="dark" %}')

        assert result.endswith("logo.svg")

    def test_no_theme_arg_returns_logo_svg(self):
        result = _render("{% logo_url height=40 %}")
        assert result.endswith("logo.svg")


class TestIconUrlDefaultResolver:
    def test_dark_theme_returns_icon_dark_svg(self):
        result = _render('{% icon_url height=32 theme="dark" %}')
        assert result.endswith("icon_dark.svg")

    def test_no_theme_arg_returns_icon_svg(self):
        result = _render("{% icon_url height=32 %}")
        assert result.endswith("icon.svg")


class TestLogoUrlCustomResolver:
    def test_custom_resolver_is_called_with_correct_args(self, monkeypatch, rf):
        _patch_logo(monkeypatch, _CUSTOM_LOGO)
        request = rf.get("/")
        result = _render('{% logo_url height=40 theme="dark" %}', {"request": request})
        # _custom_logo_resolver encodes height and theme in the URL
        assert result == "/custom/logo/dark/40.svg"

    def test_resolver_returning_none_renders_empty_string(self, monkeypatch):
        _patch_logo(monkeypatch, _NONE_RESOLVER)
        result = _render("{% logo_url height=40 %}")
        assert result == ""

    def test_resolver_raising_renders_empty_string_silently(self, monkeypatch):
        _patch_logo(monkeypatch, _RAISING_RESOLVER)
        result = _render("{% logo_url height=40 %}")
        assert result == ""

    def test_resolver_raising_is_logged_with_its_traceback(self, monkeypatch, caplog):
        _patch_logo(monkeypatch, _RAISING_RESOLVER)

        _render("{% logo_url height=40 %}")

        assert "logo_resolver" in caplog.text
        assert "Traceback" in caplog.text

    def test_resolver_raising_raises_while_debug_is_on(self, monkeypatch, settings):
        settings.DEBUG = True
        _patch_logo(monkeypatch, _RAISING_RESOLVER)

        with pytest.raises(Exception, match="boom|raise|resolver"):
            _render("{% logo_url height=40 %}")

    def test_an_avatar_resolver_that_raises_is_handled_like_the_others(
        self, monkeypatch
    ):
        from mvp.config import MVP_CONFIG

        monkeypatch.setitem(MVP_CONFIG["brand"], "avatar_resolver", _RAISING_RESOLVER)

        assert _render("{% avatar_url user 'md' %}", {"user": None}) == "None"

    def test_bad_import_path_raises_improperly_configured(self, monkeypatch):
        _patch_logo(monkeypatch, _BAD_IMPORT_PATH)
        with pytest.raises(ImproperlyConfigured):
            _render("{% logo_url height=40 %}")

    def test_output_is_plain_str_not_safe_data(self, monkeypatch):
        _patch_logo(monkeypatch, _CUSTOM_LOGO)
        from mvp.templatetags.mvp import logo_url

        result = logo_url(Context({}), height=40, theme="light")
        assert isinstance(result, str)
        assert not isinstance(result, SafeData), "logo_url must not return SafeData"


class TestIconUrlCustomResolver:
    def test_custom_resolver_is_called_with_correct_args(self, monkeypatch, rf):
        _patch_icon(monkeypatch, _CUSTOM_ICON)
        request = rf.get("/")
        result = _render('{% icon_url height=32 theme="dark" %}', {"request": request})
        assert result == "/custom/icon/dark/32.svg"

    def test_resolver_returning_none_renders_empty_string(self, monkeypatch):
        _patch_icon(monkeypatch, _NONE_RESOLVER)
        result = _render("{% icon_url height=32 %}")
        assert result == ""

    def test_resolver_raising_renders_empty_string_silently(self, monkeypatch):
        _patch_icon(monkeypatch, _RAISING_RESOLVER)
        result = _render("{% icon_url height=32 %}")
        assert result == ""

    def test_bad_import_path_raises_improperly_configured(self, monkeypatch):
        _patch_icon(monkeypatch, _BAD_IMPORT_PATH)
        with pytest.raises(ImproperlyConfigured):
            _render("{% icon_url height=32 %}")

    def test_output_is_plain_str_not_safe_data(self, monkeypatch):
        _patch_icon(monkeypatch, _CUSTOM_ICON)
        from mvp.templatetags.mvp import icon_url

        result = icon_url(Context({}), height=32, theme="light")
        assert isinstance(result, str)
        assert not isinstance(result, SafeData), "icon_url must not return SafeData"


HERO_PAGE = urlconf_of(
    path("", TemplateView.as_view(template_name="tests/section_hero.html")),
    *import_module(settings.ROOT_URLCONF).urlpatterns,
)


class TestBrandLogoShellIntegration:
    @pytest.mark.django_db
    @pytest.mark.urls(HERO_PAGE)
    def test_page_renders_brand_logo(self, client):
        html = client.get("/").content.decode()
        srcs = re.findall(r'<img[^>]*\bsrc="([^"]*)"', html)
        logo_srcs = [s for s in srcs if "logo.svg" in s]
        assert logo_srcs, f"No brand logo img rendered on the page; imgs: {srcs}"


class TestAppIsInstalledFilter:
    def test_installed_app_is_true_inside_an_if(self):
        result = _render('{% if "mvp"|app_is_installed %}yes{% else %}no{% endif %}')
        assert result == "yes"

    def test_absent_app_is_false_inside_an_if(self):
        result = _render(
            '{% if "not_a_real_app_anyone_installed"|app_is_installed %}'
            "yes{% else %}no{% endif %}"
        )
        assert result == "no"


class TestRootAttr:
    def _attr(self, html, name="data-x"):
        return _render("{{ html|root_attr:name }}", {"html": html, "name": name})

    def test_returns_the_attribute_of_the_first_element(self):
        assert self._attr('<div data-x="start" id="a">text</div>') == "start"

    def test_ignores_the_attribute_on_a_later_element(self):
        assert self._attr('<div id="a"></div><div data-x="end"></div>') == ""

    def test_ignores_the_attribute_on_a_nested_element(self):
        assert self._attr('<div id="a"><p data-x="end"></p></div>') == ""

    def test_ignores_the_attribute_text_inside_content(self):
        assert self._attr('<div id="a">data-x="end"</div>') == ""

    def test_ignores_leading_text_and_comments_before_the_first_element(self):
        html = '  <!-- note -->  text <div data-x="start"></div>'
        assert self._attr(html) == "start"

    def test_a_missing_attribute_is_empty(self):
        assert self._attr('<div id="a"></div>') == ""

    @pytest.mark.parametrize("html", ["", "just text"])
    def test_input_with_no_element_is_empty(self, html):
        assert self._attr(html) == ""

    def test_a_non_string_is_empty(self):
        assert self._attr(None) == ""

    def test_the_attribute_is_read_from_markup_marked_safe(self):
        from django.utils.safestring import mark_safe

        assert self._attr(mark_safe('<aside data-x="start"></aside>')) == "start"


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


class TestThemeChoicesFilter:
    @staticmethod
    def render(choices):
        return Template("{% load mvp %}{{ choices|theme_choices }}").render(
            Context({"choices": choices})
        )

    def test_a_plain_name_is_its_own_label(self):
        assert self.render(["forest"]) == "[(&#x27;forest&#x27;, &#x27;forest&#x27;)]"

    def test_a_pair_keeps_its_name_and_label(self):
        from mvp.templatetags.mvp import theme_choices

        assert theme_choices([("dracula", "Night")]) == [("dracula", "Night")]

    def test_a_list_pair_reads_like_a_tuple_pair(self):
        from mvp.templatetags.mvp import theme_choices

        assert theme_choices([["dracula", "Night"]]) == [("dracula", "Night")]

    def test_a_mixed_list_keeps_its_order(self):
        from mvp.templatetags.mvp import theme_choices

        assert theme_choices(["forest", ("dracula", "Night")]) == [
            ("forest", "forest"),
            ("dracula", "Night"),
        ]

    def test_a_lazy_label_is_kept_lazy(self):
        from mvp.templatetags.mvp import theme_choices

        label = gettext_lazy("Night")

        assert theme_choices([("dracula", label)])[0][1] is label

    def test_no_choices_is_an_empty_list(self):
        from mvp.templatetags.mvp import theme_choices

        assert theme_choices([]) == []


class TestMvpFilterLayout:
    class SampleForm(forms.Form):
        status = forms.ChoiceField(choices=[("a", "Active"), ("b", "Blocked")])
        price = forms.CharField()

    def draw(self, layout):
        form = self.SampleForm()
        template = Template("{% load mvp %}{% mvp_filter_layout layout form %}")
        return template.render(Context({"layout": layout, "form": form}))

    def test_a_layout_is_drawn_without_a_form_tag(self):
        html = self.draw(Layout("price"))

        assert 'name="price"' in html
        assert "<form" not in html

    def test_a_fieldset_keeps_its_legend(self):
        html = self.draw(Layout(Fieldset("Cost", "price")))

        assert "<legend" in html
        assert "Cost" in html

    def test_one_layout_object_is_drawn_as_it_is(self):
        html = self.draw(ToolbarDropdown("status", label="Pick"))

        assert "Pick" in html
        assert 'name="status"' in html
        assert "<form" not in html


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


class TestSlotHasFocusable:
    def test_only_what_the_keyboard_reaches_counts(self):
        reached = [
            '<a href="/x">X</a>',
            "<button>X</button>",
            '<input type="search">',
            "<select></select>",
            '<span tabindex="0">X</span>',
        ]
        not_reached = [
            "<span>X</span>",
            "<a>X</a>",
            "<button disabled>X</button>",
            '<input type="hidden">',
            '<span tabindex="-1">X</span>',
            '<a href="/x" tabindex="-1">X</a>',
            "",
        ]

        wrong = [m for m in reached if not slot_has_focusable(m)]
        wrong += [m for m in not_reached if slot_has_focusable(m)]

        assert wrong == []


class TestWithoutAttrs:
    def test_it_drops_the_named_attributes_and_keeps_the_rest(self):
        attrs = Attrs({"data-a": True, "x-data": "mine", "x-ref": "r"})

        assert without_attrs(attrs, "x-data, data-b") == {"data-a": True, "x-ref": "r"}

    def test_no_attributes_give_an_empty_dict(self):
        assert without_attrs(None, "x-data") == {}
