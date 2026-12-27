"""Tests for ``mvp.templatetags.mvp_brand``: ``logo_url`` and ``icon_url``."""

import re
from importlib import import_module

import pytest
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.template import Context, Template
from django.urls import path
from django.utils.safestring import SafeData
from django.views.generic import TemplateView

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


_CUSTOM_LOGO = "tests.test_templatetags.test_mvp_brand._custom_logo_resolver"
_CUSTOM_ICON = "tests.test_templatetags.test_mvp_brand._custom_icon_resolver"
_NONE_RESOLVER = "tests.test_templatetags.test_mvp_brand._none_returning_resolver"
_RAISING_RESOLVER = "tests.test_templatetags.test_mvp_brand._raising_resolver"
_BAD_IMPORT_PATH = "tests.test_templatetags.test_mvp_brand.nonexistent_function_xyz_abc"
HERO_PAGE = urlconf_of(
    path("", TemplateView.as_view(template_name="tests/section_hero.html")),
    *import_module(settings.ROOT_URLCONF).urlpatterns,
)


def _patch_logo(mvp_config, resolver):
    """Monkeypatch MVP_CONFIG['brand']['logo_resolver'] to *resolver*."""
    mvp_config("brand", "logo_resolver", resolver)


def _patch_icon(mvp_config, resolver):
    """Monkeypatch MVP_CONFIG['brand']['icon_resolver'] to *resolver*."""
    mvp_config("brand", "icon_resolver", resolver)


def _render(template_str, context_dict=None):
    """Render a template fragment with {% load mvp %} prepended."""
    t = Template(f"{{% load mvp %}}{template_str}")
    return t.render(Context(context_dict or {}))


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
    def test_custom_resolver_is_called_with_correct_args(self, mvp_config, rf):
        _patch_logo(mvp_config, _CUSTOM_LOGO)
        request = rf.get("/")
        result = _render('{% logo_url height=40 theme="dark" %}', {"request": request})
        # _custom_logo_resolver encodes height and theme in the URL
        assert result == "/custom/logo/dark/40.svg"

    def test_resolver_returning_none_renders_empty_string(self, mvp_config):
        _patch_logo(mvp_config, _NONE_RESOLVER)
        result = _render("{% logo_url height=40 %}")
        assert result == ""

    def test_resolver_raising_renders_empty_string_silently(self, mvp_config):
        _patch_logo(mvp_config, _RAISING_RESOLVER)
        result = _render("{% logo_url height=40 %}")
        assert result == ""

    def test_bad_import_path_raises_improperly_configured(self, mvp_config):
        _patch_logo(mvp_config, _BAD_IMPORT_PATH)
        with pytest.raises(ImproperlyConfigured):
            _render("{% logo_url height=40 %}")

    def test_output_is_plain_str_not_safe_data(self, mvp_config):
        _patch_logo(mvp_config, _CUSTOM_LOGO)
        from mvp.templatetags.mvp_brand import logo_url

        result = logo_url(Context({}), height=40, theme="light")
        assert isinstance(result, str)
        assert not isinstance(result, SafeData), "logo_url must not return SafeData"


class TestIconUrlCustomResolver:
    def test_custom_resolver_is_called_with_correct_args(self, mvp_config, rf):
        _patch_icon(mvp_config, _CUSTOM_ICON)
        request = rf.get("/")
        result = _render('{% icon_url height=32 theme="dark" %}', {"request": request})
        assert result == "/custom/icon/dark/32.svg"

    def test_resolver_returning_none_renders_empty_string(self, mvp_config):
        _patch_icon(mvp_config, _NONE_RESOLVER)
        result = _render("{% icon_url height=32 %}")
        assert result == ""

    def test_resolver_raising_renders_empty_string_silently(self, mvp_config):
        _patch_icon(mvp_config, _RAISING_RESOLVER)
        result = _render("{% icon_url height=32 %}")
        assert result == ""

    def test_bad_import_path_raises_improperly_configured(self, mvp_config):
        _patch_icon(mvp_config, _BAD_IMPORT_PATH)
        with pytest.raises(ImproperlyConfigured):
            _render("{% icon_url height=32 %}")

    def test_output_is_plain_str_not_safe_data(self, mvp_config):
        _patch_icon(mvp_config, _CUSTOM_ICON)
        from mvp.templatetags.mvp_brand import icon_url

        result = icon_url(Context({}), height=32, theme="light")
        assert isinstance(result, str)
        assert not isinstance(result, SafeData), "icon_url must not return SafeData"


class TestBrandLogoShellIntegration:
    @pytest.mark.django_db
    @pytest.mark.urls(HERO_PAGE)
    def test_page_renders_brand_logo(self, client):
        html = client.get("/").content.decode()
        srcs = re.findall(r'<img[^>]*\bsrc="([^"]*)"', html)
        logo_srcs = [s for s in srcs if "logo.svg" in s]
        assert logo_srcs, f"No brand logo img rendered on the page; imgs: {srcs}"


class TestBrandResolverFailures:
    def test_resolver_raising_is_logged_with_its_traceback(self, mvp_config, caplog):
        _patch_logo(mvp_config, _RAISING_RESOLVER)

        _render("{% logo_url height=40 %}")

        assert "logo_resolver" in caplog.text
        assert "Traceback" in caplog.text

    def test_resolver_raising_raises_while_debug_is_on(self, mvp_config, settings):
        settings.DEBUG = True
        _patch_logo(mvp_config, _RAISING_RESOLVER)

        with pytest.raises(RuntimeError, match="resolver error"):
            _render("{% logo_url height=40 %}")

    def test_an_avatar_resolver_that_raises_is_handled_like_the_others(
        self, mvp_config
    ):
        mvp_config("brand", "avatar_resolver", _RAISING_RESOLVER)

        assert _render("{% avatar_url user 'md' %}", {"user": None}) == "None"
