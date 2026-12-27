"""Tests for the values ``mvp_config`` adds for the shell to read.

Source: mvp/context_processors.py
"""

import pytest
from bs4 import BeautifulSoup
from django.contrib.auth.models import AnonymousUser
from django.contrib.sites.models import Site
from django.template import Context, Template
from django.test import override_settings
from django.urls import resolve

from mvp.config import MVP_CONFIG
from mvp.context_processors import mvp_config as context_processor
from tests.testapp_mounted.mounted import testapp_mounted


def request_for(rf, path, urlconf):
    """A request as Django leaves it once ``path`` has been resolved."""
    request = rf.get(path)
    request.user = AnonymousUser()
    request.resolver_match = resolve(path, urlconf=urlconf)
    return request


class TestMvpConfig:
    def test_exposes_the_merged_configuration(self, rf):
        assert context_processor(rf.get("/"))["mvp_config"] is MVP_CONFIG

    def test_a_request_that_was_never_routed_names_no_app_and_draws_no_menu(self, rf):
        context = context_processor(rf.get("/"))

        assert not context["mounted_app"]
        assert not context["mounted_menu"]

    def test_nothing_is_looked_up_until_a_template_reads_a_value(self, rf):
        request = rf.get("/")

        class Unrouted(type(request)):
            @property
            def resolver_match(self):
                raise AssertionError("the request was read before a value was")

        request.__class__ = Unrouted

        context = context_processor(request)

        with pytest.raises(AssertionError, match="read before a value"):
            bool(context["mounted_app"])


@pytest.mark.urls("tests.urls_mounted")
class TestMountedValues:
    def test_an_app_page_carries_the_app_and_its_menu(self, rf):
        context = context_processor(request_for(rf, "/mounted/", "tests.urls_mounted"))

        assert context["mounted_app"] == testapp_mounted
        assert context["mounted_menu"] == testapp_mounted.menu

    def test_a_host_page_carries_neither(self, rf):
        context = context_processor(request_for(rf, "/layout/", "tests.urls_mounted"))

        assert not context["mounted_app"]
        assert not context["mounted_menu"]

    def test_a_host_page_reads_false_in_an_if_tag(self, rf):
        context = context_processor(request_for(rf, "/layout/", "tests.urls_mounted"))
        template = Template("{% if mounted_app %}app{% else %}none{% endif %}")

        assert template.render(Context(context)) == "none"

    def test_the_main_app_is_never_named_but_its_menu_is_drawn(self, rf):
        with override_settings(ROOT_URLCONF="tests.urls_mounted_main"):
            context = context_processor(
                request_for(rf, "/detail/", "tests.urls_mounted_main")
            )
            app, menu = context["mounted_app"], context["mounted_menu"]

            assert not app
            assert menu == testapp_mounted.menu


@pytest.mark.django_db
class TestSiteName:
    @pytest.fixture(autouse=True)
    def no_configured_name(self, mvp_config):
        mvp_config("site_name", None)
        Site.objects.clear_cache()

    def test_the_configured_name_comes_first(self, rf, mvp_config):
        mvp_config("site_name", "Acme Portal")

        assert str(context_processor(rf.get("/"))["site_name"]) == "Acme Portal"

    def test_without_one_it_is_the_current_sites_name(self, rf, settings):
        Site.objects.filter(pk=settings.SITE_ID).update(name="Portal")

        assert str(context_processor(rf.get("/"))["site_name"]) == "Portal"

    def test_with_no_matching_site_it_is_the_requests_host(self, rf, settings):
        settings.SITE_ID = 9999

        assert str(context_processor(rf.get("/"))["site_name"]) == "testserver"

    def test_nothing_is_looked_up_until_a_template_reads_it(
        self, rf, settings, django_assert_num_queries
    ):
        with django_assert_num_queries(0):
            context_processor(rf.get("/"))


@pytest.mark.django_db
class TestPageWithoutTheCurrentSiteMiddleware:
    @pytest.fixture
    def page(self, client, settings):
        settings.MIDDLEWARE = [
            name for name in settings.MIDDLEWARE if "CurrentSiteMiddleware" not in name
        ]
        Site.objects.clear_cache()
        Site.objects.filter(pk=settings.SITE_ID).update(name="Portal")
        response = client.get("/")
        return BeautifulSoup(response.content, "html.parser")

    def test_the_title_ends_in_the_site_name_not_a_bare_separator(
        self, page, monkeypatch
    ):
        assert " ".join(page.title.get_text().split()).endswith("| Portal")

    def test_the_brand_names_the_site(self, page):
        assert page.select_one(".mvp-brand-name").get_text(strip=True) == "Portal"
