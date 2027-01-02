"""Tests for ``robots.txt``, ``sitemap.xml`` and the sitemap registry (issue 682)."""

import xml.etree.ElementTree as ET

import pytest
from django.conf import settings
from django.contrib.sitemaps import Sitemap
from django.contrib.sites.models import Site
from django.core.exceptions import ImproperlyConfigured
from django.test import RequestFactory, override_settings
from django.urls import NoReverseMatch, include, path, reverse

from mvp import seo
from mvp.checks import check_seo, seo_messages
from mvp.mounted import MountedApp, mount
from tests.conftest import reload_pwa_urlconfs, urlconf_of
from tests.testapp_mounted.mounted import MountedFixtureApp

NAMESPACE = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


class FixtureSitemap(Sitemap):
    """Lists the mounted fixture app's two pages."""

    def items(self):
        return ["testapp_mounted:index", "testapp_mounted:detail"]

    def location(self, item):
        return reverse(item)


class PageSitemap(Sitemap):
    """Lists one page the project names itself."""

    def items(self):
        return ["/about/"]

    def location(self, item):
        return item


def seo_config(value):
    return override_settings(MVP_CONFIG={**settings.MVP_CONFIG, "seo": value})


@pytest.fixture
def seo_on():
    with seo_config({"robots": {"disallow": ["/account/"], "allow": ["/docs/"]}}):
        reload_pwa_urlconfs()
        yield
    reload_pwa_urlconfs()


@pytest.fixture
def sitemaps_installed():
    with override_settings(
        INSTALLED_APPS=[*settings.INSTALLED_APPS, "django.contrib.sitemaps"]
    ):
        yield


@pytest.fixture(autouse=True)
def fresh_registry():
    saved = dict(seo.registry)
    seo.registry.clear()
    Site.objects.clear_cache()
    yield
    seo.registry.clear()
    seo.registry.update(saved)
    Site.objects.clear_cache()


def sitemap_locations(response):
    root = ET.fromstring(response.content)
    return sorted(element.text for element in root.iter(f"{NAMESPACE}loc"))


def host_urlconf(*extra):
    import mvp.urls

    return urlconf_of(path("", include(mvp.urls)), *extra)


@pytest.mark.django_db
class TestRobots:
    def test_it_is_not_served_while_the_setting_is_off(self, client):
        reload_pwa_urlconfs()

        with override_settings(ROOT_URLCONF=host_urlconf()):
            response = client.get("/robots.txt")

        assert response.status_code == 404

    def test_it_lists_the_configured_paths_and_ends_with_the_sitemap(
        self, client, seo_on
    ):
        with override_settings(ROOT_URLCONF=host_urlconf()):
            response = client.get("/robots.txt")

        assert response.status_code == 200
        assert response["Content-Type"].startswith("text/plain")
        lines = response.content.decode().strip().splitlines()
        assert lines[0] == "User-agent: *"
        assert "Disallow: /account/" in lines
        assert "Allow: /docs/" in lines
        assert lines[-1] == "Sitemap: http://example.com/sitemap.xml"

    def test_with_no_paths_it_allows_everything(self, client):
        with seo_config(True):
            reload_pwa_urlconfs()
            try:
                with override_settings(ROOT_URLCONF=host_urlconf()):
                    text = client.get("/robots.txt").content.decode()
            finally:
                reload_pwa_urlconfs()

        assert "Disallow:\n" in text
        assert "Allow: " not in text

    def test_a_project_can_override_the_template(self, client, seo_on, tmp_path):
        folder = tmp_path / "mvp" / "seo"
        folder.mkdir(parents=True)
        (folder / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
        templates = [
            {**settings.TEMPLATES[0], "DIRS": [tmp_path, *settings.TEMPLATES[0]["DIRS"]]}
        ]

        with override_settings(ROOT_URLCONF=host_urlconf(), TEMPLATES=templates):
            text = client.get("/robots.txt").content.decode()

        assert text == "User-agent: *\nDisallow: /\n"


@pytest.mark.django_db
class TestSitemap:
    def test_it_is_not_served_while_the_setting_is_off(self):
        reload_pwa_urlconfs()

        with override_settings(ROOT_URLCONF=host_urlconf()):
            with pytest.raises(NoReverseMatch):
                reverse("mvp-seo-sitemap")

    def test_it_lists_a_registered_sitemap(self, client, seo_on, sitemaps_installed):
        seo.register("pages", PageSitemap)

        with override_settings(ROOT_URLCONF=host_urlconf()):
            response = client.get("/sitemap.xml")

        assert response.status_code == 200
        assert sitemap_locations(response) == ["http://example.com/about/"]

    def test_a_mounted_app_contributes_its_pages_under_its_prefix(
        self, client, seo_on, sitemaps_installed
    ):
        app = MountedFixtureApp(sitemap=FixtureSitemap)

        with override_settings(ROOT_URLCONF=host_urlconf(mount("papers/", app))):
            response = client.get("/sitemap.xml")

        assert sitemap_locations(response) == [
            "http://example.com/papers/",
            "http://example.com/papers/detail/",
        ]

    def test_two_mounts_of_one_app_each_contribute(self):
        first = MountedFixtureApp(sitemap=FixtureSitemap())
        second = MountedFixtureApp(sitemap=FixtureSitemap())
        request = RequestFactory().get("/sitemap.xml")
        request.urlconf = host_urlconf(mount("a/", first), mount("b/", second))

        found = seo.sitemaps(request)

        assert sorted(found.values(), key=id) == sorted(
            [first.sitemap, second.sitemap], key=id
        )

    def test_a_mount_with_no_sitemap_contributes_nothing(self):
        request = RequestFactory().get("/sitemap.xml")
        request.urlconf = host_urlconf(mount("papers/", MountedFixtureApp()))

        assert seo.sitemaps(request) == {}

    def test_a_mount_that_refuses_the_request_contributes_nothing(self):
        class Closed(MountedFixtureApp):
            sitemap = FixtureSitemap
            check = False

        request = RequestFactory().get("/sitemap.xml")
        request.urlconf = host_urlconf(mount("papers/", Closed()))

        assert seo.sitemaps(request) == {}

    def test_a_sitemap_function_declared_on_the_class_is_not_a_method(self):
        made = FixtureSitemap()

        class Declared(MountedFixtureApp):
            def sitemap():
                return made

        assert Declared().sitemap() is made


class TestRegister:
    def test_a_name_registered_twice_is_refused(self):
        seo.register("pages", PageSitemap)

        with pytest.raises(ImproperlyConfigured):
            seo.register("pages", PageSitemap)

    def test_a_host_can_set_the_sitemap_by_keyword(self):
        assert MountedApp(sitemap=PageSitemap).sitemap is PageSitemap


class TestChecks:
    def test_off_reports_nothing(self):
        assert seo_messages(False, installed=False) == []

    def test_on_without_the_sitemaps_app_is_an_error(self):
        messages = seo_messages(True, installed=False)

        assert [message.id for message in messages] == ["mvp.E023"]

    def test_on_with_the_sitemaps_app_reports_nothing(self):
        assert seo_messages({"robots": {}}, installed=True) == []

    def test_the_registered_check_reads_the_setting(self):
        with seo_config(True):
            assert [message.id for message in check_seo(None)] == ["mvp.E023"]
