"""Tests for ``mvp.urls`` — the Account Center's URLconf.

Source: mvp/urls.py
"""

import pytest
from django.test import override_settings
from django.urls import (
    NoReverseMatch,
    include,
    path,
    resolve,
    reverse,
)

from mvp.pwa.views import InstallView
from mvp.views.account import account_center


def _urlconf():
    """A project that mounts only the Account Center, the way ``mvp/urls.py``'s
    own docstring shows a project doing it."""
    patterns = [path("", include("mvp.urls"))]
    return type("_URLConf", (), {"urlpatterns": patterns})


ACCOUNT_URLCONF = _urlconf()


class TestMountedAtTheSiteRoot:
    def test_the_account_pages_sit_under_account(self):
        with override_settings(ROOT_URLCONF=ACCOUNT_URLCONF):
            assert reverse("account-center") == "/account/"
            assert reverse("account_login") == "/account/login/"
            assert reverse("account_logout") == "/account/logout/"


class TestAccountLoginURL:
    @pytest.mark.django_db
    def test_reversing_account_login_serves_a_sign_in_form(self, client):
        with override_settings(ROOT_URLCONF=ACCOUNT_URLCONF):
            response = client.get(reverse("account_login"))

        assert response.status_code == 200
        content = response.content.decode()
        assert "<form" in content
        assert 'type="password"' in content


@pytest.mark.django_db
class TestPackagedEntriesAnswer:
    def test_both_names_are_present_and_answer(self, client):
        with override_settings(ROOT_URLCONF=ACCOUNT_URLCONF):
            assert client.get(reverse("account_login")).status_code == 200
            assert client.post(reverse("account_logout")).status_code == 200


class TestPwaUrls:
    @override_settings(ROOT_URLCONF="tests.urls_pwa")
    def test_the_routes_are_absent_when_the_feature_is_off(self):
        with pytest.raises(NoReverseMatch):
            reverse("mvp-pwa-manifest")
        with pytest.raises(NoReverseMatch):
            reverse("mvp-pwa-service-worker")

    @override_settings(ROOT_URLCONF="tests.urls_pwa")
    @pytest.mark.usefixtures("pwa_enabled")
    def test_the_two_routes_have_fixed_names_and_paths(self):
        assert reverse("mvp-pwa-manifest") == "/manifest.webmanifest"
        assert reverse("mvp-pwa-service-worker") == "/sw.js"

    @override_settings(ROOT_URLCONF="tests.urls_pwa")
    def test_the_install_page_is_absent_when_the_feature_is_off(self):
        with pytest.raises(NoReverseMatch):
            reverse("mvp-pwa-install")

    @override_settings(ROOT_URLCONF="tests.urls_pwa")
    @pytest.mark.usefixtures("pwa_enabled")
    def test_the_install_page_has_a_fixed_name_and_path(self):
        assert reverse("mvp-pwa-install") == "/install/"
        assert resolve("/install/").func.view_class is InstallView


class TestAccountCenterMount:
    @pytest.fixture(autouse=True)
    def _account_urlconf(self):
        with override_settings(ROOT_URLCONF=ACCOUNT_URLCONF):
            yield

    def test_the_landing_is_served_for_the_account_center(self):
        assert resolve("/account/").func.mounted_app is account_center

    def test_the_sign_in_page_is_outside_the_mount(self):
        match = resolve("/account/login/")

        assert getattr(match.func, "mounted_app", None) is None
