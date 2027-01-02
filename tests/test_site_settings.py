"""Site settings administrators edit in the admin, one record per site (issue 831)."""

import pytest
from django.contrib import admin
from django.contrib.sites.models import Site
from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.forms import modelform_factory
from django.template import Context, Template
from django.test import RequestFactory, override_settings
from django.urls import path, reverse

from mvp import context_processors
from mvp.checks import site_settings_messages
from mvp.site_settings import get_site_settings
from tests.conftest import urlconf_of
from tests.testapp_models.models import ExampleSiteSettings

LABEL = "testapp_models.ExampleSiteSettings"

ADMIN_URLS = urlconf_of(path("admin/", admin.site.urls))


@pytest.fixture(autouse=True)
def fresh_cache():
    cache.clear()
    Site.objects.clear_cache()
    yield
    cache.clear()
    Site.objects.clear_cache()


@pytest.fixture
def configured(mvp_config):
    mvp_config("site_settings", LABEL)


@pytest.fixture
def second_site(db):
    return Site.objects.create(domain="second.example.org", name="Second")


@pytest.mark.django_db
class TestReading:
    def test_the_first_read_creates_the_record_with_its_defaults(self):
        site = Site.objects.get_current()

        record = ExampleSiteSettings.for_site(site)

        assert record.pk is not None
        assert record.site == site
        assert record.tagline == "Research data, kept well"
        assert ExampleSiteSettings.objects.count() == 1

    def test_each_site_has_its_own_record(self, second_site):
        first = ExampleSiteSettings.for_site(Site.objects.get_current())
        second = ExampleSiteSettings.for_site(second_site)

        assert first.pk != second.pk
        assert ExampleSiteSettings.objects.count() == 2

    def test_a_second_record_for_one_site_is_refused(self):
        site = Site.objects.get_current()
        ExampleSiteSettings.for_site(site)

        with pytest.raises(IntegrityError), transaction.atomic():
            ExampleSiteSettings.objects.create(site=site)

    def test_the_request_site_is_used_when_the_middleware_set_it(self, second_site):
        request = RequestFactory().get("/")
        request.site = second_site

        assert ExampleSiteSettings.current(request).site == second_site

    def test_site_id_decides_without_a_request(self):
        assert ExampleSiteSettings.current().site_id == 1

    def test_a_cached_read_makes_no_query(self, django_assert_num_queries):
        site = Site.objects.get_current()
        ExampleSiteSettings.for_site(site)

        with django_assert_num_queries(0):
            ExampleSiteSettings.for_site(site)

    def test_saving_clears_the_cached_copy(self):
        site = Site.objects.get_current()
        record = ExampleSiteSettings.for_site(site)
        record.tagline = "Changed"
        record.save()

        assert ExampleSiteSettings.for_site(site).tagline == "Changed"

    def test_deleting_clears_the_cached_copy(self):
        site = Site.objects.get_current()
        first = ExampleSiteSettings.for_site(site)
        first.delete()

        assert ExampleSiteSettings.for_site(site).pk != first.pk


@pytest.mark.django_db
class TestTemplates:
    def test_templates_read_the_current_sites_record(self, configured):
        request = RequestFactory().get("/")
        context = context_processors.mvp_config(request)

        rendered = Template("{{ site_settings.tagline }}").render(Context(context))

        assert rendered == "Research data, kept well"

    def test_nothing_is_read_until_a_template_asks(
        self, configured, django_assert_num_queries
    ):
        with django_assert_num_queries(0):
            context_processors.mvp_config(RequestFactory().get("/"))

    def test_unset_gives_none(self):
        assert get_site_settings() is None


@pytest.mark.django_db
class TestAdmin:
    def test_one_site_goes_straight_to_its_record(self, admin_client):
        with override_settings(ROOT_URLCONF=ADMIN_URLS):
            response = admin_client.get(
                reverse("admin:testapp_models_examplesitesettings_changelist")
            )
            record = ExampleSiteSettings.objects.get()
            expected = reverse(
                "admin:testapp_models_examplesitesettings_change", args=[record.pk]
            )

        assert response.status_code == 302
        assert response["Location"] == expected

    def test_several_sites_are_listed_one_record_each(self, admin_client, second_site):
        ExampleSiteSettings.for_site(Site.objects.get_current())
        ExampleSiteSettings.for_site(second_site)

        with override_settings(ROOT_URLCONF=ADMIN_URLS):
            response = admin_client.get(
                reverse("admin:testapp_models_examplesitesettings_changelist")
            )

        assert response.status_code == 200
        assert response.context["cl"].result_count == 2

    def test_adding_is_offered_only_while_a_site_has_no_record(
        self, rf, admin_user, second_site
    ):
        model_admin = admin.site._registry[ExampleSiteSettings]
        request = rf.get("/")
        request.user = admin_user
        ExampleSiteSettings.for_site(Site.objects.get_current())

        assert model_admin.has_add_permission(request)
        ExampleSiteSettings.for_site(second_site)
        assert not model_admin.has_add_permission(request)

    def test_the_form_refuses_a_second_record_for_a_site(self):
        site = Site.objects.get_current()
        ExampleSiteSettings.for_site(site)
        form_class = modelform_factory(ExampleSiteSettings, fields=["site", "tagline"])

        form = form_class(data={"site": site.pk, "tagline": "x"})

        assert form.has_error("site", code="unique")

    def test_someone_without_permission_is_refused(self, client, make_user):
        user = make_user(is_staff=True)
        client.force_login(user)

        with override_settings(ROOT_URLCONF=ADMIN_URLS):
            response = client.get(
                reverse("admin:testapp_models_examplesitesettings_changelist")
            )

        assert response.status_code == 403
        assert not ExampleSiteSettings.objects.exists()


class TestCheck:
    def test_unset_reports_nothing(self):
        assert site_settings_messages(None) == []

    def test_a_subclass_reports_nothing(self):
        assert site_settings_messages(LABEL) == []

    def test_a_model_that_is_not_a_subclass_is_an_error(self):
        messages = site_settings_messages("testapp_models.Category")

        assert [message.id for message in messages] == ["mvp.E024"]

    def test_a_label_that_names_no_model_is_an_error(self):
        messages = site_settings_messages("nowhere.Nothing")

        assert [message.id for message in messages] == ["mvp.E024"]

    def test_without_the_sites_framework_it_is_an_error(self):
        from django.conf import settings

        apps = [
            name for name in settings.INSTALLED_APPS if name != "django.contrib.sites"
        ]
        with override_settings(INSTALLED_APPS=apps):
            messages = site_settings_messages(LABEL)

        assert [message.id for message in messages] == ["mvp.E024"]
