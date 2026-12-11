"""The default ``base.html`` django-mvp ships for hosts that do not write one.

``page_view.html`` and everything under it extend the unqualified ``base.html``.
That name is the project's to own, so a project template always wins — but a
reusable app cannot ask its host to write one, and without a fallback the whole
packaged chain raises ``TemplateDoesNotExist``. The package therefore ships a
``base.html`` that forwards to ``mvp/base.html`` and defines nothing of its own.

The first three tests run against a package-only engine, because the test
project (``demo``) ships its own ``base.html`` and shadows the packaged one in
the configured engine — which is what the last test asserts.
"""

import json
import re
from pathlib import Path

import pytest
from bs4 import BeautifulSoup
from django.apps import apps
from django.conf import settings
from django.contrib.auth.models import AnonymousUser
from django.contrib.sites.models import Site
from django.contrib.sites.shortcuts import get_current_site
from django.template import Context, Engine, engines
from django.template.loader import render_to_string
from django.template.loader_tags import BlockNode, ExtendsNode
from django.test import RequestFactory, override_settings
from django.utils import translation

from demo import urls as demo_urls
from mvp.config import MVP_CONFIG
from tests.conftest import urlconf_of
from tests.factories import CategoryFactory, ProductFactory

MVP_TEMPLATES = Path(apps.get_app_config("mvp").path) / "templates"
DEMO_TEMPLATES = Path(apps.get_app_config("demo").path) / "templates"


@pytest.fixture(autouse=True)
def _site_cache_restored():
    """Tests here rename the current site; drop the cached row afterwards."""
    yield
    Site.objects.clear_cache()


@pytest.fixture
def package_only_engine():
    configured = engines["django"].engine
    return Engine(
        dirs=[str(MVP_TEMPLATES)],
        app_dirs=False,
        libraries=configured.libraries,
        builtins=configured.builtins,
    )


class TestDefaultBaseTemplate:
    def test_it_forwards_to_the_packaged_shell(self, package_only_engine):
        template = package_only_engine.get_template("base.html")

        extends = [n for n in template.nodelist if isinstance(n, ExtendsNode)]

        assert len(extends) == 1
        assert extends[0].parent_name.var == "mvp/base.html"

    def test_it_defines_nothing_of_its_own(self, package_only_engine):
        template = package_only_engine.get_template("base.html")
        extends = next(n for n in template.nodelist if isinstance(n, ExtendsNode))

        assert list(extends.blocks) == []
        assert extends.nodelist.get_nodes_by_type(BlockNode) == []

    def test_the_packaged_page_chain_resolves_without_a_project_template(
        self, package_only_engine
    ):
        for name in (
            "page_view.html",
            "list_view.html",
            "detail_view.html",
            "form_view.html",
            "delete_view.html",
        ):
            template = package_only_engine.get_template(name)
            extends = next(n for n in template.nodelist if isinstance(n, ExtendsNode))
            # page_view.html extends a variable with "base.html" as its default.
            parent = extends.parent_name.resolve(Context(), ignore_failures=True)

            assert package_only_engine.get_template(parent)


class TestShowCodeTemplate:
    def test_the_package_ships_the_template_the_tag_renders(self, package_only_engine):
        assert (
            package_only_engine.get_template("cotton/mvp/documentation.html")
            is not None
        )


def _template_files():
    """Every .html template this repository owns, packaged and demo alike."""
    return [
        path
        for root in (MVP_TEMPLATES, DEMO_TEMPLATES)
        for path in sorted(root.rglob("*.html"))
    ]


def multiline_brace_comments(source):
    """Line numbers of every ``{# ... #}`` in ``source`` that spans a newline.

    An unterminated ``{#`` counts too: it swallows the rest of the file the
    same way, and there is no reading of it that is correct.
    """
    found = []
    for match in re.finditer(r"\{#", source):
        start = match.start()
        end = source.find("#}", start)
        comment = source[start:] if end == -1 else source[start : end + 2]
        if "\n" in comment:
            found.append(source.count("\n", 0, start) + 1)
    return found


class TestTemplateComments:
    def test_no_template_has_a_multiline_brace_comment(self):
        """A multi-line ``{# #}`` is not a comment: the lexer renders it as text."""
        templates = _template_files()
        assert templates, "no templates found, so the scan checks nothing"
        offenders = []
        for path in templates:
            lines = multiline_brace_comments(path.read_text(encoding="utf-8"))
            if lines:
                offenders.append(f"{path}: lines {lines}")

        assert not offenders, (
            "These templates have a {# ... #} comment spanning lines, which renders "
            "as visible text. Use {% comment %} ... {% endcomment %} instead:\n"
            + "\n".join(offenders)
        )

    def test_the_scanner_finds_a_multiline_comment_and_ignores_a_single_line_one(self):
        assert multiline_brace_comments("A{# one\ntwo #}B") == [1]
        assert multiline_brace_comments("A{# one #}B\n{# two #}") == []
        assert multiline_brace_comments("x\n{# never closed\nat all") == [2]


BASE_HEAD_FIXTURE = Path(__file__).parent / "fixtures" / "base_head_off.html"


def render_shell_head(script_name=""):
    """Render the ``<head>`` of a shell page for a fixed anonymous request."""
    request = RequestFactory().get("/", HTTP_HOST="testserver", SCRIPT_NAME=script_name)
    request.user = AnonymousUser()
    request.site = get_current_site(request)
    page = render_to_string("mvp/base.html", request=request)
    return page[page.index("<head>") : page.index("</head>") + len("</head>")]


@pytest.mark.django_db
class TestShellHeadWithPwaOff:
    def test_head_carries_no_install_tags(self):
        head = render_shell_head()
        soup = BeautifulSoup(head, "html.parser")

        assert soup.find("link", rel="manifest") is None
        assert soup.find("meta", attrs={"name": "theme-color"}) is None
        assert soup.find("link", rel="apple-touch-icon") is None
        assert "serviceWorker" not in head


def head_soup():
    return BeautifulSoup(render_shell_head(), "html.parser")


@pytest.mark.django_db
class TestIconStylesheet:
    def stylesheets(self):
        return [link["href"] for link in head_soup().find_all("link", rel="stylesheet")]

    @pytest.mark.parametrize(
        ("value", "href"),
        [
            ("https://icons.example/set.css", "https://icons.example/set.css"),
            ("/assets/set.css", "/assets/set.css"),
            ("vendor/set.css", "/static/vendor/set.css"),
        ],
    )
    def test_the_setting_replaces_the_default(self, monkeypatch, value, href):
        from mvp.config import MVP_CONFIG

        monkeypatch.setitem(MVP_CONFIG, "icon_stylesheet", value)

        assert self.stylesheets() == [
            href,
            "/static/mvp_layout/layout.css",
            "/static/css/django-mvp.css",
        ]

    def test_none_links_no_icon_stylesheet(self, monkeypatch):
        from mvp.config import MVP_CONFIG

        monkeypatch.setitem(MVP_CONFIG, "icon_stylesheet", None)

        assert self.stylesheets() == [
            "/static/mvp_layout/layout.css",
            "/static/css/django-mvp.css",
        ]


@pytest.mark.django_db
@pytest.mark.usefixtures("pwa_enabled")
class TestShellHeadWithPwaOn:
    @pytest.fixture(autouse=True)
    def urls_mounted(self, settings):
        settings.ROOT_URLCONF = "demo.urls"

    def test_it_links_the_manifest(self):
        link = head_soup().find("link", rel="manifest")

        assert link["href"] == "/manifest.webmanifest"

    def test_it_links_the_apple_touch_icon(self):
        link = head_soup().find("link", rel="apple-touch-icon")

        assert link["href"] == "/static/brand/pwa/apple-touch-icon.png"

    def test_the_apple_title_carries_the_short_name(self, monkeypatch):
        from mvp.config import MVP_CONFIG

        monkeypatch.setitem(MVP_CONFIG, "short_name", "Shop")
        monkeypatch.setitem(MVP_CONFIG, "site_name", "The Corner Shop")

        meta = head_soup().find("meta", attrs={"name": "apple-mobile-web-app-title"})

        assert meta["content"] == "Shop"

    def test_it_registers_the_worker_by_its_reversed_url(self):
        soup = head_soup()

        data = soup.find("script", id="mvp-pwa-worker-url")
        registration = [
            script.string
            for script in soup.find_all("script")
            if script.string and "serviceWorker.register" in script.string
        ]

        assert json.loads(data.string) == "/sw.js"
        assert len(registration) == 1

    def test_it_registers_the_worker_with_the_site_root_as_its_scope(self):
        data = head_soup().find("script", id="mvp-pwa-worker-scope")

        assert json.loads(data.string) == "/"
        assert "{scope:" in "".join(
            script.string for script in head_soup().find_all("script") if script.string
        ).replace(" ", "")

    def test_the_scope_follows_the_script_prefix(self):
        from django.urls import set_script_prefix

        set_script_prefix("/app/")
        try:
            head = render_shell_head(script_name="/app")
        finally:
            set_script_prefix("/")
        soup = BeautifulSoup(head, "html.parser")

        assert (
            json.loads(soup.find("script", id="mvp-pwa-worker-scope").string) == "/app/"
        )
        assert json.loads(soup.find("script", id="mvp-pwa-worker-url").string) == (
            "/app/sw.js"
        )

    def test_the_apple_title_is_the_site_name_without_a_configured_name(self):
        meta = head_soup().find("meta", attrs={"name": "apple-mobile-web-app-title"})

        assert meta["content"] == "example.com"

    def test_the_apple_title_is_the_configured_site_name_without_a_short_name(
        self, monkeypatch
    ):
        from mvp.config import MVP_CONFIG

        monkeypatch.setitem(MVP_CONFIG, "site_name", "The Corner Shop")

        meta = head_soup().find("meta", attrs={"name": "apple-mobile-web-app-title"})

        assert meta["content"] == "The Corner Shop"

    def test_the_apple_title_is_the_host_when_the_site_has_no_name(self):
        Site.objects.filter(pk=settings.SITE_ID).update(name="")
        Site.objects.clear_cache()

        meta = head_soup().find("meta", attrs={"name": "apple-mobile-web-app-title"})

        assert meta["content"] == "testserver"

    def test_it_sets_the_configured_theme_colour(self):
        meta = head_soup().find("meta", attrs={"name": "theme-color"})

        assert meta["content"] == "#123456"

    def test_a_hostile_name_stays_escaped(self):
        name = 'A "b" </script><img src=x onerror=alert(1)>'
        Site.objects.filter(pk=settings.SITE_ID).update(name=name)
        head = render_shell_head()
        soup = BeautifulSoup(head, "html.parser")

        title = soup.find("meta", attrs={"name": "apple-mobile-web-app-title"})

        assert title["content"] == name
        assert "<img src=x" not in head

    def test_it_adds_no_url_to_another_host(self):
        on = head_soup()
        off = BeautifulSoup(
            BASE_HEAD_FIXTURE.read_text(encoding="utf-8"), "html.parser"
        )

        def urls(soup):
            tags = soup.find_all(["link", "script"])
            return {t.get("href") or t.get("src") for t in tags} - {None}

        assert all(url.startswith("/") for url in urls(on) - urls(off))


@pytest.mark.django_db
@pytest.mark.usefixtures("pwa_enabled")
class TestShellHeadWithoutMvpUrls:
    @pytest.fixture(autouse=True)
    def urls_unmounted(self, settings):
        settings.ROOT_URLCONF = urlconf_of(
            *[
                pattern
                for pattern in demo_urls.urlpatterns
                if getattr(getattr(pattern, "urlconf_name", None), "__name__", None)
                != "mvp.urls"
            ]
        )

    def test_the_page_renders_without_a_manifest_or_registration(self):
        head = render_shell_head()
        soup = BeautifulSoup(head, "html.parser")

        assert soup.find("link", rel="manifest") is None
        assert "serviceWorker" not in head


@pytest.mark.django_db
@pytest.mark.usefixtures("pwa_enabled")
class TestShellHeadWithConfiguredValues:
    @pytest.fixture(autouse=True)
    def urls_mounted(self, settings):
        settings.ROOT_URLCONF = "demo.urls"

    def test_a_project_head_template_replaces_the_packaged_one(self, settings):
        project_templates = Path(__file__).parent / "fixtures" / "override_templates"
        engine = settings.TEMPLATES[0]
        settings.TEMPLATES = [
            {**engine, "DIRS": [str(project_templates), *engine.get("DIRS", [])]}
        ]

        soup = head_soup()

        assert soup.find("meta", attrs={"name": "project-head"})["content"] == "mine"
        assert soup.find("link", rel="manifest") is None


@pytest.mark.django_db
class TestShellTitle:
    def title(self):
        return " ".join(
            BeautifulSoup(render_shell_head(), "html.parser").title.text.split()
        )

    def test_the_suffix_is_the_site_name_by_default(self):
        assert self.title() == "| example.com"

    def test_the_suffix_is_the_configured_site_name(self, monkeypatch):
        from mvp.config import MVP_CONFIG

        monkeypatch.setitem(MVP_CONFIG, "site_name", "The Corner Shop")

        assert self.title() == "| The Corner Shop"


def render_shell(source, context=None):
    """Render a template string as a shell page for a fixed anonymous request."""
    request = RequestFactory().get("/", HTTP_HOST="testserver")
    request.user = AnonymousUser()
    request.site = get_current_site(request)
    return engines["django"].from_string(source).render(context or {}, request)


@pytest.mark.django_db
class TestShellDockBlock:
    def test_the_shell_draws_no_dock_by_default(self):
        page = render_shell('{% extends "mvp/base.html" %}')

        assert 'class="dock' not in page
        assert "mvp-dock-only" not in page

    def test_a_page_that_fills_the_block_gets_its_content(self):
        page = render_shell(
            '{% extends "mvp/base.html" %}'
            '{% block app.dock %}<nav id="own-dock"></nav>{% endblock %}'
        )

        assert '<nav id="own-dock"></nav>' in page


def render_component(markup, **context):
    """Render Cotton ``markup`` with ``context`` for a fixed anonymous request."""
    from django_cotton.compiler_regex import CottonCompiler

    request = RequestFactory().get("/", HTTP_HOST="testserver")
    request.user = AnonymousUser()
    request.site = get_current_site(request)
    template = engines["django"].from_string(CottonCompiler().process(markup))
    return BeautifulSoup(template.render(context, request), "html.parser")


def shell_soup(blocks=""):
    """Parse a page that extends the shell and fills the given blocks."""
    source = '{% extends "mvp/base.html" %}' + blocks
    return BeautifulSoup(render_shell(source), "html.parser")


def fill(name, marker):
    """A block override that draws one marked element."""
    return (
        f"{{% block {name} %}}<span data-filled='{marker}'></span>"
        f"{{% endblock {name} %}}"
    )


@pytest.mark.django_db
class TestShellSidebarBlocks:
    def test_empty_blocks_draw_the_packaged_sidebar(self):
        sidebar = shell_soup().select_one("aside.mvp-sidebar")

        assert sidebar.select_one(".mvp-sidebar-header") is not None
        assert sidebar.select_one("ul.menu") is not None
        assert sidebar.select_one("[data-toggle-theme]") is not None

    def test_a_filled_header_replaces_the_packaged_one(self):
        sidebar = shell_soup(fill("app.sidebar.header", "header")).select_one(
            "aside.mvp-sidebar"
        )

        assert sidebar.select_one("[data-filled='header']") is not None
        assert sidebar.select_one(".mvp-sidebar-header") is None
        assert sidebar.select_one("ul.menu") is not None

    def test_a_filled_body_replaces_the_menu(self):
        sidebar = shell_soup(fill("app.sidebar.body", "body")).select_one(
            "aside.mvp-sidebar"
        )

        assert sidebar.select_one("[data-filled='body']") is not None
        assert sidebar.select_one("ul.menu") is None
        assert sidebar.select_one(".mvp-sidebar-header") is not None

    def test_a_filled_footer_replaces_the_packaged_one(self):
        sidebar = shell_soup(fill("app.sidebar.footer", "footer")).select_one(
            "aside.mvp-sidebar"
        )

        assert sidebar.select_one("[data-filled='footer']") is not None
        assert sidebar.select_one(".mvp-sidebar-footer") is None

    def test_the_regions_keep_their_order(self):
        blocks = "".join(
            fill(f"app.sidebar.{region}", region)
            for region in ("footer", "body", "header")
        )
        sidebar = shell_soup(blocks).select_one("aside.mvp-sidebar")

        drawn = [element["data-filled"] for element in sidebar.select("[data-filled]")]

        assert drawn == ["header", "body", "footer"]


@pytest.mark.django_db
class TestShellNavbarBlocks:
    def test_empty_blocks_draw_the_packaged_navbar(self):
        navbar = shell_soup().select_one(".mvp-header .navbar")

        assert navbar.select_one(".navbar-start .mvp-navbar-brand") is not None
        assert navbar.select_one(".navbar-center") is None
        assert (
            navbar.select_one(".navbar-end .mvp-header-actions [data-toggle-theme]")
            is not None
        )

    def test_a_filled_start_replaces_the_toggle_and_site_icon(self):
        start = shell_soup(fill("app.navbar.start", "start")).select_one(
            ".mvp-header .navbar-start"
        )

        assert start.select_one("[data-filled='start']") is not None
        assert start.select_one(".mvp-navbar-brand") is None

    def test_a_filled_center_sits_between_start_and_end(self):
        navbar = shell_soup(fill("app.navbar.center", "center")).select_one(
            ".mvp-header .navbar"
        )

        regions = [
            next(name for name in child["class"] if name.startswith("navbar-"))
            for child in navbar.find_all(recursive=False)
        ]

        assert regions == ["navbar-start", "navbar-center", "navbar-end"]
        assert navbar.select_one(".navbar-center [data-filled='center']") is not None

    def test_a_filled_end_is_drawn_before_the_configured_widgets(self):
        end = shell_soup(fill("app.navbar.end", "end")).select_one(
            ".mvp-header .navbar-end"
        )

        filled = end.select_one("[data-filled='end']")

        assert filled is not None
        assert filled.find_next(attrs={"data-toggle-theme": True}) is not None
        assert filled.find_previous(id="mvp-htmx-indicator") is not None

    def test_a_filled_navbar_replaces_the_row_and_keeps_the_tray(self):
        header = shell_soup(
            fill("app.navbar", "navbar") + fill("app.header.tray", "tray")
        ).select_one(".mvp-header")

        assert header.select_one(".navbar") is None
        drawn = [element["data-filled"] for element in header.select("[data-filled]")]
        assert drawn == ["navbar", "tray"]

    def test_a_filled_below_block_runs_the_header_width_under_the_navbar(self):
        header = shell_soup(fill("app.header.below", "below")).select_one(
            ".mvp-header"
        )

        filled = header.select_one("[data-filled='below']")

        assert filled is not None
        assert filled.find_previous(class_="navbar") is not None
        assert header.select_one(".mvp-header-tray") is None

    def test_an_empty_below_block_leaves_the_header_as_it_was(self):
        header = shell_soup().select_one(".mvp-header")

        assert header.select_one("[data-filled]") is None

    def test_the_header_draws_a_navbar_when_called_with_nothing_inside(self):
        soup = render_component("<c-app.header />")

        assert soup.select_one(".navbar") is not None


#: The trail an MVP view puts in the page context.
VIEW_TRAIL = {"breadcrumbs": [{"text": "From the view"}]}

#: A template's own trail: the block holds the steps and nothing around them.
TEMPLATE_TRAIL = (
    "{% block app.breadcrumbs %}<li data-filled='trail'></li>"
    "{% endblock app.breadcrumbs %}"
)


def trail_soup(blocks="", **context):
    """Parse a shell page rendered with ``context``, as a view would supply it."""
    request = RequestFactory().get("/", HTTP_HOST="testserver")
    request.user = AnonymousUser()
    request.site = get_current_site(request)
    source = '{% extends "mvp/base.html" %}' + blocks
    page = engines["django"].from_string(source).render(context, request)
    return BeautifulSoup(page, "html.parser")


@pytest.mark.django_db
class TestShellBreadcrumbsBlock:
    def test_an_empty_block_and_no_view_trail_draw_no_landmark(self):
        assert trail_soup().select_one("nav.mvp-crumbs") is None

    def test_an_empty_block_draws_the_trail_the_view_declared(self):
        trail = trail_soup(page=VIEW_TRAIL).select_one(".mvp-header nav.mvp-crumbs")

        steps = trail.select("li[data-mvp-crumb]")

        assert [step.get_text(strip=True) for step in steps] == ["From the view"]

    def test_a_filled_block_is_drawn_as_the_steps_of_the_trail(self):
        trail = trail_soup(TEMPLATE_TRAIL).select_one(".mvp-header nav.mvp-crumbs")

        assert trail.select_one("ol > li[data-filled='trail']") is not None

    def test_a_filled_block_keeps_the_toggle_and_site_icon(self):
        start = trail_soup(TEMPLATE_TRAIL).select_one(".mvp-header .navbar-start")

        assert start.select_one(".mvp-navbar-brand") is not None
        assert start.select_one("nav.mvp-crumbs") is not None

    def test_a_filled_block_replaces_the_trail_the_view_declared(self):
        soup = trail_soup(TEMPLATE_TRAIL, page=VIEW_TRAIL)

        steps = soup.select("nav.mvp-crumbs ol > li:not([data-mvp-crumbs-fold])")

        assert len(soup.select("nav.mvp-crumbs")) == 1
        assert [step.get("data-filled") for step in steps] == ["trail"]

    def test_a_page_variable_named_like_the_slot_is_not_drawn(self):
        navbar = render_component("<c-app.navbar />", breadcrumbs="leaked-trail")

        assert "leaked-trail" not in navbar.get_text()
        assert navbar.select_one("nav.mvp-crumbs") is None


@pytest.mark.django_db
class TestRegionSlotsIgnoreThePageContext:
    """A page variable that shares a slot's name is not drawn as that region."""

    def test_the_navbar_draws_no_page_variable(self):
        leak = {name: f"leaked-{name}" for name in ("start", "center", "end")}

        navbar = render_component("<c-app.navbar />", **leak)

        assert "leaked-" not in navbar.get_text()
        assert navbar.select_one(".mvp-navbar-brand") is not None

    def test_the_sidebar_draws_no_page_variable(self):
        leak = {name: f"leaked-{name}" for name in ("header", "body", "footer")}

        sidebar = render_component("<c-app.sidebar />", **leak)

        assert "leaked-" not in sidebar.get_text()
        assert sidebar.select_one(".mvp-sidebar-header") is not None


@pytest.mark.django_db
class TestShellMessagesBlock:
    def test_a_filled_block_is_drawn_inside_main(self):
        soup = shell_soup(fill("app.messages", "messages"))

        assert soup.select_one("main [data-filled='messages']") is not None


@pytest.mark.django_db
class TestComponentOverridePath:
    @pytest.fixture(autouse=True)
    def override_templates_first(self, settings):
        project_templates = Path(__file__).parent / "fixtures" / "override_templates"
        engine = settings.TEMPLATES[0]
        settings.TEMPLATES = [
            {**engine, "DIRS": [str(project_templates), *engine.get("DIRS", [])]}
        ]

    def test_an_override_at_the_packaged_path_replaces_the_packaged_component(self):
        soup = BeautifulSoup(
            render_shell('{% extends "mvp/base.html" %}'), "html.parser"
        )

        assert soup.find(attrs={"data-footer-override": "prefixed"}) is not None


def _controls(html):
    """Every control on a page, keyed by what makes it work rather than its wording."""
    soup = BeautifulSoup(html, "html.parser")
    keys = ("href", "name", "id", "form", "type", "action", "method", "for", "role")
    return sorted(
        (el.name, *(str(el.get(key, "")) for key in keys))
        for el in soup.find_all(
            [
                "a",
                "button",
                "input",
                "select",
                "textarea",
                "form",
                "nav",
                "dialog",
                "label",
            ]
        )
    )


@pytest.fixture
def seeded_pages(db):
    category = CategoryFactory()
    product = ProductFactory(category=category)
    ProductFactory.create_batch(6, category=category)
    return {
        "list": "/playground/list/?set-paginate_by=3&page=2&o=name_desc",
        "detail": f"/products/{product.pk}/",
        "form": f"/products/{product.pk}/edit/",
        "dashboard": "/",
        "error": "/errors/404/",
    }


class TestPackagedPagesUnderCottonIsolation:
    """A project can switch Cotton's context isolation on without losing any control.

    With ``COTTON_ISOLATE_BY_DEFAULT`` on, a component sees only what its caller
    passes and what the context processors supply. A packaged component that
    reads the filter form, the ordering or the page title from the view instead
    of being handed it draws without that control, so each packaged page must
    draw the same controls with isolation on as with it off.
    """

    @pytest.mark.parametrize("page", ["list", "detail", "form", "dashboard", "error"])
    def test_the_page_draws_the_same_controls(self, client, user, seeded_pages, page):
        client.force_login(user)
        url = seeded_pages[page]
        with override_settings(COTTON_ISOLATE_BY_DEFAULT=False):
            leaky = client.get(url)
        with override_settings(COTTON_ISOLATE_BY_DEFAULT=True):
            isolated = client.get(url)

        assert leaky.status_code == isolated.status_code
        assert _controls(isolated.content.decode()) == _controls(leaky.content.decode())


PANEL = '<c-mvp.page.side label="On this page" id="toc">links</c-mvp.page.side>'


def page_view_region(side=None, title=None):
    """The content region ``page_view.html`` draws, with a body of ``#body``.

    ``side`` fills ``page.side`` with the given markup, and ``title`` replaces
    the whole ``page.title`` block; ``None`` leaves each block alone.
    """
    from django_cotton.compiler_regex import CottonCompiler

    blocks = '{% block page.content %}<p id="body">hi</p>{% endblock %}'
    if side is not None:
        blocks += "{% block page.side %}" + side + "{% endblock %}"
    if title is not None:
        blocks += "{% block page.title %}" + title + "{% endblock %}"
    source = CottonCompiler().process('{% extends "page_view.html" %}' + blocks)
    page = {"title": "A title", "title_args": {"title": "A title"}}
    soup = BeautifulSoup(render_shell(source, {"page": page}), "html.parser")
    return soup.select_one("main .container > div")


@pytest.mark.django_db
class TestPageViewSideBlock:
    def test_a_page_without_a_side_panel_draws_the_title_then_the_content(self):
        region = page_view_region()

        assert [
            el.get("id") or el["class"][0] for el in region.find_all(recursive=False)
        ] == [
            "page-title",
            "body",
        ]

    def test_a_page_without_a_side_panel_draws_no_layout_drawer_or_button(self):
        region = page_view_region()

        assert region.select_one(".mvp-page-layout") is None
        assert region.select_one(".drawer") is None
        assert region.select_one(".mvp-page-side-toggle") is None

    def test_a_block_holding_only_whitespace_counts_as_empty(self):
        region = page_view_region(side="  \n\t  ")

        assert region.select_one(".mvp-page-layout") is None
        assert [
            el.get("id") or el["class"][0] for el in region.find_all(recursive=False)
        ] == [
            "page-title",
            "body",
        ]

    def test_a_page_filling_the_block_draws_the_layout_with_its_panel(self):
        region = page_view_region(side=PANEL)

        layout = region.select_one(".mvp-page-layout")
        assert layout.select_one(".mvp-page-header .page-title") is not None
        assert layout.select_one(".mvp-page-main #body") is not None
        assert layout.select_one("#toc") is not None

    def test_a_page_that_empties_the_title_still_lays_out_the_panel(self):
        region = page_view_region(side=PANEL, title="")

        layout = region.select_one(".mvp-page-layout")
        assert layout.select_one(".mvp-page-header") is None
        assert layout.select_one(".mvp-page-main #body") is not None
        assert layout.select_one("#toc") is not None


UNIQUE_TITLE_ARGUMENTS = {
    "page_title": "Unique title",
    "page_eyebrow": "Unique eyebrow",
    "page_lead": "Unique lead",
    "page_actions": [{"text": "Unique action", "href": "/unique-action/"}],
    "page_info": {"text": "Unique info"},
}

# ``form`` draws the title from its own copy of the title blocks, and ``delete``
# extends ``form_view.html``, so ``form`` stands for both. ``detail`` adds its own
# actions, and ``list`` draws the title through its own block.
TITLE_PAGE_KINDS = ["page", "form", "detail", "list"]


@pytest.fixture
def render_title_page(rf, superuser, product):
    """Render one page of the given kind from a view with ``attrs`` set."""

    def render(kind, **attrs):
        from demo.forms import ProductForm
        from demo.models import Product
        from mvp.views import (
            MVPCreateView,
            MVPDeleteView,
            MVPDetailView,
            MVPListView,
            MVPTemplateView,
        )

        url_kwargs = {}
        if kind == "page":
            base, setup = MVPTemplateView, {"template_name": "page_view.html"}
        elif kind == "form":
            base, setup = MVPCreateView, {"model": Product, "form_class": ProductForm}
        elif kind == "detail":
            base, setup = (
                MVPDetailView,
                {
                    "model": Product,
                    "show_update_action": True,
                    "show_delete_action": True,
                },
            )
            url_kwargs = {"pk": product.pk}
        elif kind == "delete":
            base, setup = MVPDeleteView, {"model": Product}
            url_kwargs = {"pk": product.pk}
        else:
            base, setup = (
                MVPListView,
                {
                    "model": Product,
                    "list_item_template": "cards/product_card.html",
                    "show_create_action": True,
                },
            )
        if "page_title" in attrs:
            # Detail and delete pages title themselves from their object.
            attrs["get_page_title"] = lambda self: attrs["page_title"]
        view_class = type("TitleTestView", (base,), {**setup, **attrs})
        request = rf.get("/")
        request.user = superuser
        response = view_class.as_view()(request, **url_kwargs)
        response.render()
        return BeautifulSoup(response.content.decode(), "html.parser")

    return render


def _title_area(soup):
    """The element a page draws its title in: the one holding the ``<h1>``."""
    heading = soup.select_one("main h1")
    return heading.find_parent(class_="page-title")


@pytest.mark.django_db
class TestPageTitleArgumentsOnEveryPage:
    @pytest.mark.parametrize("kind", TITLE_PAGE_KINDS)
    def test_the_title_draws_every_argument_the_view_sets(
        self, render_title_page, kind
    ):
        soup = render_title_page(kind, **UNIQUE_TITLE_ARGUMENTS)

        title = _title_area(soup)
        assert [h1.get_text(strip=True) for h1 in title.find_all("h1")] == [
            "Unique title"
        ]
        assert title.select_one(".mvp-page-eyebrow").get_text(strip=True) == (
            "Unique eyebrow"
        )
        assert title.select_one(".mvp-page-lead").get_text(strip=True) == "Unique lead"
        assert "Unique info" in title.find("dialog").get_text()

    @pytest.mark.parametrize("kind", ["page", "form", "detail"])
    def test_the_actions_are_drawn_in_the_title_on_pages_without_a_toolbar(
        self, render_title_page, kind
    ):
        soup = render_title_page(kind, **UNIQUE_TITLE_ARGUMENTS)

        actions = soup.select('a[href="/unique-action/"]')
        assert len(actions) == 1
        assert actions[0].find_parent(class_="page-title") is not None

    @pytest.mark.parametrize("kind", ["list"])
    def test_the_actions_are_in_the_title_before_add_and_not_in_the_toolbar(
        self, render_title_page, kind
    ):
        soup = render_title_page(kind, **UNIQUE_TITLE_ARGUMENTS)

        title = _title_area(soup)
        links = [a["href"] for a in title.find_all("a", href=True)]
        assert links.count("/unique-action/") == 1
        assert links.index("/unique-action/") < links.index("/products/create/")
        toolbar = soup.select_one(".mvp-list-toolbar")
        assert toolbar.find("a", href="/unique-action/") is None
        assert toolbar.find("a", href="/products/create/") is None

    @pytest.mark.parametrize("kind", TITLE_PAGE_KINDS)
    def test_overriding_the_group_changes_what_the_page_draws(
        self, render_title_page, kind
    ):
        def get_page_title_args(self):
            return {
                "title": "Computed title",
                "lead": "Computed lead",
                "info": {"text": "Computed info"},
            }

        soup = render_title_page(
            kind,
            page_title="Ignored title",
            page_lead="Ignored lead",
            page_info={"text": "Ignored info"},
            get_page_title_args=get_page_title_args,
        )

        title = _title_area(soup)
        assert [h1.get_text(strip=True) for h1 in title.find_all("h1")] == [
            "Computed title"
        ]
        assert title.select_one(".mvp-page-lead").get_text(strip=True) == (
            "Computed lead"
        )
        assert "Computed info" in title.find("dialog").get_text()
        assert "Ignored" not in title.get_text()

    def test_a_detail_pages_actions_are_drawn_with_edit_and_delete(
        self, render_title_page, product
    ):
        soup = render_title_page("detail", **UNIQUE_TITLE_ARGUMENTS)

        links = [a["href"] for a in _title_area(soup).find_all("a", href=True)]
        assert links == [
            "/unique-action/",
            f"/products/{product.pk}/edit/",
            f"/products/{product.pk}/delete/",
        ]

    @pytest.mark.parametrize("kind", TITLE_PAGE_KINDS)
    def test_a_view_setting_nothing_new_draws_one_heading_and_no_eyebrow_or_actions(
        self, render_title_page, kind
    ):
        soup = render_title_page(kind, page_title="Unique title")

        title = _title_area(soup)
        assert len(title.find_all("h1")) == 1
        assert title.select_one(".mvp-page-eyebrow") is None
        assert title.select_one(".mvp-page-lead") is None
        assert title.find("dialog") is None
        links = [a["href"] for a in title.find_all("a", href=True)]
        assert "/unique-action/" not in links
        if kind not in {"detail", "list"}:
            assert links == []
        assert title.find("button") is None
        empty = [
            element
            for element in title.find_all(["div", "p"])
            if not element.get_text(strip=True) and not element.find(True)
        ]
        assert empty == []


TITLE_BASES = {
    "page": "page_view.html",
    "form": "form_view.html",
    "detail": "detail_view.html",
    "delete": "delete_view.html",
    "list": "list_view.html",
}
TITLE_LAYOUT_NAMES = ["default", "inline", "centred", "compact"]
TITLE_WRAPPER = "main .page-title"
OWN_TRIGGER = '<button id="own-trigger" type="button"></button>'
OWN_ACTION = '<a id="own-action" href="/own-action/">Own action</a>'
# What a template puts in a block, and where the element it draws is found.
BLOCK_FILLS = {
    "eyebrow": ("Block eyebrow", ".mvp-page-eyebrow"),
    "heading": ("Block heading", "h1"),
    "lead": ("Block lead", ".mvp-page-lead"),
    "info": (OWN_TRIGGER, "#own-trigger"),
    "actions": (OWN_ACTION, "#own-action"),
}
# What the view set for each block's argument, and the text the block replaces.
VIEW_VALUES = {
    "eyebrow": "Unique eyebrow",
    "heading": "Unique title",
    "lead": "Unique lead",
    "info": "Unique info",
    "actions": "Unique action",
}
BLOCK_SELECTORS = {
    "eyebrow": ".mvp-page-eyebrow",
    "heading": "h1",
    "lead": ".mvp-page-lead",
    "info": "dialog",
}


@pytest.fixture
def render_filled_page(render_title_page, project_components):
    """Render a page whose template fills the named title blocks.

    ``fills`` maps a block (``eyebrow``, ``heading``, ``lead``, ``info``,
    ``actions`` or ``title``) to what the template puts in it, and the view
    sets every argument.
    """

    def render(kind, fills, **attrs):
        return render_title_page(
            kind,
            template_name="title_blocks.html",
            extra_context={"title_base": TITLE_BASES[kind], "title_fills": fills},
            **{**UNIQUE_TITLE_ARGUMENTS, **attrs},
        )

    return render


def title_area(soup):
    """The title's wrapper: found by its class, so a page with no ``<h1>`` has one."""
    return soup.select_one(TITLE_WRAPPER)


def toolbar_actions(kind):
    """Whether a page of this kind draws its actions in a toolbar, not in the title."""
    return kind == "list"


@pytest.mark.django_db
class TestPageTitleBlocks:
    @staticmethod
    def attrs(layout):
        return {"page_title_layout": layout} if layout else {}

    @staticmethod
    def assert_block_replaces_its_argument(soup, kind, block, replacement, selector):
        page = soup.select_one("main")
        title = title_area(soup)
        # The actions of a list page are in its toolbar, not the title.
        drawn_in = page if block == "actions" and toolbar_actions(kind) else title
        drawn = drawn_in.select(selector)
        assert len(drawn) == 1, block
        if block in ("eyebrow", "heading", "lead"):
            # The info dialog is titled from the view's title, so read the element.
            assert drawn[0].get_text(strip=True) == replacement
        else:
            assert VIEW_VALUES[block] not in drawn_in.get_text()

    @pytest.mark.parametrize(
        ("kind", "layout"),
        [(kind, None) for kind in TITLE_PAGE_KINDS]
        + [("page", name) for name in TITLE_LAYOUT_NAMES if name != "default"],
    )
    def test_every_block_replaces_its_argument(self, render_filled_page, kind, layout):
        fills = {block: markup for block, (markup, _) in BLOCK_FILLS.items()}

        soup = render_filled_page(kind, fills, **self.attrs(layout))

        for block, (replacement, selector) in BLOCK_FILLS.items():
            self.assert_block_replaces_its_argument(
                soup, kind, block, replacement, selector
            )

    @pytest.mark.parametrize("block", BLOCK_FILLS)
    def test_a_block_replaces_its_argument_alone(self, render_filled_page, block):
        replacement, selector = BLOCK_FILLS[block]

        soup = render_filled_page("page", {block: replacement})

        self.assert_block_replaces_its_argument(
            soup, "page", block, replacement, selector
        )
        title = title_area(soup)
        for other in set(BLOCK_SELECTORS) - {block}:
            assert (
                VIEW_VALUES[other]
                in title.select_one(BLOCK_SELECTORS[other]).get_text()
            ), other
        if block != "actions":
            assert len(soup.select_one("main").select('a[href="/unique-action/"]')) == 1

    @pytest.mark.parametrize("kind", ["page", "form", "list"])
    @pytest.mark.parametrize("block", ["eyebrow", "heading", "lead", "info"])
    def test_a_block_filled_with_nothing_removes_its_argument(
        self, render_filled_page, kind, block
    ):
        soup = render_filled_page(kind, {block: ""})

        title = title_area(soup)
        assert title.select(BLOCK_SELECTORS[block]) == []
        for other in set(BLOCK_SELECTORS) - {block, "heading"}:
            assert title.select(BLOCK_SELECTORS[other]) != [], other
        empty = [
            element
            for element in title.find_all(["div", "p"])
            if not element.get_text(strip=True) and not element.find(True)
        ]
        assert empty == []

    @pytest.mark.parametrize("kind", ["page", "form", "detail"])
    def test_the_actions_block_filled_with_nothing_draws_no_actions_in_the_title(
        self, render_filled_page, kind
    ):
        soup = render_filled_page(kind, {"actions": ""})

        title = title_area(soup)
        assert title.find("a") is None
        assert title.select_one("h1") is not None

    @pytest.mark.parametrize("kind", ["list"])
    def test_the_actions_block_filled_with_nothing_empties_the_toolbars_actions(
        self, render_filled_page, kind
    ):
        soup = render_filled_page(kind, {"actions": ""})

        links = [a["href"] for a in soup.select_one("main").find_all("a", href=True)]
        assert "/unique-action/" not in links
        assert "/products/create/" not in links
        assert title_area(soup).select_one("h1") is not None

    @pytest.mark.parametrize("kind", ["page", "form", "list"])
    def test_an_emptied_heading_keeps_the_info_trigger(self, render_filled_page, kind):
        soup = render_filled_page(kind, {"heading": ""})

        title = title_area(soup)
        assert title.find("h1") is None
        assert "Unique info" in title.find("dialog").get_text()
        assert title.find("button") is not None

    @pytest.mark.parametrize("kind", ["page", "form", "list"])
    def test_overriding_the_title_block_replaces_the_whole_area(
        self, render_filled_page, kind
    ):
        own = '<div id="own-title">Own title</div>'
        soup = render_filled_page(kind, {"title": own})

        page = soup.select_one("main")
        assert len(page.select("#own-title")) == 1
        assert page.select(TITLE_WRAPPER.removeprefix("main ")) == []
        assert page.find("h1") is None
        for value in ("Unique eyebrow", "Unique lead", "Unique info", "Unique title"):
            assert value not in page.get_text()


def normalised(element):
    """An element's markup with its whitespace collapsed."""
    return re.sub(r"\s+", " ", str(element)).replace("> <", "><").strip()


DIRECT_ARGUMENTS = (
    'title="Unique title" eyebrow="Unique eyebrow" lead="Unique lead" '
    ':info="info"'
)
DIRECT_INFO = {"text": "Unique info"}
DIRECT_ACTION = (
    '<c-slot name="actions"><c-button size="sm" href="/unique-action/" '
    'text="Unique action" only /></c-slot>'
)


@pytest.mark.django_db
class TestPageTitleCalledDirectly:
    @pytest.mark.parametrize("layout", ["default", "compact"])
    def test_a_call_with_attributes_and_a_layout_draws_what_a_page_view_draws(
        self, render_title_page, layout
    ):
        page = render_title_page(
            "page", **UNIQUE_TITLE_ARGUMENTS, page_title_layout=layout
        )

        direct = render_component(
            f'<c-mvp.page.title layout="{layout}" {DIRECT_ARGUMENTS}>'
            f"{DIRECT_ACTION}</c-mvp.page.title>",
            info=DIRECT_INFO,
        )

        assert normalised(direct.select_one(".page-title")) == normalised(
            title_area(page)
        )

    def test_actions_given_as_a_list_of_dicts_draw_what_a_page_view_draws(
        self, render_title_page
    ):
        layout = "default"
        page = render_title_page(
            "page", **UNIQUE_TITLE_ARGUMENTS, page_title_layout=layout
        )

        direct = render_component(
            f'<c-mvp.page.title layout="{layout}" {DIRECT_ARGUMENTS} '
            ':actions="actions" />',
            actions=UNIQUE_TITLE_ARGUMENTS["page_actions"],
            info=DIRECT_INFO,
        )

        assert normalised(direct.select_one(".page-title")) == normalised(
            title_area(page)
        )

    def test_a_call_with_inline_actions_and_no_layout_draws_the_inline_layout(self):
        inline_actions = render_component(
            f"<c-mvp.page.title inline_actions {DIRECT_ARGUMENTS}>"
            f"{DIRECT_ACTION}</c-mvp.page.title>",
            info=DIRECT_INFO,
        )
        named = render_component(
            f'<c-mvp.page.title layout="inline" {DIRECT_ARGUMENTS}>'
            f"{DIRECT_ACTION}</c-mvp.page.title>",
            info=DIRECT_INFO,
        )
        default = render_component(
            f"<c-mvp.page.title {DIRECT_ARGUMENTS}>{DIRECT_ACTION}</c-mvp.page.title>",
            info=DIRECT_INFO,
        )

        assert normalised(inline_actions) == normalised(named)
        assert normalised(inline_actions) != normalised(default)


OWN_LAYOUT = "fixture_title_layout"
OWN_LAYOUT_SLOTS = ["eyebrow", "heading", "lead", "info", "actions"]


def own_layout_slot(soup, slot):
    """The element a project's title layout draws one slot in."""
    return soup.select_one(f'main [data-own-layout] [data-slot="{slot}"]')


@pytest.mark.django_db
@pytest.mark.usefixtures("project_components")
class TestProjectTitleLayout:
    @pytest.mark.parametrize("kind", TITLE_PAGE_KINDS)
    def test_the_setting_draws_every_pages_title_with_the_project_layout(
        self, render_title_page, monkeypatch, kind
    ):
        from mvp.config import MVP_CONFIG

        monkeypatch.setitem(MVP_CONFIG["page_title"], "layout", OWN_LAYOUT)

        soup = render_title_page(kind, **UNIQUE_TITLE_ARGUMENTS)

        assert len(soup.select("main [data-own-layout]")) == 1
        assert soup.select("main h1") == []
        assert own_layout_slot(soup, "eyebrow").get_text(strip=True) == (
            "Unique eyebrow"
        )
        assert own_layout_slot(soup, "heading").get_text(strip=True) == "Unique title"
        assert own_layout_slot(soup, "lead").get_text(strip=True) == "Unique lead"
        assert "Unique info" in own_layout_slot(soup, "info").find("dialog").get_text()

    @pytest.mark.parametrize("kind", ["page", "form", "detail"])
    def test_the_project_layout_receives_the_pages_actions(
        self, render_title_page, kind
    ):
        soup = render_title_page(
            kind, **UNIQUE_TITLE_ARGUMENTS, page_title_layout=OWN_LAYOUT
        )

        links = own_layout_slot(soup, "actions").select('a[href="/unique-action/"]')
        assert len(links) == 1

    def test_a_view_naming_the_layout_draws_its_own_title_with_it_and_no_other(
        self, render_title_page
    ):
        named = render_title_page(
            "page", **UNIQUE_TITLE_ARGUMENTS, page_title_layout=OWN_LAYOUT
        )
        unnamed = render_title_page("page", **UNIQUE_TITLE_ARGUMENTS)

        assert len(named.select("main [data-own-layout]")) == 1
        assert unnamed.select("main [data-own-layout]") == []
        assert unnamed.select_one("main h1").get_text(strip=True) == "Unique title"

    @pytest.mark.parametrize("block", BLOCK_FILLS)
    def test_a_filled_block_reaches_the_project_layout_in_place_of_the_view_value(
        self, render_filled_page, block
    ):
        replacement, selector = BLOCK_FILLS[block]

        soup = render_filled_page(
            "page", {block: replacement}, page_title_layout=OWN_LAYOUT
        )

        slot = own_layout_slot(soup, block)
        if block in ("info", "actions"):
            assert len(slot.select(selector)) == 1
        else:
            assert slot.get_text(strip=True) == replacement
        assert VIEW_VALUES[block] not in slot.get_text()
        for other in set(OWN_LAYOUT_SLOTS) - {block}:
            assert VIEW_VALUES[other] in own_layout_slot(soup, other).get_text(), other

    @pytest.mark.parametrize("block", ["eyebrow", "heading", "lead", "info", "actions"])
    def test_a_block_filled_with_nothing_leaves_the_project_layouts_slot_empty(
        self, render_filled_page, block
    ):
        soup = render_filled_page("page", {block: ""}, page_title_layout=OWN_LAYOUT)

        assert own_layout_slot(soup, block).get_text(strip=True) == ""


@pytest.mark.django_db
class TestPageLanguageDeclaration:
    """``<html>`` declares the active language and its writing direction."""

    @staticmethod
    def root(language):
        request = RequestFactory().get("/")
        request.user = AnonymousUser()
        with translation.override(language):
            html = render_to_string("mvp/base.html", request=request)
        return BeautifulSoup(html, "html.parser").html

    def test_a_german_page_is_declared_german(self):
        assert self.root("de")["lang"] == "de"

    def test_an_english_page_is_declared_english(self):
        assert self.root("en")["lang"] == "en"

    def test_a_left_to_right_language_sets_no_direction(self):
        assert self.root("de").get("dir") is None

    def test_a_right_to_left_language_sets_the_direction(self):
        root = self.root("ar")

        assert root["lang"] == "ar"
        assert root["dir"] == "rtl"


@pytest.mark.django_db
class TestShellLayoutView:
    """A page changes its layout code with ``layout_view``, and nothing else."""

    def root(self, source="", **context):
        """The ``c-layout`` root of a shell page rendered with ``context``."""
        request = RequestFactory().get("/", HTTP_HOST="testserver")
        request.user = AnonymousUser()
        request.site = get_current_site(request)
        page = (
            engines["django"]
            .from_string('{% extends "mvp/base.html" %}' + source)
            .render(context, request)
        )
        return BeautifulSoup(page, "html.parser").select_one("#mvp-app")

    def wrapper(self, **context):
        """The wrapper carrying the shell's breakpoint and collapse mode."""
        request = RequestFactory().get("/", HTTP_HOST="testserver")
        request.user = AnonymousUser()
        request.site = get_current_site(request)
        page = (
            engines["django"]
            .from_string('{% extends "mvp/base.html" %}')
            .render(context, request)
        )
        return BeautifulSoup(page, "html.parser").select_one("[data-mvp-breakpoint]")

    def test_a_page_keeps_the_project_layout_code_by_default(self):
        assert self.root()["data-mvpl-view"] == "lHh LpR lff"

    def test_a_page_whose_context_sets_layout_view_is_drawn_by_it(self):
        root = self.root(layout_view="hHh lpr fFf")

        assert root["data-mvpl-view"] == "hHh lpr fFf"

    def test_a_template_that_wraps_the_shell_in_with_is_drawn_by_it(self):
        html = render_to_string("tests/layout_view_override.html")
        root = BeautifulSoup(html, "html.parser").select_one("#mvp-app")

        assert root["data-mvpl-view"] == "hHh lpr fFf"

    def test_the_next_page_keeps_the_project_layout_code(self):
        render_to_string("tests/layout_view_override.html")

        assert self.root()["data-mvpl-view"] == "lHh LpR lff"

    def test_a_breakpoint_in_the_context_is_ignored(self):
        before = self.wrapper()["data-mvp-breakpoint"]

        assert self.wrapper(breakpoint="sm")["data-mvp-breakpoint"] == before

    def test_a_collapse_in_the_context_is_ignored(self):
        before = self.wrapper()["data-mvp-collapse"]

        assert self.wrapper(collapse="icons")["data-mvp-collapse"] == before


def secondary_page(template="tests/secondary_sidebar.html"):
    """A page rendered for an anonymous visitor, parsed."""
    request = RequestFactory().get("/", HTTP_HOST="testserver")
    request.user = AnonymousUser()
    request.site = get_current_site(request)
    return BeautifulSoup(render_to_string(template, request=request), "html.parser")


RIGHT_ASIDE = "aside.mvpl-sidebar.mvp-secondary-sidebar"
LEFT_ASIDE = "aside.mvpl-sidebar.mvp-sidebar"


@pytest.mark.django_db
class TestShellSecondarySidebar:
    """The right sidebar is drawn from ``app.secondary_sidebar`` alone (FR-013)."""

    def test_a_page_that_fills_the_block_draws_the_right_sidebar(self):
        aside = secondary_page().select_one(RIGHT_ASIDE)

        assert aside is not None
        assert aside.select_one("[data-filled='secondary']") is not None

    def test_the_sidebar_is_on_the_right_and_remembers_its_state(self):
        aside = secondary_page().select_one(RIGHT_ASIDE)

        assert aside["data-mvpl-side"] == "right"
        assert aside["data-mvpl-persist"] == "mvp-secondary-sidebar"

    @pytest.mark.parametrize(
        ("option", "attribute", "value"),
        [
            ("breakpoint", "data-mvpl-breakpoint", "sm"),
            ("behavior", "data-mvpl-behavior", "overlay"),
            ("collapse", "data-mvpl-collapse", "icons"),
        ],
    )
    def test_each_configured_option_is_drawn(
        self, monkeypatch, option, attribute, value
    ):
        # A value that differs from the component's own default, so dropping
        # the option from the markup cannot go unnoticed.
        monkeypatch.setitem(MVP_CONFIG["layout"]["secondary_sidebar"], option, value)

        aside = secondary_page().select_one(RIGHT_ASIDE)

        assert aside[attribute] == value

    def test_the_sidebar_is_named_by_the_configured_label(self):
        aside = secondary_page().select_one(RIGHT_ASIDE)

        label = str(MVP_CONFIG["layout"]["secondary_sidebar"]["label"])
        assert aside["aria-label"] == label

    def test_the_configured_width_is_drawn(self):
        aside = secondary_page().select_one(RIGHT_ASIDE)

        width = MVP_CONFIG["layout"]["secondary_sidebar"]["width"]
        assert width in aside["style"]

    def test_a_page_that_leaves_the_block_empty_draws_no_right_sidebar(self):
        soup = shell_soup()

        assert soup.select_one(RIGHT_ASIDE) is None
        assert soup.select_one("aside[data-mvpl-side='right']") is None

    def test_the_header_button_is_drawn_hidden_on_a_page_with_a_sidebar(self):
        toggle = secondary_page().select_one(".mvp-header [data-mvpl-toggle='right']")

        assert toggle.name == "button"
        assert toggle.has_attr("hidden")

    def test_the_header_button_stays_hidden_on_a_page_without_one(self):
        toggle = shell_soup().select_one(".mvp-header [data-mvpl-toggle='right']")

        assert toggle.has_attr("hidden")

    def test_the_header_button_is_labelled_by_the_configured_label(self):
        toggle = secondary_page().select_one("[data-mvpl-toggle='right']")

        label = str(MVP_CONFIG["layout"]["secondary_sidebar"]["label"])
        assert label in (toggle.get("aria-label") or toggle.get_text())

    def test_the_pages_side_panel_is_drawn_as_before(self):
        blocks = (
            "{% block content %}<c-mvp.page><c-mvp.page.content>x"
            "</c-mvp.page.content><c-mvp.page.side>panel"
            "</c-mvp.page.side></c-mvp.page>{% endblock %}"
        )

        soup = shell_soup(blocks)

        assert "panel" in soup.select_one(".mvpl-page").get_text()
        assert soup.select_one(RIGHT_ASIDE) is None


@pytest.mark.django_db
class TestShellSidebarsResizable:
    """``resizable`` lets a visitor drag a sidebar's width (US1 scenario 18)."""

    SIDEBARS = [("sidebar", LEFT_ASIDE), ("secondary_sidebar", RIGHT_ASIDE)]

    @pytest.mark.parametrize(("section", "selector"), SIDEBARS)
    def test_a_resizable_sidebar_is_drawn_with_a_handle(
        self, monkeypatch, section, selector
    ):
        monkeypatch.setitem(MVP_CONFIG["layout"][section], "resizable", True)

        aside = secondary_page().select_one(selector)

        assert aside.has_attr("data-mvpl-resizable")

    @pytest.mark.parametrize(("section", "selector"), SIDEBARS)
    def test_a_sidebar_not_set_resizable_is_drawn_without_one(
        self, monkeypatch, section, selector
    ):
        monkeypatch.setitem(MVP_CONFIG["layout"][section], "resizable", False)

        aside = secondary_page().select_one(selector)

        assert not aside.has_attr("data-mvpl-resizable")


@pytest.mark.django_db
class TestShellRegionBlocksHoldTheirAreas:
    """Each region block replaces its region outright (FR-021)."""

    def test_a_filled_header_replaces_the_packaged_header(self):
        soup = shell_soup(fill("app.header", "header"))

        assert soup.select_one("[data-filled='header']") is not None
        assert soup.select_one(".mvp-header .navbar") is None
        assert soup.select_one("nav.mvp-crumbs") is None

    def test_an_emptied_header_draws_no_header_area(self):
        soup = shell_soup("{% block app.header %}{% endblock %}")

        assert soup.select_one(".mvpl-header.mvp-header") is None

    def test_a_filled_sidebar_replaces_the_packaged_sidebar(self):
        soup = shell_soup(fill("app.sidebar", "sidebar"))

        assert soup.select_one("[data-filled='sidebar']") is not None
        assert soup.select_one("aside.mvp-sidebar") is None

    def test_an_emptied_sidebar_draws_no_left_sidebar(self):
        soup = shell_soup("{% block app.sidebar %}{% endblock %}")

        assert soup.select_one("aside[data-mvpl-side='left']") is None

    def test_a_filled_main_replaces_main_and_keeps_the_page_area(self):
        soup = shell_soup(fill("app.main", "main"))

        assert soup.select_one(".mvpl-page [data-filled='main']") is not None
        assert soup.select_one("main") is None

    def test_a_filled_content_is_drawn_inside_main_in_the_page_area(self):
        soup = shell_soup(fill("content", "content"))

        assert soup.select_one(".mvpl-page main [data-filled='content']") is not None

    def test_a_filled_footer_replaces_the_footer_inside_its_area(self):
        soup = shell_soup(fill("app.footer", "footer"))

        assert soup.select_one("[data-filled='footer']") is not None
        assert soup.select_one("footer.mvpl-footer .mvp-footer") is None

    def test_an_emptied_footer_draws_no_footer_area(self):
        soup = shell_soup("{% block app.footer %}{% endblock %}")

        assert soup.select_one("footer.mvpl-footer") is None

    def test_an_ordinary_page_draws_every_area(self):
        soup = shell_soup()

        for area in (".mvpl-header.mvp-header", ".mvpl-page", "footer.mvpl-footer"):
            assert soup.select_one(area) is not None
        assert soup.select_one("aside[data-mvpl-side='left']") is not None


@pytest.mark.django_db
class TestShellFullPageAndStackingClass:
    """``<c-mvp.page fill>`` is drawn in the page area (FR-025); the sidebar stacks."""

    def test_a_filled_page_draws_its_mark_inside_the_page_area(self):
        soup = secondary_page("tests/page_fill.html")

        assert soup.select_one(".mvpl-page .mvp-page-fill #fill-probe") is not None

    def test_an_ordinary_page_draws_no_fill_mark(self):
        soup = secondary_page("tests/secondary_sidebar.html")

        assert soup.select_one(".mvp-page-fill") is None

    def test_the_left_sidebars_panel_stacks_its_header_body_and_footer(self):
        panel = shell_soup().select_one("aside[data-mvpl-side='left'] .mvpl-panel")

        assert "HbF" in panel["class"]


STYLESHEET = Path(__file__).resolve().parent.parent / "mvp/static/css/django-mvp.css"


@pytest.mark.django_db
class TestShellWithoutScript:
    """The page is complete as the server draws it, before any script runs (FR-024)."""

    def test_each_sidebar_is_drawn_in_the_state_the_server_resolved(self):
        soup = secondary_page()

        for aside in (soup.select_one(LEFT_ASIDE), soup.select_one(RIGHT_ASIDE)):
            assert aside["data-mvpl-state"] in {"open", "closed"}
            assert not aside.has_attr("data-mvpl-mode")

    def test_every_menu_entry_is_a_link(self):
        nav = shell_soup().select_one("aside[data-mvpl-side='left'] nav")

        leaves = [
            li
            for li in nav.select("li:not(.menu-title)")
            if li.find("details") is None and li.find("ul") is None and li.get_text()
        ]

        assert leaves
        assert [li for li in leaves if li.select_one("a[href]") is None] == []

    def test_the_actions_are_drawn_in_the_header_and_in_the_sidebar(self):
        soup = shell_soup()

        in_header = soup.select_one(".mvp-header .mvp-header-actions")
        in_sidebar = soup.select_one("aside.mvp-sidebar .mvp-sidebar-actions")

        assert in_header is not None
        assert in_sidebar is not None

    def test_the_sidebars_row_is_hidden_until_the_sidebar_is_an_overlay(self):
        css = STYLESHEET.read_text()

        rule = ".mvp-sidebar:not([data-mvpl-mode=overlay]) .mvp-sidebar-actions"

        assert rule in css

    def test_the_responsive_classes_stay_keyed_to_the_wrappers_breakpoint(self):
        css = STYLESHEET.read_text()
        missing = [
            f"{name} {cls}"
            for name in ("sm", "md", "lg", "xl", "2xl")
            for cls in ("mvp-desktop-only", "mvp-mobile-only", "mvp-dock-only")
            if not re.search(
                rf"\[data-mvp-breakpoint=\"?{name}\"?\][^{{}}]*\.{cls}\b", css
            )
        ]

        assert missing == []


@pytest.mark.django_db
class TestShellOverrideKeepsTheWrapper:
    """A template that overrides the ``app`` block and keeps the wrapper (ADR 0048)."""

    def page(self):
        return secondary_page("tests/app_shell_override.html")

    def test_the_wrapper_still_carries_the_breakpoint_and_collapse(self):
        wrapper = self.page().select_one("[data-mvp-breakpoint]")

        assert (
            wrapper["data-mvp-breakpoint"]
            == MVP_CONFIG["layout"]["sidebar"]["breakpoint"]
        )
        assert (
            wrapper["data-mvp-collapse"] == MVP_CONFIG["layout"]["sidebar"]["collapse"]
        )

    def test_the_layout_is_inside_the_wrapper_and_the_projects_element_follows(self):
        soup = self.page()

        assert soup.select_one("[data-mvp-breakpoint] #mvp-app") is not None
        assert soup.select_one("#project-after-the-shell") is not None


@pytest.mark.django_db
class TestPageWithoutATitle:
    @pytest.mark.parametrize("kind", TITLE_PAGE_KINDS)
    @pytest.mark.parametrize("hidden", [False])
    def test_a_falsy_title_draws_no_title_element_and_nothing_with_it(
        self, render_title_page, kind, hidden
    ):
        soup = render_title_page(
            kind, **{**UNIQUE_TITLE_ARGUMENTS, "page_title": hidden}
        )

        main = soup.select_one("main")
        assert main.select_one(".page-title") is None
        assert main.select_one(".mvp-page-eyebrow") is None
        assert main.select_one(".mvp-page-lead") is None
        assert "Unique info" not in main.get_text()
        assert main.find("a", href="/unique-action/") is None
        assert "False" not in str(main)

    @pytest.mark.parametrize("hidden", [None, ""])
    def test_an_empty_or_missing_title_is_hidden_like_false(
        self, render_title_page, hidden
    ):
        soup = render_title_page(
            "page", **{**UNIQUE_TITLE_ARGUMENTS, "page_title": hidden}
        )

        assert soup.select_one("main .page-title") is None

    def test_a_page_title_of_false_is_not_written_into_the_document_title(
        self, render_title_page
    ):
        soup = render_title_page("page", page_title=False)

        assert "False" not in soup.title.get_text()


@pytest.mark.django_db
class TestFilledPage:
    def test_a_filling_page_and_its_container_stretch_the_content_as_a_column(
        self, render_title_page
    ):
        from mvp.views import PageWidth

        soup = render_title_page("page", page_width=PageWidth.FILL)

        page = soup.select_one("main .mvp-page")
        container = page.find(recursive=False)
        assert "mvp-page-fill" in page["class"]
        assert {"h-full", "flex", "flex-col"} <= set(container["class"])
