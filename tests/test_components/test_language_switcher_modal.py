"""Tests for the modal-based language switcher action component.

<c-mvp.actions.language-switcher-modal> is a drop-in alternative to the dropdown
<c-mvp.actions.language-switcher>: a globe trigger button opens a native <dialog>
holding a responsive grid of languages. Selecting one posts the set_language
form. Rendered via tests/language_switcher_modal.html.
"""

import pytest
from bs4 import BeautifulSoup
from django.template import engines
from django.template.loader import render_to_string
from django.test import RequestFactory, override_settings
from django.utils import translation
from django_cotton.compiler_regex import CottonCompiler


def _render(language_code="en"):
    """Render the component with a request whose active language is set."""
    from django.contrib.auth.models import AnonymousUser

    request = RequestFactory().get("/some/path/")
    request.user = AnonymousUser()
    request.LANGUAGE_CODE = language_code
    with translation.override(language_code):
        return render_to_string("tests/language_switcher_modal.html", request=request)


class TestLanguageSwitcherModal:
    @pytest.mark.django_db
    def test_renders_trigger_and_dialog(self):
        html = _render()
        # trigger button opens the modal via the native dialog API
        assert "showModal()" in html
        assert "<dialog" in html
        # the form targets set_language and preserves the current path for redirect
        assert 'method="post"' in html
        assert 'name="next"' in html
        assert 'value="/some/path/"' in html

    @pytest.mark.django_db
    def test_lists_available_languages_as_submit_buttons(self):
        html = _render()
        codes = [
            button["value"]
            for button in BeautifulSoup(html, "html.parser").select(
                "form button[type='submit'][name='language']"
            )
        ]
        assert "en" in codes
        assert "fr" in codes
        # every language renders exactly one option
        assert len(codes) == len(set(codes))

    @pytest.mark.django_db
    def test_active_language_is_marked(self):
        html = _render("fr")
        assert html.count('aria-current="true"') == 1

    @pytest.mark.django_db
    def test_id_prop_overrides_dialog_id(self):
        from django.contrib.auth.models import AnonymousUser

        request = RequestFactory().get("/")
        request.user = AnonymousUser()
        request.LANGUAGE_CODE = "en"
        with translation.override("en"):
            html = render_to_string(
                "tests/language_switcher_modal_id.html", request=request
            )
        assert 'id="footerLangModal"' in html
        assert "footerLangModal.showModal()" in html


class TestLanguageGridScrolling:
    @pytest.mark.django_db
    def test_the_grid_has_no_height_cap_or_overflow_of_its_own(self):
        html = _render()
        grid = " ".join(
            BeautifulSoup(html, "html.parser").select_one("dialog ul.menu")["class"]
        )
        assert "max-h" not in grid
        assert "overflow" not in grid


def draw_switcher(language_code="en", attrs=""):
    """Draw the modal switcher with attributes, its dialog included."""
    from django.contrib.auth.models import AnonymousUser

    request = RequestFactory().get("/")
    request.user = AnonymousUser()
    request.LANGUAGE_CODE = language_code
    source = CottonCompiler().process(
        f'<c-mvp.actions.language-switcher-modal {attrs} /><c-portal name="body" />'
    )
    template = engines["django"].from_string(source)
    with translation.override(language_code):
        html = template.render({}, request=request)
    return BeautifulSoup(html, "html.parser")


TRIGGER = "button[\\@click]"


@pytest.mark.django_db
class TestLanguageSwitcherModalTrigger:
    def test_the_trigger_shows_the_current_language_code(self):
        trigger = draw_switcher("fr").select_one(TRIGGER)

        assert trigger.get_text(strip=True) == "FR"

    def test_the_trigger_is_named_after_the_current_language(self):
        trigger = draw_switcher("fr").select_one(TRIGGER)

        assert trigger["aria-label"].endswith(": Français")

    def test_the_heading_attribute_names_the_trigger_and_the_dialog(self):
        soup = draw_switcher(attrs='heading="Reading language"')

        assert soup.select_one(TRIGGER)["aria-label"].startswith("Reading language:")
        assert "Reading language" in soup.select_one("dialog").get_text()


@pytest.mark.django_db
class TestLanguageSwitcherModalLanguages:
    def test_a_lowercase_language_name_is_capitalised(self):
        spanish = draw_switcher().select_one(
            "dialog button[name='language'][value='es']"
        )

        assert "Español" in spanish.get_text()
        assert "español" not in spanish.get_text()

    @override_settings(LANGUAGES=[("en", "English")])
    def test_nothing_is_drawn_with_a_single_language(self):
        soup = draw_switcher()

        assert soup.select_one(TRIGGER) is None
        assert soup.select_one("dialog") is None
