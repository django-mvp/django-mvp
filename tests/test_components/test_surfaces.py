"""No rendered page paints a surface that ignores the base colours' meanings (#626).

Source: docs/theming.md, specs/002-front-end-themes-branding/spec.md

base-100 is raised and base-300 is sunk, so either may be named. base-200 is the
page, and a part of a page that names it vanishes into the page behind it. A
border named after a base colour vanishes on that surface, which is what
``border-line`` is for. The entrance background is the one element that is the
page itself. Reading the rendered pages catches a new hardcoded surface whichever
template it came from, including one a component draws from an attribute.
"""

import re

import pytest
from bs4 import BeautifulSoup
from django.test import Client

from tests.factories import ProductFactory

pytestmark = pytest.mark.django_db

PAGES = (
    "/products/",
    "/products/create/",
    "/layout/side/",
    "/layout/title/",
    "/components/",
    "/components/placeholder/",
    "/components/avatar/",
    "/components/card/",
    "/components/dropdown/",
    "/components/data-field/",
    "/components/modal/",
    "/components/formset/",
    "/errors/404/",
)

HARDCODED = re.compile(r"^(?:[\w-]+:)*(?:bg-base-200|border-base-\d+)$")

# The entrance page has no shell, so its background element is the page.
THE_PAGE_ITSELF = "min-h-screen"

# The package's dropdown panel draws its edge on its own bg-base-100 surface.
OWN_EDGE = {"mvp-toolbar-dropdown-panel", "mvp-toolbar-dropdown-foot"}


def hardcoded_surfaces(html):
    """Every class on the page that paints a surface against the meanings."""
    found = []
    for element in BeautifulSoup(html, "html.parser").find_all(class_=True):
        classes = element["class"]
        if THE_PAGE_ITSELF in classes:
            continue
        own_edge = OWN_EDGE.intersection(classes)
        found += [
            name
            for name in classes
            if HARDCODED.match(name)
            and not (own_edge and name.startswith("border-base-"))
        ]
    return found


class TestHardcodedSurfaces:
    @pytest.fixture(autouse=True)
    def urls_mounted(self, settings):
        settings.ROOT_URLCONF = "demo.urls"

    def test_no_page_names_a_surface_against_its_meaning(self):
        ProductFactory.create_batch(2)
        client = Client()

        failures = []
        for path in PAGES:
            response = client.get(path)
            if response.status_code != 200:
                failures.append(f"{path}: status {response.status_code}")
                continue
            found = hardcoded_surfaces(response.content.decode())
            if found:
                failures.append(f"{path}: {found}")

        assert not failures, "\n".join(failures)

    def test_a_card_on_the_page_colour_is_found(self):
        html = '<div class="card bg-base-200">x</div><hr class="border-base-300">'

        assert hardcoded_surfaces(html) == ["bg-base-200", "border-base-300"]

    def test_the_entrance_background_is_the_page(self):
        html = '<div class="min-h-screen bg-base-200">x</div>'

        assert hardcoded_surfaces(html) == []

    def test_a_dropdown_panels_own_edge_is_not_reported(self):
        html = '<div class="mvp-toolbar-dropdown-panel border-base-300">x</div>'

        assert hardcoded_surfaces(html) == []

    def test_an_edge_on_another_element_in_the_panel_is_found(self):
        html = (
            '<div class="mvp-toolbar-dropdown-panel border-base-300">'
            '<hr class="border-base-300"></div>'
        )

        assert hardcoded_surfaces(html) == ["border-base-300"]
