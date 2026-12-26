"""Tests for the sidebar footer's fixed composition.

<c-app.sidebar.footer> holds one control: the account button for a signed-in
visitor, or the log-in button for anyone else. The theme and language controls
live in the header's actions (FR-014). Rendered via
tests/sidebar_footer.html, and tests/sidebar_footer_bg.html where a passed
background is what is under test.
"""

import re

import pytest
from bs4 import BeautifulSoup
from django.contrib.auth.models import AnonymousUser
from django.template.loader import render_to_string
from django.test import RequestFactory, override_settings
from django.urls import include, path, reverse
from django.utils import translation


def _render(user, template="tests/sidebar_footer.html"):
    request = RequestFactory().get("/some/path/")
    request.user = user
    request.LANGUAGE_CODE = "en"
    with translation.override("en"):
        return render_to_string(template, request=request)


def _soup(html):
    return BeautifulSoup(html, "html.parser")


def _mvp_urls_only():
    """A project that mounts only the Account Center — nothing else the
    shell's own controls could fall back to (T008)."""
    patterns = [path("", include("mvp.urls"))]
    return type("_MvpUrlsOnly", (), {"urlpatterns": patterns})


MVP_URLS_ONLY = _mvp_urls_only()


class TestSidebarFooterAuthenticated:
    @pytest.mark.django_db
    def test_holds_only_the_account_button_with_avatar_name_and_email(self, make_user):
        user = make_user(username="alice", email="alice@example.com")
        soup = _soup(_render(user))

        button = soup.select_one('[role="button"].mvp-account-button')

        assert button is not None
        assert "alice" in button["aria-label"]
        names = [span.get_text(strip=True) for span in button.select("span.truncate")]
        assert names == ["alice", "alice@example.com"]
        assert button.select_one("img, .avatar, [class*='avatar']") is not None

    @pytest.mark.django_db
    def test_does_not_render_the_log_in_button(self, user):
        html = _render(user)

        assert f'href="{reverse("account_login")}' not in html

    @pytest.mark.django_db
    def test_does_not_render_the_theme_or_language_control(self, user):
        html = _render(user)

        assert "data-toggle-theme" not in html
        assert "showModal()" not in html


class TestSidebarFooterAnonymous:
    @pytest.mark.django_db
    def test_holds_only_the_log_in_button_at_size_md(self):
        soup = _soup(_render(AnonymousUser()))

        button = soup.select_one(f'a[href^="{reverse("account_login")}"]')

        assert button is not None
        assert "btn-md" in button["class"]
        assert "btn-sm" not in button["class"]

    @pytest.mark.django_db
    def test_the_log_in_button_carries_the_class_its_styles_select(self):
        soup = _soup(_render(AnonymousUser()))

        button = soup.select_one(f'a[href^="{reverse("account_login")}"]')

        assert button is not None
        assert "mvp-login" in button["class"]

    @pytest.mark.django_db
    def test_does_not_render_the_user_menu(self):
        html = _render(AnonymousUser())

        assert "dropdown-content" not in html, (
            "no user-menu dropdown panel must render for an anonymous request"
        )

    @pytest.mark.django_db
    def test_does_not_render_the_theme_or_language_control(self):
        html = _render(AnonymousUser())

        assert "data-toggle-theme" not in html
        assert "showModal()" not in html


class TestSidebarFooterTakesTheSidebarsBackground:
    @pytest.mark.django_db
    def test_a_passed_background_replaces_the_default(self):
        html = _render(AnonymousUser(), template="tests/sidebar_footer_bg.html")

        # The component's own element is the first one the fixture renders.
        # Controls inside it carry base colours of their own, so the assertion
        # has to be about this element rather than the whole fragment.
        root = re.search(r"<div class=\"([^\"]*)\"", html)
        assert root is not None, "the footer must render an element of its own"

        classes = root.group(1)
        assert "bg-primary" in classes, (
            f"expected the background it was given, got {classes}"
        )
        assert "bg-base-200" not in classes, (
            f"the default background must not survive alongside it, got {classes}"
        )


class TestSidebarFooterLogInButtonResolvesAccountLogin:
    @pytest.mark.django_db
    def test_an_anonymous_request_draws_the_log_in_button_at_account_login(self):
        with override_settings(ROOT_URLCONF=MVP_URLS_ONLY):
            html = _render(AnonymousUser())

            assert f'href="{reverse("account_login")}' in html
