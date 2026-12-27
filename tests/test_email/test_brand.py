"""Tests for mvp.email.brand: the colours and logos an email is drawn in (FS-021)."""

import math

import pytest
from coloraide import Color
from django.template import Context, Template
from django.test import RequestFactory

from mvp.config import MVP_CONFIG
from mvp.email.brand import PACKAGE_STATIC, EmailBrand

# The packaged daisyUI themes, as mvp/static/css/django-mvp.css writes them.
LIGHT = {
    "base-100": "oklch(100% 0 0)",
    "base-200": "oklch(98% 0 0)",
    "base-300": "oklch(95% 0 0)",
    "base-content": "oklch(21% .006 285.885)",
    "primary": "oklch(45% .24 277.023)",
    "primary-content": "oklch(93% .034 272.788)",
}
DARK = {
    "base-100": "oklch(25.33% .016 252.42)",
    "base-200": "oklch(23.26% .014 253.1)",
    "base-300": "oklch(21.15% .012 254.09)",
    "base-content": "oklch(97.807% .029 256.847)",
    "primary": "oklch(58% .233 277.117)",
    "primary-content": "oklch(96% .018 272.314)",
}

# A complete theme a project could write, in hex so a test can recognise a value.
BRANDX = (
    "--color-base-100:#111111;--color-base-200:#222222;--color-base-300:#333333;"
    "--color-base-content:#eeeeee;--color-primary:#ff8800;--color-primary-content:#000000;"
)


def hex_of(colour: str) -> str:
    """The sRGB hex of a CSS colour, converted by coloraide in the test itself."""
    return Color(colour).convert("srgb").fit().to_string(hex=True)


def seventy_percent_over(top: str, bottom: str) -> str:
    """``top`` laid over ``bottom`` at 70% opacity, channel by channel, rounding halves up."""
    channels = [
        math.floor(
            int(top[i : i + 2], 16) * 0.7 + int(bottom[i : i + 2], 16) * 0.3 + 0.5
        )
        for i in (1, 3, 5)
    ]
    return "#" + "".join(f"{c:02x}" for c in channels)


@pytest.fixture(autouse=True)
def fresh_brand():
    """Each test reads the stylesheets afresh, and leaves nothing cached behind."""
    EmailBrand.current.cache_clear()
    yield
    EmailBrand.current.cache_clear()


@pytest.fixture(scope="module")
def packaged_brand():
    """The brand read from the packaged themes and logos once: tests only read it."""
    EmailBrand.current.cache_clear()
    brand, problems = EmailBrand.current(), EmailBrand.problems()
    EmailBrand.current.cache_clear()
    return brand, problems


@pytest.fixture
def project_css(tmp_path, settings):
    """Write a project stylesheet into a ``STATICFILES_DIRS`` entry, found before the package's."""
    settings.STATICFILES_DIRS = [tmp_path]

    def write(text, name="project.css"):
        (tmp_path / "css").mkdir(exist_ok=True)
        (tmp_path / "css" / name).write_text(text)

    return write


@pytest.fixture
def brandx_theme(monkeypatch):
    """Make the light theme a project theme named ``brandx``."""
    monkeypatch.setitem(MVP_CONFIG["theme"], "default", "brandx")


class TestEmailBrandPackagedThemes:
    def test_light_palette_is_read_from_the_packaged_theme(self, packaged_brand):
        expected = {
            "page": hex_of(LIGHT["base-200"]),
            "surface": hex_of(LIGHT["base-100"]),
            "border": hex_of(LIGHT["base-300"]),
            "text": hex_of(LIGHT["base-content"]),
            "muted": seventy_percent_over(
                hex_of(LIGHT["base-content"]), hex_of(LIGHT["base-100"])
            ),
            "primary": hex_of(LIGHT["primary"]),
            "primary_content": hex_of(LIGHT["primary-content"]),
        }

        light = packaged_brand[0].light

        assert {name: getattr(light, name) for name in expected} == expected

    def test_dark_palette_is_read_from_the_packaged_theme(self, packaged_brand):
        expected = {
            "page": hex_of(DARK["base-200"]),
            "surface": hex_of(DARK["base-100"]),
            "border": hex_of(DARK["base-300"]),
            "text": hex_of(DARK["base-content"]),
            "muted": seventy_percent_over(
                hex_of(DARK["base-content"]), hex_of(DARK["base-100"])
            ),
            "primary": hex_of(DARK["primary"]),
            "primary_content": hex_of(DARK["primary-content"]),
        }

        dark = packaged_brand[0].dark

        assert {name: getattr(dark, name) for name in expected} == expected

    def test_dark_palette_follows_the_configured_dark_theme(self, monkeypatch):
        monkeypatch.setitem(MVP_CONFIG["theme"], "dark", "nord")

        surface = EmailBrand.current().dark.surface

        assert surface == hex_of("oklch(95.127% .007 260.731)")


class TestEmailBrandProjectStylesheets:
    def test_project_values_win_over_the_packaged_theme_of_the_same_name(
        self, project_css
    ):
        project_css(
            "[data-theme=light]{--color-base-100:#112233;--color-primary:#445566}"
        )

        light = EmailBrand.current().light

        assert (light.surface, light.primary) == ("#112233", "#445566")
        assert light.page == hex_of(LIGHT["base-200"])

    def test_a_theme_only_the_project_defines_is_read(self, project_css, brandx_theme):
        project_css(f"[data-theme=brandx]{{{BRANDX}}}")

        light = EmailBrand.current().light

        assert (light.page, light.surface, light.border) == (
            "#222222",
            "#111111",
            "#333333",
        )
        assert (light.text, light.primary, light.primary_content) == (
            "#eeeeee",
            "#ff8800",
            "#000000",
        )

    def test_the_first_value_found_for_a_property_wins(self, project_css, brandx_theme):
        project_css(
            f"[data-theme=brandx]{{{BRANDX}}}[data-theme=brandx]{{--color-base-100:#abcdef}}"
        )

        assert EmailBrand.current().light.surface == "#111111"

    def test_a_theme_inside_a_layer_is_read(self, project_css, brandx_theme):
        project_css(f"@layer base{{@layer inner{{[data-theme=brandx]{{{BRANDX}}}}}}}")

        assert EmailBrand.current().light.surface == "#111111"

    def test_a_var_value_is_skipped(self, project_css, brandx_theme):
        project_css(
            f"[data-theme=brandx]{{--color-base-100:var(--elsewhere)}}[data-theme=brandx]{{{BRANDX}}}"
        )

        assert EmailBrand.current().light.surface == "#111111"

    @pytest.mark.parametrize(
        "selector",
        [
            "[data-theme=brandx]",
            "[data-theme='brandx']",
            ":root[data-theme=brandx]",
            "[data-theme=brandx]:root",
            ":root:has(input.theme-controller[value=brandx]:checked),[data-theme=brandx]",
            "[data-theme=brandx],.card [data-theme=other]",
        ],
    )
    def test_a_selector_that_is_the_theme_on_its_own_contributes(
        self, project_css, brandx_theme, selector
    ):
        project_css(
            f"{selector}{{--color-base-100:#ff0000}}[data-theme=brandx]{{{BRANDX}}}"
        )

        assert EmailBrand.current().light.surface == "#ff0000"

    @pytest.mark.parametrize(
        "selector",
        [
            "[data-theme=brandx] .mvp-sidebar",
            ".card[data-theme=brandx]",
            "[data-theme=brandxy]",
        ],
    )
    def test_a_selector_that_is_not_the_theme_on_its_own_does_not_contribute(
        self, project_css, brandx_theme, selector
    ):
        project_css(
            f"{selector}{{--color-base-100:#ff0000}}[data-theme=brandx]{{{BRANDX}}}"
        )

        assert EmailBrand.current().light.surface == "#111111"


class TestEmailBrandThemeReferences:
    """Colours given through ``var()``, resolved against the custom properties of the same theme."""

    # A theme pair mapped onto the project's own tokens, in one rule both themes share,
    # with each theme's tokens in a rule of its own.
    MAPPED = (
        '[data-theme="brand"], [data-theme="brand-dark"] {'
        "  --color-base-100: var(--brand-surface);"
        "  --color-primary: var(--brand-ink);"
        "}"
        '[data-theme="brand"] { --brand-surface: #ffffff; --brand-ink: #24365c; }'
        '[data-theme="brand-dark"] { --brand-surface: #1b1f27; --brand-ink: #9db4e6; }'
    )

    @pytest.fixture
    def brand_themes(self, monkeypatch):
        monkeypatch.setitem(MVP_CONFIG["theme"], "default", "brand")
        monkeypatch.setitem(MVP_CONFIG["theme"], "dark", "brand-dark")

    def test_a_theme_mapped_onto_its_own_properties_is_read(
        self, project_css, brand_themes
    ):
        project_css(self.MAPPED)

        brand = EmailBrand.current()

        assert (brand.light.surface, brand.light.primary) == ("#ffffff", "#24365c")
        assert (brand.dark.surface, brand.dark.primary) == ("#1b1f27", "#9db4e6")

    def test_a_theme_mapped_onto_its_own_properties_reports_no_problems(
        self, project_css, brand_themes
    ):
        project_css(self.MAPPED)

        assert EmailBrand.problems() == []

    def test_a_reference_is_resolved_from_another_stylesheet(
        self, project_css, brandx_theme
    ):
        project_css(
            "[data-theme=brandx]{--color-primary:var(--ink)}", name="mapping.css"
        )
        project_css("[data-theme=brandx]{--ink:#ff8800}", name="palette.css")

        assert EmailBrand.current().light.primary == "#ff8800"

    def test_a_chain_of_references_is_resolved(self, project_css, brandx_theme):
        project_css(
            "[data-theme=brandx]{--color-primary:var(--accent);--accent:var(--ink);--ink:#ff8800}"
        )

        assert EmailBrand.current().light.primary == "#ff8800"

    def test_a_reference_inside_a_colour_function_is_resolved(
        self, project_css, brandx_theme
    ):
        project_css(
            "[data-theme=brandx]{--color-primary:rgb(var(--ink));--ink:255 136 0}"
        )

        assert EmailBrand.current().light.primary == "#ff8800"

    def test_the_fallback_is_used_when_the_property_is_not_defined(
        self, project_css, brandx_theme
    ):
        project_css(
            "[data-theme=brandx]{--color-primary:var(--nowhere, var(--also-nowhere, #ff8800))}"
        )

        assert EmailBrand.current().light.primary == "#ff8800"

    def test_the_defined_property_wins_over_the_fallback(
        self, project_css, brandx_theme
    ):
        project_css(
            "[data-theme=brandx]{--color-primary:var(--ink, #000000);--ink:#ff8800}"
        )

        assert EmailBrand.current().light.primary == "#ff8800"

    def test_the_first_value_found_for_a_referenced_property_wins(
        self, project_css, brandx_theme
    ):
        project_css(
            "[data-theme=brandx]{--color-primary:var(--ink);--ink:#ff8800}[data-theme=brandx]{--ink:#000000}"
        )

        assert EmailBrand.current().light.primary == "#ff8800"

    def test_a_reference_is_resolved_only_within_its_own_theme(
        self, project_css, brandx_theme
    ):
        project_css(
            "[data-theme=brandx]{--color-primary:var(--ink)}[data-theme=other]{--ink:#ff8800}"
        )

        assert EmailBrand.current().light.primary == hex_of(LIGHT["primary"])

    def test_a_project_reference_wins_over_the_packaged_theme_of_the_same_name(
        self, project_css
    ):
        project_css("[data-theme=light]{--color-primary:var(--ink);--ink:#ff8800}")

        assert EmailBrand.current().light.primary == "#ff8800"

    def test_an_unresolved_reference_falls_back_and_is_reported_naming_the_property(
        self, project_css, brandx_theme
    ):
        project_css(
            "[data-theme=brandx]{--color-primary:var(--brand-ink);--color-base-100:#112233}"
        )

        brand = EmailBrand.current()
        problems = EmailBrand.problems()

        assert (brand.light.primary, brand.light.surface) == (
            hex_of(LIGHT["primary"]),
            "#112233",
        )
        assert [problem.id for problem in problems] == ["mvp.W003"]
        assert "brandx" in str(problems[0])
        assert "--color-primary" in str(problems[0])
        assert "--brand-ink" in str(problems[0])

    def test_a_reference_that_loops_back_is_reported(self, project_css, brandx_theme):
        project_css(
            "[data-theme=brandx]{--color-primary:var(--a);--a:var(--b);--b:var(--a)}"
        )

        brand = EmailBrand.current()
        problems = EmailBrand.problems()

        assert brand.light.primary == hex_of(LIGHT["primary"])
        assert [problem.id for problem in problems] == ["mvp.W003"]

    def test_a_theme_named_by_a_rule_is_not_reported_as_undefined(
        self, project_css, brandx_theme
    ):
        project_css("[data-theme=brandx]{--brand-ink:#24365c}")

        assert EmailBrand.problems() == []


class TestEmailBrandLogos:
    def test_both_packaged_logos_are_given_as_static_urls(self, packaged_brand):
        brand = packaged_brand[0]

        assert (brand.logo, brand.logo_dark) == (
            "/static/brand/email/logo.png",
            "/static/brand/email/logo_dark.png",
        )

    def test_the_dark_logo_is_given_only_when_the_file_exists(
        self, tmp_path, project_css, monkeypatch, settings
    ):
        project_css(f"[data-theme=brandx]{{{BRANDX}}}")
        (tmp_path / "brand" / "email").mkdir(parents=True)
        (tmp_path / "brand" / "email" / "logo.png").write_bytes(b"")
        settings.STATICFILES_FINDERS = [
            "django.contrib.staticfiles.finders.FileSystemFinder"
        ]
        monkeypatch.setitem(MVP_CONFIG["theme"], "default", "brandx")
        monkeypatch.setitem(MVP_CONFIG["theme"], "dark", "brandx")

        brand = EmailBrand.current()

        assert (brand.logo, brand.logo_dark) == ("/static/brand/email/logo.png", None)

    @pytest.fixture
    def project_static(self, tmp_path, settings):
        """A project static directory, found before the package's own."""
        settings.STATICFILES_DIRS = [tmp_path]
        (tmp_path / "brand" / "email").mkdir(parents=True)
        return tmp_path / "brand" / "email"

    def test_a_project_logo_alone_hides_the_packages_dark_logo(self, project_static):
        (project_static / "logo.png").write_bytes(b"")

        brand = EmailBrand.current()

        assert (brand.logo, brand.logo_dark) == ("/static/brand/email/logo.png", None)

    def test_a_project_dark_logo_is_given(self, project_static):
        (project_static / "logo.png").write_bytes(b"")
        (project_static / "logo_dark.png").write_bytes(b"")

        assert EmailBrand.current().logo_dark == "/static/brand/email/logo_dark.png"

    def test_a_project_dark_logo_is_given_beside_the_packages_light_one(
        self, project_static
    ):
        (project_static / "logo_dark.png").write_bytes(b"")

        assert EmailBrand.current().logo_dark == "/static/brand/email/logo_dark.png"


class TestEmailBrandFallbacks:
    def test_an_undefined_light_theme_gives_the_packaged_light_palette(
        self, monkeypatch
    ):
        monkeypatch.setitem(MVP_CONFIG["theme"], "default", "nosuchtheme")

        brand = EmailBrand.current()

        assert brand.light.surface == hex_of(LIGHT["base-100"])
        assert brand.light.primary == hex_of(LIGHT["primary"])

    def test_an_undefined_theme_is_named_in_the_problems(self, monkeypatch):
        monkeypatch.setitem(MVP_CONFIG["theme"], "default", "nosuchtheme")

        problems = EmailBrand.problems()

        assert [
            str(problem) for problem in problems if "nosuchtheme" in str(problem)
        ] != []

    def test_the_packaged_themes_report_no_problems(self, packaged_brand):
        assert packaged_brand[1] == []

    def test_a_theme_setting_only_some_colours_takes_the_rest_from_the_packaged_light(
        self, project_css, brandx_theme
    ):
        project_css("[data-theme=brandx]{--color-primary:#ff8800}")

        light = EmailBrand.current().light

        assert light.primary == "#ff8800"
        assert (light.surface, light.page) == (
            hex_of(LIGHT["base-100"]),
            hex_of(LIGHT["base-200"]),
        )
        assert EmailBrand.problems() == []

    def test_a_dark_theme_setting_only_some_colours_takes_the_rest_from_the_packaged_dark(
        self, project_css, monkeypatch
    ):
        monkeypatch.setitem(MVP_CONFIG["theme"], "dark", "brandx")
        project_css("[data-theme=brandx]{--color-primary:#ff8800}")

        dark = EmailBrand.current().dark

        assert dark.primary == "#ff8800"
        assert dark.surface == hex_of(DARK["base-100"])

    def test_the_packaged_fallback_does_not_depend_on_the_static_finders(
        self, tmp_path, settings, monkeypatch
    ):
        settings.STATICFILES_DIRS = [tmp_path]
        settings.STATICFILES_FINDERS = [
            "django.contrib.staticfiles.finders.FileSystemFinder"
        ]
        monkeypatch.setitem(MVP_CONFIG["theme"], "default", "nosuchtheme")

        assert EmailBrand.current().light.surface == hex_of(LIGHT["base-100"])

    def test_the_packaged_stylesheet_is_read_last_even_when_the_finders_list_it_first(
        self, tmp_path, settings
    ):
        (tmp_path / "css").mkdir()
        (tmp_path / "css" / "brand.css").write_text(
            "[data-theme=light]{--color-primary:#ff0000}"
        )
        settings.STATICFILES_FINDERS = [
            "django.contrib.staticfiles.finders.FileSystemFinder"
        ]
        settings.STATICFILES_DIRS = [PACKAGE_STATIC, tmp_path]

        assert EmailBrand.current().light.primary == "#ff0000"

    def test_an_unreadable_value_falls_back_and_is_reported_by_theme_and_property(
        self, project_css, brandx_theme
    ):
        project_css(
            "[data-theme=brandx]{--color-primary:not-a-colour;--color-base-100:#112233}"
        )

        brand = EmailBrand.current()
        reported = [str(problem) for problem in EmailBrand.problems()]

        assert brand.light.primary == hex_of(LIGHT["primary"])
        assert brand.light.surface == "#112233"
        assert len(reported) == 1
        assert "brandx" in reported[0]
        assert "primary" in reported[0]

    def test_a_var_value_is_not_reported(self, project_css, brandx_theme):
        project_css(f"[data-theme=brandx]{{{BRANDX}--color-primary:var(--elsewhere)}}")

        assert EmailBrand.problems() == []

    def test_changing_the_configured_theme_and_clearing_the_cache_uses_the_new_colours(
        self, project_css, brandx_theme, monkeypatch
    ):
        project_css(f"[data-theme=brandx]{{{BRANDX}}}")
        monkeypatch.setitem(MVP_CONFIG["theme"], "default", "light")
        before = EmailBrand.current().light.surface

        monkeypatch.setitem(MVP_CONFIG["theme"], "default", "brandx")
        EmailBrand.current.cache_clear()

        assert (before, EmailBrand.current().light.surface) == (
            hex_of(LIGHT["base-100"]),
            "#111111",
        )


class TestEmailBrandRendering:
    def test_an_email_still_renders_when_the_theme_is_undefined(self, db, monkeypatch):
        monkeypatch.setitem(MVP_CONFIG["theme"], "default", "nosuchtheme")
        monkeypatch.setitem(MVP_CONFIG, "site_name", "Acme")
        source = Template(
            '{% extends "mvp/email/base.html" %}{% block body %}<p>Hello</p>{% endblock %}'
        )

        html = source.render(Context({"request": RequestFactory().get("/")}))

        assert hex_of(LIGHT["base-100"]) in html
        assert "Hello" in html


class TestEmailBrandCache:
    def test_current_is_cached_until_cleared(self, project_css, brandx_theme):
        project_css(f"[data-theme=brandx]{{{BRANDX}}}")
        first = EmailBrand.current()

        project_css(f"[data-theme=brandx]{{{BRANDX.replace('#111111', '#999999')}}}")

        assert EmailBrand.current() is first
        EmailBrand.current.cache_clear()
        assert EmailBrand.current().light.surface == "#999999"
