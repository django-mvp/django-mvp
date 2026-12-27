"""Tests for ``mvp.checks`` — the start-up check on the ``daisy_cotton`` app line.

Source: mvp/checks.py
"""

import copy
from io import StringIO

import pytest
from django.core import checks
from django.core.management import call_command
from django.core.management.base import SystemCheckError

from mvp.checks import (
    CONFIG_SHAPE,
    FORM_APPS,
    REMOVED_KEYS,
    REQUIRED_APPS,
    check_brand_resolvers,
    check_config_shape,
    check_context_processors,
    check_daisy_cotton_app,
    check_email_brand,
    check_icons_menus_form,
    check_layout,
    check_navbar_widgets,
    check_pwa,
    check_required_apps,
    check_theme_choices,
    check_unguarded_views,
    config_shape_messages,
    context_processor_messages,
    daisy_cotton_app_messages,
    icons_menus_form_messages,
    layout_messages,
    navbar_widget_messages,
    pwa_messages,
    required_apps_messages,
    resolver_messages,
    theme_choices_messages,
)


class TestDaisyCottonAppMessages:
    def test_a_missing_daisy_cotton_is_an_error(self):
        messages = daisy_cotton_app_messages(["mvp"])

        assert [message.id for message in messages] == ["mvp.E002"]
        assert isinstance(messages[0], checks.Error)

    def test_daisy_cotton_above_mvp_is_a_warning(self):
        messages = daisy_cotton_app_messages(["daisy_cotton", "mvp"])

        assert [message.id for message in messages] == ["mvp.W001"]
        assert isinstance(messages[0], checks.Warning)

    def test_daisy_cotton_directly_below_mvp_passes(self):
        assert daisy_cotton_app_messages(["mvp", "daisy_cotton"]) == []

    def test_daisy_cotton_anywhere_after_mvp_passes(self):
        assert daisy_cotton_app_messages(["mvp", "x", "daisy_cotton"]) == []


class TestDaisyCottonAppCheck:
    def test_the_repositorys_own_settings_report_nothing(self):
        assert check_daisy_cotton_app(None) == []

    def test_a_missing_daisy_cotton_stops_the_check_command(self, settings):
        settings.INSTALLED_APPS = [
            app for app in settings.INSTALLED_APPS if app != "daisy_cotton"
        ]

        with pytest.raises(SystemCheckError, match=r"mvp\.E002"):
            call_command("check", "mvp", stderr=StringIO())

    def test_a_misplaced_daisy_cotton_is_reported_on_stderr(self, settings):
        apps = [app for app in settings.INSTALLED_APPS if app != "daisy_cotton"]
        settings.INSTALLED_APPS = ["daisy_cotton", *apps]
        stderr = StringIO()

        call_command("check", "mvp", stderr=stderr)

        assert "mvp.W001" in stderr.getvalue()


class TestLayoutMessages:
    @staticmethod
    def config(**changes):
        from mvp.config import MVP_CONFIG

        config = copy.deepcopy(MVP_CONFIG["layout"])
        for path, value in changes.items():
            *parents, key = path.split("__")
            target = config
            for parent in parents:
                target = target[parent]
            target[key] = value
        return config

    def test_the_defaults_pass(self):
        assert layout_messages(self.config()) == []

    @pytest.mark.parametrize("code", ["hHh lpr fFf", "lHh LpR lff"])
    def test_a_code_the_package_accepts_passes(self, code):
        assert layout_messages(self.config(view=code)) == []

    def test_a_refused_code_is_an_error_naming_the_setting_and_the_reason(self):
        messages = layout_messages(self.config(view="nonsense"))

        assert [message.id for message in messages] == ["mvp.E010"]
        assert isinstance(messages[0], checks.Error)
        assert 'MVP_CONFIG["layout"]["view"]' in messages[0].msg
        assert "'nonsense' is not a layout code" in messages[0].msg

    @pytest.mark.parametrize(
        ("path", "value"),
        [
            ("sidebar__behavior", "sideways"),
            ("sidebar__breakpoint", "never"),
            ("sidebar__collapse", "shrink"),
            ("secondary_sidebar__behavior", "sideways"),
            ("secondary_sidebar__breakpoint", "never"),
            ("secondary_sidebar__collapse", "shrink"),
        ],
    )
    def test_a_refused_sidebar_option_is_an_error_naming_the_setting_and_the_choices(
        self, path, value
    ):
        section, option = path.split("__")

        messages = layout_messages(self.config(**{path: value}))

        assert [message.id for message in messages] == ["mvp.E011"]
        assert isinstance(messages[0], checks.Error)
        assert f'MVP_CONFIG["layout"]["{section}"]["{option}"]' in messages[0].msg
        assert repr(value) in messages[0].msg
        assert "Choose one of:" in messages[0].msg

    def test_each_refused_value_is_reported(self):
        config = self.config(view="nonsense", sidebar__collapse="shrink")

        assert [message.id for message in layout_messages(config)] == [
            "mvp.E010",
            "mvp.E011",
        ]


class TestLayoutCheck:
    def test_the_repositorys_own_settings_report_nothing(self):
        assert check_layout(None) == []

    def test_a_refused_code_stops_the_check_command(self, monkeypatch):
        from mvp.config import MVP_CONFIG

        monkeypatch.setitem(MVP_CONFIG["layout"], "view", "nonsense")

        with pytest.raises(SystemCheckError, match=r"mvp\.E010"):
            call_command("check", "mvp", stderr=StringIO())


class TestEmailBrandCheck:
    @pytest.fixture(autouse=True)
    def fresh_brand(self):
        from mvp.email.brand import EmailBrand

        EmailBrand.current.cache_clear()
        yield
        EmailBrand.current.cache_clear()

    @pytest.fixture
    def project_css(self, tmp_path, settings):
        settings.STATICFILES_DIRS = [tmp_path]

        def write(text):
            (tmp_path / "css").mkdir(exist_ok=True)
            (tmp_path / "css" / "project.css").write_text(text)

        return write

    def test_the_repositorys_own_settings_report_nothing(self):
        assert check_email_brand(None) == []

    def test_an_undefined_theme_is_a_warning_naming_it(self, monkeypatch):
        from mvp.config import MVP_CONFIG

        monkeypatch.setitem(MVP_CONFIG["theme"], "default", "nosuchtheme")

        messages = check_email_brand(None)

        assert [(message.level, message.id) for message in messages] == [
            (checks.WARNING, "mvp.W002")
        ]
        assert "nosuchtheme" in messages[0].msg

    def test_an_unreadable_colour_is_a_warning_naming_the_theme_and_property(
        self, project_css, monkeypatch
    ):
        from mvp.config import MVP_CONFIG

        monkeypatch.setitem(MVP_CONFIG["theme"], "default", "brandx")
        project_css("[data-theme=brandx]{--color-primary:not-a-colour}")

        messages = check_email_brand(None)

        assert [(message.level, message.id) for message in messages] == [
            (checks.WARNING, "mvp.W003")
        ]
        assert "brandx" in messages[0].msg
        assert "primary" in messages[0].msg

    def test_a_problem_does_not_stop_the_check_command(self, monkeypatch):
        from mvp.config import MVP_CONFIG

        monkeypatch.setitem(MVP_CONFIG["theme"], "default", "nosuchtheme")
        stderr = StringIO()

        call_command("check", "mvp", stderr=stderr)

        assert "mvp.W002" in stderr.getvalue()

    def test_a_brand_that_cannot_be_read_is_a_warning_not_a_crash(self, monkeypatch):
        class UnreadableBrand:
            @staticmethod
            def problems():
                raise ValueError(
                    "Missing staticfiles manifest entry for 'brand/email/logo.png'"
                )

        monkeypatch.setattr("mvp.checks.EmailBrand", UnreadableBrand)

        messages = check_email_brand(None)

        assert [message.level for message in messages] == [checks.WARNING]
        assert "manifest" in messages[0].msg


class TestEmailLogoCheck:
    LOGO_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"/>'

    @pytest.fixture(autouse=True)
    def fresh_brand(self):
        from mvp.email.brand import EmailBrand

        EmailBrand.current.cache_clear()
        yield
        EmailBrand.current.cache_clear()

    @pytest.fixture
    def project_static(self, tmp_path, settings):
        settings.STATICFILES_DIRS = [tmp_path]
        (tmp_path / "brand").mkdir()
        return tmp_path / "brand"

    def test_a_project_logo_with_the_packages_png_is_a_warning_naming_the_command(
        self, project_static
    ):
        (project_static / "logo.svg").write_text(self.LOGO_SVG)

        messages = check_email_brand(None)

        assert [(message.level, message.id) for message in messages] == [
            (checks.WARNING, "mvp.W004")
        ]
        assert "mvp_email_logos" in messages[0].hint

    def test_a_project_png_means_no_warning(self, project_static):
        (project_static / "logo.svg").write_text(self.LOGO_SVG)
        (project_static / "email").mkdir()
        (project_static / "email" / "logo.png").write_bytes(b"")

        assert check_email_brand(None) == []

    def test_a_project_dark_logo_with_the_packages_png_is_a_warning(
        self, project_static
    ):
        (project_static / "logo.svg").write_text(self.LOGO_SVG)
        (project_static / "logo_dark.svg").write_text(self.LOGO_SVG)
        (project_static / "email").mkdir()
        (project_static / "email" / "logo.png").write_bytes(b"")

        messages = check_email_brand(None)

        assert [message.id for message in messages] == ["mvp.W004"]
        assert "logo_dark" in messages[0].msg

    def test_a_project_dark_logo_with_its_own_png_means_no_warning(
        self, project_static
    ):
        (project_static / "logo.svg").write_text(self.LOGO_SVG)
        (project_static / "logo_dark.svg").write_text(self.LOGO_SVG)
        (project_static / "email").mkdir()
        (project_static / "email" / "logo.png").write_bytes(b"")
        (project_static / "email" / "logo_dark.png").write_bytes(b"")

        assert check_email_brand(None) == []

    def test_a_project_without_a_dark_logo_means_no_dark_warning(self, project_static):
        (project_static / "logo.svg").write_text(self.LOGO_SVG)
        (project_static / "email").mkdir()
        (project_static / "email" / "logo.png").write_bytes(b"")

        assert check_email_brand(None) == []

    def test_no_project_logo_means_no_warning(self, project_static):
        assert check_email_brand(None) == []


class TestThemeChoicesMessages:
    def test_names_and_pairs_pass(self):
        assert theme_choices_messages(["forest", ("dracula", "Night")]) == []

    def test_no_choices_pass(self):
        assert theme_choices_messages([]) == []

    def test_a_lazy_label_passes(self):
        from django.utils.translation import gettext_lazy

        assert theme_choices_messages([("dracula", gettext_lazy("Night"))]) == []

    @pytest.mark.parametrize(
        "entry", [("dracula",), ("dracula", "Night", "extra"), (), 7]
    )
    def test_an_entry_that_is_not_a_name_or_a_pair_is_an_error_naming_it(self, entry):
        (message,) = theme_choices_messages(["forest", entry])

        assert message.id == "mvp.E012"
        assert repr(entry) in message.msg

    def test_each_bad_entry_is_reported(self):
        assert len(theme_choices_messages([("a",), "b", ("c", "d", "e")])) == 2


class TestThemeChoicesCheck:
    def test_the_repositorys_own_settings_report_nothing(self):
        assert check_theme_choices(None) == []

    def test_a_bad_entry_stops_the_check_command(self, monkeypatch):
        from mvp.config import MVP_CONFIG

        monkeypatch.setitem(MVP_CONFIG["theme"], "choices", [("dracula",)])

        with pytest.raises(SystemCheckError, match=r"mvp\.E012"):
            call_command("check", "mvp", stderr=StringIO())


def ids(messages):
    return [message.id for message in messages]


class TestRequiredApps:
    def test_the_repositorys_own_settings_report_nothing(self):
        assert check_required_apps(None) == []

    def test_each_missing_app_is_an_error_naming_it_and_the_line_to_add(self):
        every = list(REQUIRED_APPS)
        found = {}
        for app in every:
            messages = required_apps_messages(
                [*FORM_APPS, *(name for name in every if name != app)]
            )
            found[app] = (ids(messages), f'"{app}"' in messages[0].hint)

        assert found == {app: (["mvp.E014"], True) for app in every}

    def test_a_missing_form_app_is_a_warning_naming_the_pages_that_need_it(self):
        everything = [*REQUIRED_APPS, *FORM_APPS]

        found = {
            app: required_apps_messages([name for name in everything if name != app])
            for app in FORM_APPS
        }

        assert {app: ids(found[app]) for app in found} == {
            app: ["mvp.W011"] for app in FORM_APPS
        }
        assert all(isinstance(m[0], checks.Warning) for m in found.values())
        assert all("form" in m[0].msg for m in found.values())

    def test_a_project_without_the_form_apps_still_passes_the_check_command(
        self, settings
    ):
        settings.INSTALLED_APPS = [
            app for app in settings.INSTALLED_APPS if app not in FORM_APPS
        ]

        call_command("check", "mvp", stderr=StringIO())

    def test_a_missing_app_stops_the_check_command(self, settings):
        settings.INSTALLED_APPS = [
            app for app in settings.INSTALLED_APPS if app != "mvp_layout"
        ]

        with pytest.raises(SystemCheckError, match=r"mvp\.E014"):
            call_command("check", "mvp", stderr=StringIO())


class TestContextProcessors:
    ENGINE = "django.template.backends.django.DjangoTemplates"

    def test_the_repositorys_own_settings_report_nothing(self):
        assert check_context_processors(None) == []

    def test_each_missing_processor_is_an_error_naming_it(self):
        engines = [{"BACKEND": self.ENGINE, "OPTIONS": {"context_processors": []}}]

        messages = context_processor_messages(engines)

        assert ids(messages) == ["mvp.E015", "mvp.E015"]
        assert "mvp.context_processors.mvp_config" in messages[0].msg
        assert "django.template.context_processors.request" in messages[1].msg

    def test_an_engine_with_no_options_is_judged_too(self):
        assert ids(context_processor_messages([{"BACKEND": self.ENGINE}])) == [
            "mvp.E015",
            "mvp.E015",
        ]

    def test_another_template_engine_is_left_alone(self):
        engines = [{"BACKEND": "django.template.backends.jinja2.Jinja2"}]

        assert context_processor_messages(engines) == []


class TestIconsMenusAndForms:
    ICONS = {"default": {}}
    MENUS = {"renderers": {"sidebar": "x"}}

    def test_the_repositorys_own_settings_report_nothing(self):
        assert check_icons_menus_form(None) == []

    def test_complete_settings_pass(self):
        assert (
            icons_menus_form_messages(
                self.ICONS, self.MENUS, "daisyui", ["daisyui", "bootstrap5"]
            )
            == []
        )

    @pytest.mark.parametrize("icons", [None, {}, {"other": {}}, "default"])
    def test_icons_without_a_default_are_an_error(self, icons):
        messages = icons_menus_form_messages(icons, self.MENUS, "daisyui", ["daisyui"])

        assert ids(messages) == ["mvp.E016"]

    @pytest.mark.parametrize(
        "menus", [None, {}, {"renderers": {}}, {"renderers": {"local": "x"}}]
    )
    def test_menus_without_a_sidebar_renderer_are_an_error(self, menus):
        messages = icons_menus_form_messages(self.ICONS, menus, "daisyui", ["daisyui"])

        assert ids(messages) == ["mvp.E017"]

    def test_an_unset_template_pack_and_allowed_list_are_each_an_error(self):
        messages = icons_menus_form_messages(self.ICONS, self.MENUS, None, None)

        assert ids(messages) == ["mvp.W012", "mvp.W012"]
        assert all(isinstance(message, checks.Warning) for message in messages)

    def test_a_pack_that_is_not_allowed_is_an_error(self):
        messages = icons_menus_form_messages(
            self.ICONS, self.MENUS, "daisyui", ["bootstrap5"]
        )

        assert ids(messages) == ["mvp.W012"]

    def test_a_missing_setting_stops_the_check_command(self, settings):
        del settings.FLEX_MENUS

        with pytest.raises(SystemCheckError, match=r"mvp\.E017"):
            call_command("check", "mvp", stderr=StringIO())


class TestConfigShape:
    def test_the_repositorys_own_settings_report_nothing(self):
        assert check_config_shape(None) == []

    def test_a_section_that_is_not_a_dict_is_an_error_naming_its_path(self):
        messages = config_shape_messages({"layout": {"sidebar": "icons"}})

        assert ids(messages) == ["mvp.E019"]
        assert "MVP_CONFIG['layout']['sidebar']" in messages[0].msg

    def test_a_value_of_the_wrong_type_is_an_error_naming_its_path(self):
        messages = config_shape_messages({"layout": {"sidebar": {"resizable": "yes"}}})

        assert ids(messages) == ["mvp.E019"]
        assert "MVP_CONFIG['layout']['sidebar']['resizable']" in messages[0].msg

    @pytest.mark.parametrize(
        "config",
        [
            {"theme": {"choices": "dark"}},
            {"layout": {"navbar": {"end": "mvp.actions.search"}}},
            {"layout": {"navbar": {"actions": "mvp.actions.search"}}},
            {"search": {"kinds": "page"}},
        ],
    )
    def test_a_text_where_a_list_belongs_is_an_error(self, config):
        assert ids(config_shape_messages(config)) == ["mvp.E019"]

    def test_a_list_entry_that_is_not_a_name_is_an_error(self):
        messages = config_shape_messages({"layout": {"navbar": {"end": [3]}}})

        assert ids(messages) == ["mvp.E019"]

    def test_an_unknown_key_is_a_warning_with_the_closest_known_key(self):
        messages = config_shape_messages({"layout": {"sidebar": {"colapse": "icons"}}})

        assert ids(messages) == ["mvp.W008"]
        assert isinstance(messages[0], checks.Warning)
        assert "MVP_CONFIG['layout']['sidebar']['colapse']" in messages[0].msg
        assert '"collapse"' in messages[0].msg

    def test_an_unknown_key_with_no_close_match_names_no_suggestion(self):
        messages = config_shape_messages({"zzzzzz": 1})

        assert ids(messages) == ["mvp.W008"]
        assert "Did you mean" not in messages[0].msg

    def test_a_key_the_package_no_longer_reads_is_left_to_its_own_warning(self):
        config = {
            "page_title": {"layout": "x"},
            "layout": {"sidebar": {"footer": []}, "navbar": {"desktop": {}}},
        }

        assert config_shape_messages(config) == []

    def test_a_lazy_string_is_text(self):
        from django.utils.translation import gettext_lazy

        config = {"site_name": gettext_lazy("Mine")}

        assert config_shape_messages(config) == []

    def test_a_setting_that_is_not_a_dict_is_an_error(self, settings):
        settings.MVP_CONFIG = "layout"

        assert ids(check_config_shape(None)) == ["mvp.E019"]

    def test_the_shape_names_every_key_the_defaults_have_and_no_other(self):
        from mvp.config import MVP_CONFIG

        def paths(value, prefix=()):
            if not isinstance(value, dict):
                return {prefix}
            found = set()
            for key, inner in value.items():
                found |= paths(inner, (*prefix, key))
            return found

        def shape_paths(shape, prefix=()):
            found = set()
            for key, inner in shape.items():
                if isinstance(inner, dict):
                    found |= shape_paths(inner, (*prefix, key))
                else:
                    found.add((*prefix, key))
            return found

        in_defaults = {p for p in paths(MVP_CONFIG) if p not in REMOVED_KEYS}

        assert shape_paths(CONFIG_SHAPE) == in_defaults

    def test_a_crash_in_another_check_no_longer_follows_a_wrong_shape(
        self, monkeypatch
    ):
        from mvp.config import MVP_CONFIG

        monkeypatch.setitem(MVP_CONFIG["layout"], "sidebar", "icons")
        monkeypatch.setitem(MVP_CONFIG["theme"], "choices", "dark")

        assert check_layout(None) == []
        assert check_theme_choices(None) == []


class TestBrandResolvers:
    def test_the_repositorys_own_settings_report_nothing(self):
        assert check_brand_resolvers(None) == []

    def test_a_path_that_does_not_import_is_an_error_naming_the_key(self):
        messages = resolver_messages({"logo_resolver": "no.such.module.function"})

        assert ids(messages) == ["mvp.E020"]
        assert '["logo_resolver"]' in messages[0].msg

    def test_a_name_that_is_not_callable_is_an_error(self):
        messages = resolver_messages({"icon_resolver": "mvp.utils.logger"})

        assert ids(messages) == ["mvp.E020"]

    def test_a_brand_that_is_not_a_dict_is_left_to_the_shape_check(self):
        assert resolver_messages("mvp.utils.logo_url") == []


class TestNavbarWidgets:
    @staticmethod
    def exists(known):
        return lambda name: name in known

    def test_the_repositorys_own_settings_report_nothing(self):
        assert check_navbar_widgets(None) == []

    def test_a_name_with_a_component_passes(self):
        navbar = {"end": ["mvp.actions.theme-cycle"], "actions": []}

        exists = self.exists({"cotton/mvp/actions/theme_cycle.html"})

        assert navbar_widget_messages(navbar, exists) == []

    def test_a_component_in_a_folder_passes(self):
        navbar = {"end": ["mvp.search"]}

        assert (
            navbar_widget_messages(
                navbar, self.exists({"cotton/mvp/search/index.html"})
            )
            == []
        )

    def test_a_misspelled_name_is_an_error_naming_the_list_and_the_name(self):
        navbar = {"actions": ["mvp.actions.serch"]}

        messages = navbar_widget_messages(navbar, self.exists(set()))

        assert ids(messages) == ["mvp.E021"]
        assert '["actions"]' in messages[0].msg
        assert "mvp.actions.serch" in messages[0].msg

    def test_a_list_of_the_wrong_shape_is_left_to_the_shape_check(self):
        assert navbar_widget_messages({"end": "x"}, self.exists(set())) == []


class TestPwa:
    @staticmethod
    def found(path):
        return path

    @staticmethod
    def missing(path):
        return None

    def test_the_repositorys_own_settings_report_nothing(self):
        assert check_pwa(None) == []

    @pytest.mark.parametrize("pwa", [False, None, {}])
    def test_off_means_nothing_is_checked(self, pwa):
        assert pwa_messages(pwa, self.missing) == []

    @pytest.mark.parametrize(
        "pwa", [True, {"color": "#fff"}, {"theme_color": ""}, {"theme_color": 3}]
    )
    def test_a_setting_without_a_theme_color_is_an_error(self, pwa):
        assert ids(pwa_messages(pwa, self.found)) == ["mvp.E022"]

    def test_images_that_are_found_pass(self):
        assert pwa_messages({"theme_color": "#fff"}, self.found) == []

    def test_images_that_are_not_found_are_a_warning_naming_the_command(self):
        messages = pwa_messages({"theme_color": "#fff"}, self.missing)

        assert ids(messages) == ["mvp.W009"]
        assert isinstance(messages[0], checks.Warning)
        assert "mvp_pwa_icons" in messages[0].hint
        assert "brand/pwa/apple-touch-icon.png" in messages[0].msg


class TestUnguardedViews:
    def test_the_repositorys_own_urls_report_nothing(self):
        assert check_unguarded_views(None) == []

    @pytest.mark.urls("tests.urls_unguarded")
    def test_a_view_with_no_access_mixin_is_a_warning_naming_the_route(self):
        messages = check_unguarded_views(None)

        assert sorted(ids(messages)) == ["mvp.W010"] * 3
        routes = " ".join(message.msg for message in messages)
        for route in ("open/create/", "open/update/", "open/delete/"):
            assert route in routes
        for left_alone in ("guarded/", "public/", "decorated/", "wrapped/"):
            assert left_alone not in routes

    @pytest.mark.urls("tests.urls_unguarded_host")
    def test_a_mounted_app_is_judged_by_its_own_check(self):
        messages = check_unguarded_views(None)

        assert [message.msg.split('"')[1] for message in messages] == [
            "open-app/create/"
        ]

    @pytest.mark.urls("tests.urls_unguarded")
    def test_the_middleware_guards_every_route(self, settings):
        settings.MIDDLEWARE = [
            *settings.MIDDLEWARE,
            "django.contrib.auth.middleware.LoginRequiredMiddleware",
        ]

        assert check_unguarded_views(None) == []

    @pytest.mark.urls("tests.urls_unguarded")
    def test_an_open_route_is_reported_as_a_warning_by_the_check_command(self):
        stderr = StringIO()

        call_command("check", "mvp", stderr=stderr)

        assert "mvp.W010" in stderr.getvalue()


class TestWrongShapesDoNotCrashTheOtherChecks:
    @pytest.mark.parametrize(
        ("key", "value"),
        [
            ("search", None),
            ("search", {"kinds": 5}),
            ("theme", "x"),
            ("layout", {"navbar": "x"}),
        ],
    )
    def test_the_check_command_reports_instead_of_crashing(
        self, monkeypatch, key, value
    ):
        from mvp.config import MVP_CONFIG

        monkeypatch.setitem(MVP_CONFIG, key, value)

        call_command("check", "mvp", stderr=StringIO())

    def test_a_template_pack_list_that_is_not_a_list_is_an_error(self):
        messages = icons_menus_form_messages(
            {"default": {}}, {"renderers": {"sidebar": "x"}}, "daisyui", 5
        )

        assert ids(messages) == ["mvp.W012"]
