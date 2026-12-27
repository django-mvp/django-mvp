"""What a person reading the email in a mail client relies on (FS-021).

The base template is a template, not a Python module, so there is nothing for
this module to mirror. Each test reads the rendered HTML for a behaviour mail
clients depend on: a message that reads with images blocked, the dark scheme,
the phone width, and colours Outlook honours.
"""

import re

import pytest
from bs4 import BeautifulSoup
from django.conf import settings
from django.contrib.sites.models import Site
from django.db import transaction
from django.template import Context, Template
from django.test import override_settings
from django_cotton.compiler_regex import CottonCompiler

from mvp.email import brand as brand_module
from mvp.email.brand import LOGO_DARK, EmailBrand

compiler = CottonCompiler()

CHILD = """{% extends "mvp/email/base.html" %}
{% block body %}
<h1>Heading</h1>
<p>BODY-MARKER</p>
<c-mvp.email.button href="https://example.org/go" text="Go" />
{% endblock %}
"""

DARK_SCHEME = "@media (prefers-color-scheme: dark)"


def render():
    """Render the child template with no request in the context."""
    return Template(compiler.process(CHILD)).render(Context())


def block_of(html, at_rule):
    """Return the text of the style-block rule that opens with ``at_rule``."""
    start = html.index(at_rule)
    return html[start : html.index("\n    }", start)]


@pytest.fixture(autouse=True)
def fresh_brand():
    """Read the brand afresh for each test."""
    EmailBrand.current.cache_clear()
    yield
    EmailBrand.current.cache_clear()


@pytest.fixture
def site(db, mvp_config):
    """The current Site, named and addressed, with no configured site name."""
    mvp_config("site_name", None)
    Site.objects.clear_cache()
    Site.objects.filter(pk=1).update(domain="mail.example.com", name="Acme Mail")
    Site.objects.clear_cache()
    yield Site.objects.get_current()
    Site.objects.clear_cache()


@pytest.fixture(scope="module")
def html(django_db_setup, django_db_blocker):
    """The child template rendered once for the module: most tests only read it.

    The site is named and addressed inside a transaction that is rolled back,
    and the settings and brand cache the render touches are restored, so the
    one render leaves nothing behind for the next module.
    """
    with (
        override_settings(MVP_CONFIG={**settings.MVP_CONFIG, "site_name": None}),
        django_db_blocker.unblock(),
        transaction.atomic(),
    ):
        Site.objects.clear_cache()
        Site.objects.filter(pk=1).update(domain="mail.example.com", name="Acme Mail")
        Site.objects.clear_cache()
        EmailBrand.current.cache_clear()
        try:
            rendered = render()
        finally:
            EmailBrand.current.cache_clear()
            Site.objects.clear_cache()
            transaction.set_rollback(True)
    return rendered


@pytest.fixture
def no_dark_logo(monkeypatch):
    """Make the static finders find no dark logo file."""
    find = brand_module.finders.find
    monkeypatch.setattr(
        brand_module.finders,
        "find",
        lambda path, *args, **kwargs: (
            None if path == LOGO_DARK else find(path, *args, **kwargs)
        ),
    )


class TestImagesBlocked:
    def test_every_image_is_named_for_the_site(self, html):
        images = BeautifulSoup(html, "html.parser").find_all("img")

        assert images
        assert {img.get("alt") for img in images} == {"Acme Mail"}

    def test_the_message_reads_without_its_images(self, html):
        soup = BeautifulSoup(html, "html.parser")
        for image in soup.find_all("img"):
            image.decompose()
        text = soup.get_text(" ", strip=True)

        assert "BODY-MARKER" in text
        assert "Heading" in text
        assert "Go" in text
        assert "Acme Mail" in text

    def test_no_colour_or_shape_is_drawn_by_an_image(self, html):

        assert "background-image" not in html
        assert "url(" not in html
        assert not re.search(r"background=[\"']", html)


class TestDarkScheme:
    def test_the_dark_rules_carry_the_dark_palette(self, html):
        dark = block_of(html, DARK_SCHEME)
        palette = EmailBrand.current().dark

        for colour in (
            palette.page,
            palette.surface,
            palette.border,
            palette.text,
            palette.muted,
            palette.primary,
            palette.primary_content,
        ):
            assert colour in dark

    def test_the_dark_rules_do_not_carry_a_light_only_colour(self, html):
        brand = EmailBrand.current()
        dark = block_of(html, DARK_SCHEME)

        for colour in set(vars(brand.light).values()) - set(vars(brand.dark).values()):
            assert colour not in dark

    def test_a_dark_logo_is_shown_when_the_brand_has_one(self, html):
        brand = EmailBrand.current()
        sources = [
            img["src"] for img in BeautifulSoup(html, "html.parser").find_all("img")
        ]

        assert brand.logo_dark
        assert sources == [
            f"https://mail.example.com{brand.logo}",
            f"https://mail.example.com{brand.logo_dark}",
        ]
        assert "display: block !important" in block_of(html, DARK_SCHEME)

    def test_the_dark_logo_is_hidden_until_the_dark_scheme(self, html):
        soup = BeautifulSoup(html, "html.parser")
        light, dark = soup.find_all("img")

        assert "display: none" not in light["style"]
        assert "display: none" in dark["style"]

    def test_there_is_no_dark_logo_element_when_the_brand_has_none(
        self, site, no_dark_logo
    ):
        html = render()
        sources = [
            img["src"] for img in BeautifulSoup(html, "html.parser").find_all("img")
        ]

        assert EmailBrand.current().logo_dark is None
        assert sources == [f"https://mail.example.com{EmailBrand.current().logo}"]
        assert "logo_dark" not in html
        assert "display: none !important" not in block_of(html, DARK_SCHEME)


class TestNarrowScreen:
    def test_a_narrow_width_rule_is_present(self, html):

        assert re.search(r"@media \(max-width: \d+px\)", html)


class TestOutlookColours:
    @staticmethod
    def cell_colours(html):
        """Collect the background colours table cells carry, as attribute or inline style."""
        colours = set()
        for cell in BeautifulSoup(html, "html.parser").find_all("td"):
            if cell.get("bgcolor"):
                colours.add(cell["bgcolor"].lower())
            match = re.search(
                r"background-color:\s*(#[0-9a-fA-F]{3,8})", cell.get("style", "")
            )
            if match:
                colours.add(match.group(1).lower())
        return colours

    def test_the_palette_colours_are_on_table_cells(self, html):
        light = EmailBrand.current().light
        colours = self.cell_colours(html)

        missing = [
            name
            for name in ("page", "surface", "primary")
            if getattr(light, name).lower() not in colours
        ]
        assert missing == []
