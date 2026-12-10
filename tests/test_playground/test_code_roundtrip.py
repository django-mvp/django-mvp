"""The code a playground shows draws the page the playground draws.

The code is written to a module as a view, routed and requested, and the page it
draws is compared with the configured playground's. Each of the five test views
has every ``PageSettings`` field changed, a title with a ``%`` and a lead with a
line break and a quote among them.

Source: mvp/playground/source.py
"""

import importlib.util
import random
import re
import sys
import types

import pytest
from bs4 import BeautifulSoup
from django.urls import clear_url_caches, include, path, reverse, set_urlconf

from tests.factories import ProductFactory
from tests.test_playground import urls as original
from tests.test_playground.test_mixin import items

pytestmark = [pytest.mark.urls("tests.test_playground.urls"), pytest.mark.django_db]

LEAD = "First line\nsays \"hello\" and 'bye' 100%"
TITLE = "50% off: the title"
PAGES = ["basic", "list", "form", "detail", "delete"]


@pytest.fixture
def product():
    return ProductFactory()


def url_of(name, product):
    kwargs = {"pk": product.pk} if name in {"detail", "delete"} else {}
    return reverse(name, kwargs=kwargs)


def every_field(client, name, product, hidden):
    """Return values that change every ``PageSettings`` field of a test view."""
    own = items(client.get(url_of(name, product)).context)
    other_layout = next(
        choice["value"]
        for choice in own["page_title_layout"]["choices"]
        if not choice["checked"]
    )
    sent = {
        "page_eyebrow": "An eyebrow",
        "page_title": TITLE,
        "page_lead": LEAD,
        "page_title_layout": other_layout,
        "page_width": "narrow",
        "page_info": "on" if own["page_info"]["value"] != "on" else "",
        "density": "loose",
        "columns": "3",
        "preset": "two",
        "hint": "on",
        "note": "A note\nwith a break",
    }
    if hidden:
        sent["hide_title"] = "on"
    return sent


def page_of(response):
    """The page a response draws, without the panel or what it adds."""
    soup = BeautifulSoup(response.content, "html.parser")
    for element in soup.select("#mvp-playground, .mvp-playground-trigger"):
        element.decompose()
    stage = soup.find(id="mvp-playground-stage")
    if stage:
        stage.unwrap()
    # The language form returns to the address asked for, and carries a token.
    for element in soup.select("input[name=csrfmiddlewaretoken], input[name=next]"):
        element.decompose()
    # Each render names its sidebar at random, and the log in link returns to the
    # address asked for.
    html = re.sub(r"-[0-9a-f]{12}\b", "-id", soup.body.prettify())
    return re.sub(r"next=[^\"]*", "next=", html)


@pytest.fixture
def route_pasted(tmp_path, settings):
    """Return a function that routes a pasted view in place of a test view."""
    made = []

    def route(name, code, class_name):
        module_name = f"pasted_{name}"
        file = tmp_path / f"{module_name}.py"
        file.write_text(code)
        spec = importlib.util.spec_from_file_location(module_name, file)
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
        pasted = getattr(module, class_name).as_view()
        patterns = [
            path(str(entry.pattern), pasted, name=name) if entry.name == name else entry
            for entry in original.urlpatterns
            if hasattr(entry, "name")
        ]
        urls = types.ModuleType("pasted_urls")
        urls.urlpatterns = [*patterns, path("", include("demo.urls"))]
        sys.modules["pasted_urls"] = urls
        made.extend([module_name, "pasted_urls"])
        settings.ROOT_URLCONF = "pasted_urls"
        set_urlconf(None)
        clear_url_caches()

    yield route
    for module_name in made:
        sys.modules.pop(module_name, None)
    clear_url_caches()


class TestPastedCode:
    @pytest.mark.parametrize("hidden", [False, True])
    @pytest.mark.parametrize("name", PAGES)
    def test_the_code_draws_the_page_the_playground_draws(
        self, client, product, route_pasted, name, hidden
    ):
        sent = every_field(client, name, product, hidden)
        random.seed(1)
        configured = client.get(
            url_of(name, product), {f"set-{key}": value for key, value in sent.items()}
        )
        code = configured.context["playground"]["code"]
        class_name = type(configured.context["view"]).__name__

        route_pasted(name, code, class_name)
        random.seed(1)  # the product card's text is random
        pasted = client.get(url_of(name, product))

        assert pasted.status_code == 200
        assert "playground" not in pasted.context
        assert page_of(pasted) == page_of(configured)
