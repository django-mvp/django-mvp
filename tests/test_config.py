"""Tests for ``mvp.config`` — the merged ``MVP_CONFIG`` dict.

Mirrors ``mvp/config.py`` (the testing standard). Covers the warnings for
settings that were removed, and that the removed value is dropped from the
merged config.
"""

import copy
import runpy
import warnings
from pathlib import Path

import pytest
from django.test import override_settings
from django.utils.functional import Promise

import mvp.config
from mvp.config import (
    MVP_CONFIG,
    _warn_on_removed_navbar_lists,
    _warn_on_removed_sidebar_footer_setting,
    get_config,
    packaged_defaults,
    reload,
)
from mvp.warnings import MVPDeprecationWarning


class TestReadingTheConfiguration:
    def test_get_config_returns_the_one_dict_other_modules_import(self):
        assert get_config() is MVP_CONFIG

    def test_override_settings_changes_the_values_read_and_restores_them(self):
        before = MVP_CONFIG["site_name"]

        with override_settings(MVP_CONFIG={"site_name": "Overridden"}):
            assert get_config()["site_name"] == "Overridden"
            assert MVP_CONFIG["site_name"] == "Overridden"

        assert MVP_CONFIG["site_name"] == before

    def test_override_settings_merges_into_the_defaults(self):
        with override_settings(MVP_CONFIG={"layout": {"sidebar": {"width": "20rem"}}}):
            sidebar = MVP_CONFIG["layout"]["sidebar"]

            assert sidebar["width"] == "20rem"
            assert (
                sidebar["behavior"]
                == packaged_defaults()["layout"]["sidebar"]["behavior"]
            )

    def test_the_defaults_are_never_changed_by_a_reload(self):
        packaged = copy.deepcopy(packaged_defaults())

        with override_settings(MVP_CONFIG={"layout": {"sidebar": {"width": "20rem"}}}):
            assert packaged_defaults()["layout"]["sidebar"]["width"] == "16.25rem"

        assert packaged == packaged_defaults()

    def test_reload_rebuilds_the_same_dict_object(self, settings):
        settings.MVP_CONFIG = {"site_name": "Reloaded"}
        MVP_CONFIG["site_name"] = "Edited by hand"

        reload()

        assert MVP_CONFIG["site_name"] == "Reloaded"
        assert get_config() is MVP_CONFIG


class TestRemovedSidebarFooterSetting:
    @staticmethod
    def _config_with_footer_override():
        config = copy.deepcopy(MVP_CONFIG)
        config["layout"]["sidebar"]["footer"] = ["mvp.actions.theme-controller"]
        return config

    def test_warns_when_the_setting_is_present(self):
        config = self._config_with_footer_override()
        with pytest.warns(MVPDeprecationWarning, match="layout.*sidebar.*footer"):
            _warn_on_removed_sidebar_footer_setting(config)

    def test_pops_the_setting_so_no_template_can_read_it(self):
        config = self._config_with_footer_override()
        with pytest.warns(MVPDeprecationWarning, match="layout.*sidebar.*footer"):
            _warn_on_removed_sidebar_footer_setting(config)
        assert "footer" not in config["layout"]["sidebar"]

    def test_does_not_warn_when_the_setting_is_absent(self):
        config = copy.deepcopy(MVP_CONFIG)
        with warnings.catch_warnings():
            warnings.simplefilter("error", MVPDeprecationWarning)
            _warn_on_removed_sidebar_footer_setting(config)


class TestRemovedNavbarWidthLists:
    @staticmethod
    def config_with(width):
        config = copy.deepcopy(MVP_CONFIG)
        config["layout"]["navbar"].setdefault(width, {})["end"] = [
            "mvp.actions.theme-controller"
        ]
        return config

    @pytest.mark.parametrize("width", ["desktop", "mobile"])
    def test_warns_when_a_width_list_is_present(self, width):
        config = self.config_with(width)
        with pytest.warns(MVPDeprecationWarning, match=f"navbar.*{width}.*end"):
            _warn_on_removed_navbar_lists(config)

    @pytest.mark.parametrize("width", ["desktop", "mobile"])
    def test_pops_the_list_so_no_template_can_read_it(self, width):
        config = self.config_with(width)
        with pytest.warns(MVPDeprecationWarning):
            _warn_on_removed_navbar_lists(config)
        assert "end" not in config["layout"]["navbar"].get(width, {})

    def test_keeps_the_mobile_sidebar_toggle(self):
        config = self.config_with("mobile")
        config["layout"]["navbar"]["mobile"]["sidebar_toggle"] = True
        with pytest.warns(MVPDeprecationWarning):
            _warn_on_removed_navbar_lists(config)
        assert config["layout"]["navbar"]["mobile"]["sidebar_toggle"] is True

    def test_does_not_warn_when_neither_list_is_set(self):
        config = copy.deepcopy(MVP_CONFIG)
        with warnings.catch_warnings():
            warnings.simplefilter("error", MVPDeprecationWarning)
            _warn_on_removed_navbar_lists(config)


class TestRemovedPageTitleLayoutSetting:
    @staticmethod
    def load(settings, project_config):
        """Load ``mvp.config`` afresh over a project's ``MVP_CONFIG``."""
        settings.MVP_CONFIG = project_config
        return runpy.run_path(str(Path(mvp.config.__file__)))["MVP_CONFIG"]

    @pytest.mark.parametrize("layout", ["centred", {"list": "compact"}])
    def test_warns_naming_the_template_to_override(self, settings, layout):
        with pytest.warns(
            MVPDeprecationWarning,
            match=r"page_title.*cotton/mvp/page/title/index\.html",
        ):
            self.load(settings, {"page_title": {"layout": layout}})

    def test_drops_the_setting_so_no_template_can_read_it(self, settings):
        with pytest.warns(MVPDeprecationWarning):
            config = self.load(settings, {"page_title": {"layout": "centred"}})
        assert "page_title" not in config

    def test_does_not_warn_when_the_setting_is_absent(self, settings):
        with warnings.catch_warnings():
            warnings.simplefilter("error", MVPDeprecationWarning)
            config = self.load(settings, {})
        assert "page_title" not in config


class TestLayoutDefaults:
    def test_the_layout_code_defaults_to_a_fixed_header_and_left_sidebar(self):
        assert MVP_CONFIG["layout"]["view"] == "lHh LpR lff"

    def test_the_left_sidebar_settles_its_own_behavior_and_width(self):
        sidebar = MVP_CONFIG["layout"]["sidebar"]

        assert (sidebar["behavior"], sidebar["width"]) == ("auto", "16.25rem")

    def test_the_secondary_sidebar_has_its_own_options(self):
        assert MVP_CONFIG["layout"]["secondary_sidebar"] == {
            "breakpoint": "xl",
            "behavior": "auto",
            "collapse": "offcanvas",
            "width": "18rem",
            "resizable": False,
            "label": "Page details",
        }

    def test_the_left_sidebar_is_not_resizable_unless_a_project_says_so(self):
        assert MVP_CONFIG["layout"]["sidebar"]["resizable"] is False

    def test_the_secondary_sidebars_label_is_translated(self):
        label = MVP_CONFIG["layout"]["secondary_sidebar"]["label"]

        assert isinstance(label, Promise), (
            "the right sidebar's label is its accessible name, so it must be"
            " translated in the page's language"
        )


class TestNavbarDefaults:
    @staticmethod
    @pytest.fixture
    def packaged(settings):
        settings.MVP_CONFIG = {}
        return runpy.run_path(str(Path(mvp.config.__file__)))["MVP_CONFIG"]["layout"][
            "navbar"
        ]

    def test_the_end_region_is_empty_and_the_actions_are_theme_then_language(
        self, packaged
    ):
        assert packaged["end"] == []
        assert packaged["actions"] == [
            "mvp.actions.theme-cycle",
            "mvp.actions.language-switcher-modal",
        ]

    def test_the_header_no_longer_has_a_sticky_or_site_name_setting(self, packaged):
        assert "sticky" not in packaged
        assert "site_name" not in packaged["mobile"]

    def test_the_mobile_sidebar_toggle_stays(self, packaged):
        assert packaged["mobile"] == {"sidebar_toggle": True}
