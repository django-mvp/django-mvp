"""Tests for <c-mvp.form.formset> and <c-mvp.form.formset.row>.

Renders a whole Django formset with the same per-field presentation a single
form's fields already get from <c-mvp.form.render> — one row per
form, the management form, and the inert empty-form template used to clone
new rows client-side. Sources are compiled through the Cotton compiler so the
tests exercise each component exactly as a template invocation would.
"""

import re
from importlib import import_module
from pathlib import Path

import pytest
from bs4 import BeautifulSoup
from crispy_forms.helper import FormHelper
from crispy_forms.layout import HTML, Layout, Row
from django import forms
from django.conf import settings
from django.template import Template
from django.template.context import Context
from django.test import override_settings
from django.urls import path
from django_cotton.compiler_regex import CottonCompiler
from mvp_forms.layout import Join
from playwright.sync_api import expect

import mvp
from mvp.views import InlineFormSet, MVPCreateView, MVPUpdateView
from tests.conftest import requires_browser
from tests.factories import OrderLineFactory, ProductFactory
from tests.test_views.test_inline import _dispatch, _field_value, _rendered_html
from tests.testapp_models.models import OrderLine, Product

compiler = CottonCompiler()


def _order_line_view_class(base, *, extra=None, max_num=None, **attrs):
    """A product-and-its-order-lines view, for the cases below that need a
    real page rather than a rendered component in isolation.

    Local to this file: tests/test_views/test_inline.py declares its own
    fixtures for the view surface itself, and these tests assert on the
    ``order_lines`` prefix and OrderLine's own fields.
    """
    inline = type(
        "_OrderLineInline",
        (InlineFormSet,),
        {
            "model": OrderLine,
            "fields": ["quantity"],
            "extra": extra,
            "max_num": max_num,
        },
    )
    return type(
        f"Stub{base.__name__}",
        (base,),
        {
            "model": Product,
            "fields": ["name"],
            "inlines": [inline],
            "template_name": "form_view.html",
            "show_detail_action": False,
            "show_list_action": False,
            **attrs,
        },
    )


def render(source, **context):
    """Compile a Cotton source string and render it."""
    return Template(compiler.process(source)).render(Context(context))


class RowForm(forms.Form):
    """A representative row form: one hidden bookkeeping field, one visible one."""

    row_id = forms.IntegerField(widget=forms.HiddenInput, required=False)
    name = forms.CharField()


class RowFormWithNonFieldError(RowForm):
    def clean(self):
        super().clean()
        raise forms.ValidationError("Something is wrong with this row.")


RowFormSet = forms.formset_factory(RowForm, can_delete=True, extra=2)
ErrorRowFormSet = forms.formset_factory(
    RowFormWithNonFieldError, can_delete=True, extra=0
)


def _error_row_form():
    """A single formset row that failed validation with a non-field error."""
    data = {
        "form-TOTAL_FORMS": "1",
        "form-INITIAL_FORMS": "0",
        "form-MIN_NUM_FORMS": "0",
        "form-MAX_NUM_FORMS": "1000",
        "form-0-row_id": "",
        "form-0-name": "Widget",
    }
    formset = ErrorRowFormSet(data)
    formset.is_valid()
    return formset.forms[0]


class TestFormsetRowFields:
    def test_hidden_fields_render_directly(self):
        form = RowFormSet().forms[0]
        html = render('<c-mvp.form.formset.row :form="form" />', form=form)
        assert 'type="hidden"' in html
        assert 'name="form-0-row_id"' in html

    def test_delete_renders_as_hidden_input_not_a_checkbox(self):
        form = RowFormSet().forms[0]
        html = render('<c-mvp.form.formset.row :form="form" />', form=form)
        assert 'name="form-0-DELETE"' in html
        assert 'type="checkbox"' not in html


class TestFormsetRowErrors:
    def test_non_field_errors_render_inside_the_row(self):
        form = _error_row_form()
        html = render('<c-mvp.form.formset.row :form="form" />', form=form)
        assert "Something is wrong with this row." in html


class TestFormsetManagementForm:
    def test_management_form_is_present(self):
        formset = RowFormSet()
        html = render('<c-mvp.form.formset :formset="formset" />', formset=formset)
        assert 'name="form-TOTAL_FORMS"' in html
        assert 'name="form-INITIAL_FORMS"' in html


class TestFormsetRows:
    def test_one_row_per_form_in_formset_order(self):
        formset = forms.formset_factory(RowForm, extra=0)(
            initial=[{"name": "Alpha"}, {"name": "Bravo"}]
        )
        html = render('<c-mvp.form.formset :formset="formset" />', formset=formset)
        assert 'name="form-0-name"' in html
        assert 'name="form-1-name"' in html
        assert html.index("form-0-name") < html.index("form-1-name")


class TestFormsetEmptyForm:
    def test_empty_form_appears_once_inside_a_template_element(self):
        formset = RowFormSet()
        html = render('<c-mvp.form.formset :formset="formset" />', formset=formset)
        assert html.count("<template>") == 1
        assert html.count("</template>") == 1

    def test_empty_form_carries_the_literal_prefix(self):
        formset = RowFormSet()
        html = render('<c-mvp.form.formset :formset="formset" />', formset=formset)
        assert "__prefix__" in html
        assert 'name="form-__prefix__-name"' in html


class NonFormErrorFormSet(forms.BaseFormSet):
    """A formset whose own ``clean()`` raises a set-level error — the
    developer-authored counterpart to Django's built-in ``validate_min`` /
    ``validate_max`` rules exercised in TestFormsetBuiltinSetLevelErrors."""

    def clean(self):
        if any(self.errors):
            return
        names = [form.cleaned_data.get("name") for form in self.forms]
        if len(names) != len(set(names)):
            raise forms.ValidationError("Rows must not repeat the same name.")


DuplicateNameFormSet = forms.formset_factory(
    RowForm, formset=NonFormErrorFormSet, can_delete=True, extra=0
)


def _duplicate_name_formset():
    """A bound, invalid formset carrying a non-form error."""
    data = {
        "form-TOTAL_FORMS": "2",
        "form-INITIAL_FORMS": "0",
        "form-MIN_NUM_FORMS": "0",
        "form-MAX_NUM_FORMS": "1000",
        "form-0-row_id": "",
        "form-0-name": "Widget",
        "form-1-row_id": "",
        "form-1-name": "Widget",
    }
    formset = DuplicateNameFormSet(data)
    formset.is_valid()
    return formset


class TestFormsetNonFormErrors:
    def test_non_form_errors_render_inside_an_alert_above_the_rows(self):
        formset = _duplicate_name_formset()
        html = render('<c-mvp.form.formset :formset="formset" />', formset=formset)
        soup = BeautifulSoup(html, "html.parser")
        alert = soup.find(attrs={"role": "alert"})
        assert alert is not None
        assert "Rows must not repeat the same name." in alert.get_text()

    def test_no_alert_rendered_when_there_are_no_non_form_errors(self):
        formset = RowFormSet()
        html = render('<c-mvp.form.formset :formset="formset" />', formset=formset)
        soup = BeautifulSoup(html, "html.parser")
        assert soup.find(attrs={"role": "alert"}) is None


class TestFormsetAddRemoveControls:
    def test_no_remove_control_when_formset_forbids_deletion(self):
        NoDeleteFormSet = forms.formset_factory(RowForm, can_delete=False, extra=1)
        formset = NoDeleteFormSet()
        html = render('<c-mvp.form.formset :formset="formset" />', formset=formset)
        soup = BeautifulSoup(html, "html.parser")
        assert soup.find(attrs={"x-on:click": "remove()"}) is None

    def test_each_row_remove_control_carries_an_accessible_name(self):
        formset = RowFormSet()
        html = render('<c-mvp.form.formset :formset="formset" />', formset=formset)
        soup = BeautifulSoup(html, "html.parser")
        # Exclude the inert empty-form template's own remove control - only
        # the rendered rows count here. RowFormSet has extra=2, can_delete=True.
        remove_buttons = [
            button
            for button in soup.find_all(attrs={"x-on:click": "remove()"})
            if button.find_parent("template") is None
        ]
        assert len(remove_buttons) == 2

    def test_neither_control_submits_the_form(self):
        formset = RowFormSet()
        html = render('<c-mvp.form.formset :formset="formset" />', formset=formset)
        soup = BeautifulSoup(html, "html.parser")
        add_button = soup.find("button", attrs={"type": "button"})
        assert add_button is not None
        remove_button = soup.find(attrs={"x-on:click": "remove()"})
        assert remove_button.name == "button"
        assert remove_button.get("type") == "button"

    def test_add_control_is_bound_to_visible_not_the_raw_form_count(self):
        formset = RowFormSet()
        html = render('<c-mvp.form.formset :formset="formset" />', formset=formset)
        soup = BeautifulSoup(html, "html.parser")
        add_button = soup.find(attrs={"x-on:click": "addRow()"})
        assert add_button is not None
        disabled_binding = add_button.get(":disabled") or add_button.get(
            "x-bind:disabled"
        )
        assert disabled_binding == "!canAddRow"


class TestFormsetAddRemoveLabels:
    def test_labels_are_overridable_through_attributes(self):
        formset = RowFormSet()
        html = render(
            '<c-mvp.form.formset :formset="formset" '
            'add-label="Add item" remove-label="Take off" />',
            formset=formset,
        )
        assert "Add item" in html
        soup = BeautifulSoup(html, "html.parser")
        removed = [
            button
            for button in soup.find_all(attrs={"aria-label": "Take off"})
            if button.find_parent("template") is None
        ]
        assert len(removed) == 2

    def test_row_remove_label_is_overridable_directly(self):
        form = RowFormSet().forms[0]
        html = render(
            '<c-mvp.form.formset.row :form="form" can-delete="true" '
            'remove-label="Take off" />',
            form=form,
        )
        soup = BeautifulSoup(html, "html.parser")
        assert soup.find(attrs={"aria-label": "Take off"}) is not None


class TestFormsetPageLevelErrorPlacement:
    @pytest.mark.django_db
    def test_invalid_submission_avoids_a_page_level_summary_and_preserves_values(self):
        view_cls = _order_line_view_class(MVPCreateView, success_url="list")
        data = {
            "name": "Valid Parent Name",
            "order_lines-TOTAL_FORMS": "1",
            "order_lines-INITIAL_FORMS": "0",
            "order_lines-MIN_NUM_FORMS": "0",
            "order_lines-MAX_NUM_FORMS": "1000",
            "order_lines-0-quantity": "-1",  # PositiveIntegerField rejects negatives
        }

        _, response = _dispatch(view_cls, method="POST", data=data)

        assert response.status_code == 200
        html = _rendered_html(response)
        # Submitted values survive the re-render.
        assert _field_value(html, "name") == "Valid Parent Name"
        assert _field_value(html, "order_lines-0-quantity") == "-1"
        # The error appears exactly once, and that occurrence is inside the
        # row-scoped container — not additionally hoisted to a page-level
        # summary.
        assert html.count('id="id_order_lines-0-quantity_error"') == 1
        soup = BeautifulSoup(html, "html.parser")
        row_error_container = soup.find(attrs={"id": "div_id_order_lines-0-quantity"})
        assert row_error_container is not None
        assert (
            row_error_container.find(id="id_order_lines-0-quantity_error") is not None
        )


# T035 — the one browser test: adding and removing rows in the client, and a
# submission that matches what the page showed (SC-004, US5 scenario 3).
#
# Scoped to the class below, not the module: a module-level importorskip or
# pytestmark would skip and re-mark this module's unit tests too, per
# tests/test_views/test_error.py lines 185-235.


def _row_locator(page, quantity_input_name):
    """Return the row wrapper for a given row's quantity input.

    Rows are the only elements initialising ``mvpFormsetRow`` (the set's own
    root initialises ``mvpFormset`` instead), so this scopes to the nearest
    such ancestor without any extra test-only markup in the row template.
    """
    return page.locator(f'input[name="{quantity_input_name}"]').locator(
        "xpath=ancestor::div[contains(@x-data, 'mvpFormsetRow')][1]"
    )


@pytest.mark.e2e
@requires_browser
class TestFormsetAddRemoveRowsE2E:
    @pytest.mark.django_db
    def test_add_remove_and_submit_matches_the_database(self, page, live_server):
        product = ProductFactory(name="Existing")
        kept = OrderLineFactory(product=product, quantity=7)
        removed_existing = OrderLineFactory(product=product, quantity=5)
        view_cls = _order_line_view_class(
            MVPUpdateView,
            success_url="/formset-e2e/",
            extra=0,
        )
        # The packaged base template renders the demo menus, which reverse
        # demo view names, so the test URLconf extends the project's rather
        # than replacing it. With only the one path, every page raises
        # NoReverseMatch before the formset is ever reached.
        base_urlpatterns = import_module(settings.ROOT_URLCONF).urlpatterns
        urlconf = type(
            "_URLConf",
            (),
            {
                "urlpatterns": [
                    path("formset-e2e/<int:pk>/", view_cls.as_view()),
                    *base_urlpatterns,
                ]
            },
        )

        with override_settings(ROOT_URLCONF=urlconf):
            page.goto(f"{live_server.url}/formset-e2e/{product.pk}/")
            start_url = page.url

            total_forms = page.locator('input[name="order_lines-TOTAL_FORMS"]')
            assert total_forms.input_value() == "2"

            # Adding a row inserts a blank row with no reload and increments
            # TOTAL_FORMS.
            page.locator('[x-on\\:click="addRow()"]').click()
            assert page.url == start_url
            assert total_forms.input_value() == "3"
            added_quantity = page.locator('input[name="order_lines-2-quantity"]')
            added_quantity.fill("9")

            # Removing a pre-rendered row hides it with no request. Django's
            # BaseInlineFormSet.get_queryset() orders an unordered queryset by
            # pk, so `removed_existing` (created second) is form-1.
            existing_row = _row_locator(page, "order_lines-1-quantity")
            existing_row.locator('[x-on\\:click="remove()"]').click()
            assert page.url == start_url
            # expect(...) rather than a bare is_visible(): Alpine's x-show
            # applies on the tick after the click, and is_visible() samples the
            # DOM once with no retry. A developer machine wins that race and a
            # CI runner does not, which is how this passed everywhere it ran
            # until it first ran in CI (#171).
            expect(existing_row).to_be_hidden()

            # Removing the row that was just added hides it and sets its
            # DELETE - the one behaviour no server-side test can reach.
            added_row = _row_locator(page, "order_lines-2-quantity")
            added_row.locator('[x-on\\:click="remove()"]').click()
            assert page.url == start_url
            expect(added_row).to_be_hidden()
            assert (
                page.locator('input[name="order_lines-2-DELETE"]').input_value() == "on"
            )

            # By name and value, not by label: the page carries two submits
            # whose accessible names share this prefix.
            page.locator('button[name="default_next"][value="list"]').click()
            page.wait_for_url(lambda url: url != start_url)

        removed_existing_pk = removed_existing.pk
        assert not OrderLine.objects.filter(pk=removed_existing_pk).exists()
        kept.refresh_from_db()
        assert kept.quantity == 7
        assert OrderLine.objects.filter(product=product).count() == 1

    @pytest.mark.django_db
    def test_removing_a_row_gives_its_slot_back_under_the_cap(self, page, live_server):
        product = ProductFactory(name="Capped")
        OrderLineFactory(product=product, quantity=1)
        OrderLineFactory(product=product, quantity=2)
        view_cls = _order_line_view_class(
            MVPUpdateView,
            success_url="/formset-cap/",
            extra=0,
            max_num=2,
        )
        base_urlpatterns = import_module(settings.ROOT_URLCONF).urlpatterns
        urlconf = type(
            "_URLConf",
            (),
            {
                "urlpatterns": [
                    path("formset-cap/<int:pk>/", view_cls.as_view()),
                    *base_urlpatterns,
                ]
            },
        )

        with override_settings(ROOT_URLCONF=urlconf):
            page.goto(f"{live_server.url}/formset-cap/{product.pk}/")
            add = page.locator('[x-on\\:click="addRow()"]')

            assert add.is_disabled(), "two rows against a cap of two"

            _row_locator(page, "order_lines-1-quantity").locator(
                '[x-on\\:click="remove()"]'
            ).click()

            assert not add.is_disabled(), (
                "a removed row must give its slot back, or the set is stuck at "
                "its cap for the rest of the page's life"
            )


class TestFormsetCountersAreNotLocalized:
    @override_settings(USE_THOUSAND_SEPARATOR=True)
    def test_x_data_carries_no_grouped_numbers(self):
        formset = RowFormSet()
        html = render('<c-mvp.form.formset :formset="formset" />', formset=formset)

        x_data = BeautifulSoup(html, "html.parser").find(attrs={"x-data": True})
        assert x_data is not None
        expression = x_data["x-data"]

        assert expression == "mvpFormset(2, 1000)"
        assert "1,000" not in expression

    @override_settings(USE_THOUSAND_SEPARATOR=True)
    def test_total_forms_input_carries_no_grouped_number(self):
        formset = forms.formset_factory(RowForm, can_delete=True, extra=0)(
            initial=[{"name": f"Row {n}"} for n in range(1200)]
        )
        html = render('<c-mvp.form.formset :formset="formset" />', formset=formset)

        total_forms = BeautifulSoup(html, "html.parser").find(
            "input", attrs={"name": "form-TOTAL_FORMS"}
        )
        assert total_forms["value"] == "1200"


class TestFormsetRemoveControlNeedsADeleteField:
    def _formset(self):
        factory = forms.formset_factory(
            RowForm, can_delete=True, can_delete_extra=False, extra=1
        )
        return factory(initial=[{"name": "Alpha"}])

    def test_initial_row_keeps_its_remove_control(self):
        html = render(
            '<c-mvp.form.formset :formset="formset" />', formset=self._formset()
        )
        rows = BeautifulSoup(html, "html.parser").find_all(
            "div", attrs={"x-show": "!removed"}
        )
        assert rows[0].find("button", attrs={"x-on:click": "remove()"}) is not None

    def test_extra_row_without_a_delete_field_offers_no_remove_control(self):
        formset = self._formset()
        html = render('<c-mvp.form.formset :formset="formset" />', formset=formset)
        soup = BeautifulSoup(html, "html.parser")

        delete_inputs = soup.find_all("input", attrs={"name": "form-1-DELETE"})
        assert delete_inputs == []

        rows = soup.find_all("div", attrs={"x-show": "!removed"})
        assert rows[1].find("button", attrs={"x-on:click": "remove()"}) is None

    def test_the_empty_form_template_offers_no_remove_control_either(self):
        html = render(
            '<c-mvp.form.formset :formset="formset" />', formset=self._formset()
        )
        template = BeautifulSoup(html, "html.parser").find("template")
        assert template.find("button", attrs={"x-on:click": "remove()"}) is None


class TestFormsetCounterContract:
    @staticmethod
    def _soup(formset):
        return BeautifulSoup(
            render('<c-mvp.form.formset :formset="formset" />', formset=formset),
            "html.parser",
        )

    def test_the_component_is_registered_in_a_file_not_an_x_data_attribute(self):
        soup = self._soup(RowFormSet())

        expression = soup.find(attrs={"x-data": True})["x-data"]
        assert expression.startswith("mvpFormset(")
        assert "{" not in expression

    def test_counters_seed_from_the_server_side_form_count(self):
        formset = forms.formset_factory(RowForm, can_delete=True, extra=1)(
            initial=[{"name": "Alpha"}, {"name": "Beta"}]
        )
        assert formset.total_form_count() == 3

        expression = self._soup(formset).find(attrs={"x-data": True})["x-data"]
        assert expression == "mvpFormset(3, 1000)"

    def test_total_forms_input_is_bound_to_the_monotonic_counter(self):
        html = render('<c-mvp.form.formset :formset="formset" />', formset=RowFormSet())
        total_forms = BeautifulSoup(html, "html.parser").find(
            "input", attrs={"name": "form-TOTAL_FORMS"}
        )
        assert total_forms[":value"] == "total"


class TestFormsetHeading:
    def test_the_divider_and_default_heading_name_the_model_in_plural(self):
        formset = forms.modelformset_factory(OrderLine, fields=["quantity"])(
            queryset=OrderLine.objects.none()
        )
        html = render('<c-mvp.form.formset :formset="formset" />', formset=formset)

        divider = BeautifulSoup(html, "html.parser").find(class_="divider")
        assert divider is not None
        assert divider.get_text(strip=True) == "Order lines"

    def test_the_title_attribute_wins_over_the_default(self):
        formset = forms.modelformset_factory(OrderLine, fields=["quantity"])(
            queryset=OrderLine.objects.none()
        )
        html = render(
            '<c-mvp.form.formset :formset="formset" title="Add quantities" />',
            formset=formset,
        )

        divider = BeautifulSoup(html, "html.parser").find(class_="divider")
        assert divider.get_text(strip=True) == "Add quantities"

    def test_a_title_set_on_the_formset_is_used_when_no_attribute_is_given(self):
        formset = RowFormSet()
        formset.title = "Add people"
        html = render('<c-mvp.form.formset :formset="formset" />', formset=formset)

        divider = BeautifulSoup(html, "html.parser").find(class_="divider")
        assert divider.get_text(strip=True) == "Add people"

    def test_a_plain_formset_still_gets_its_divider_with_no_heading(self):
        html = render('<c-mvp.form.formset :formset="formset" />', formset=RowFormSet())

        divider = BeautifulSoup(html, "html.parser").find(class_="divider")
        assert divider is not None
        assert divider.get_text(strip=True) == ""

    def test_a_set_that_is_the_whole_page_gets_no_divider(self):
        formset = RowFormSet()
        formset.title = "Add people"
        formset.is_whole_page = True
        html = render('<c-mvp.form.formset :formset="formset" />', formset=formset)

        assert BeautifulSoup(html, "html.parser").find(class_="divider") is None

    def test_a_title_attribute_brings_the_divider_back_on_such_a_set(self):
        formset = RowFormSet()
        formset.is_whole_page = True
        html = render(
            '<c-mvp.form.formset :formset="formset" title="Add people" />',
            formset=formset,
        )

        assert BeautifulSoup(html, "html.parser").find(class_="divider") is not None


class TestFormsetDescription:
    def test_the_description_renders_when_given(self):
        html = render(
            '<c-mvp.form.formset :formset="formset" '
            'description="One row per order." />',
            formset=RowFormSet(),
        )
        assert "One row per order." in html

    def test_nothing_renders_when_it_is_unset(self):
        formset = RowFormSet()
        html = render('<c-mvp.form.formset :formset="formset" />', formset=formset)
        soup = BeautifulSoup(html, "html.parser")

        divider = soup.find(class_="divider")
        assert divider.find_next_sibling("p") is None

    def test_it_still_renders_on_a_set_that_is_the_whole_page(self):
        formset = RowFormSet()
        formset.description = "One row per order."
        formset.is_whole_page = True
        html = render('<c-mvp.form.formset :formset="formset" />', formset=formset)

        assert "One row per order." in html


@pytest.mark.django_db
class TestFormsetRowLabel:
    def test_a_saved_row_shows_the_object(self):
        product = ProductFactory(name="Widget")
        line = OrderLineFactory(product=product, quantity=3)
        formset = forms.modelformset_factory(OrderLine, fields=["quantity"], extra=0)(
            queryset=OrderLine.objects.filter(pk=line.pk)
        )
        html = render('<c-mvp.form.formset :formset="formset" />', formset=formset)

        assert str(line) in html

    def test_an_unsaved_row_is_named_by_its_model_not_by_str(self):
        formset = forms.modelformset_factory(OrderLine, fields=["quantity"], extra=1)(
            queryset=OrderLine.objects.none()
        )
        html = render('<c-mvp.form.formset :formset="formset" />', formset=formset)

        assert "New Order line" in html
        assert "object (None)" not in html

    def test_a_plain_form_gets_no_label(self):
        html = render(
            '<c-mvp.form.formset.row :form="form" />', form=RowFormSet().forms[0]
        )
        soup = BeautifulSoup(html, "html.parser")
        assert soup.find("p", class_="font-semibold") is None

    def test_the_label_attribute_overrides_it(self):
        html = render(
            '<c-mvp.form.formset.row :form="form" label="Line one" />',
            form=RowFormSet().forms[0],
        )
        assert "Line one" in html


class TestFormsetUsesPackagedComponents:
    def _source(self, name):
        return (
            Path(mvp.__path__[0])
            / "templates"
            / "cotton"
            / "mvp"
            / "form"
            / "formset"
            / name
        ).read_text()

    def test_the_rule_is_finer_than_a_divider(self):
        soup = BeautifulSoup(render("<c-mvp.rule />"), "html.parser")

        rule = soup.find("hr")
        assert rule is not None
        assert "divider" not in rule.get("class", []), (
            "daisyUI's divider is a thick line with generous margin; "
            "repeating it between the rows of one set is far too loud"
        )


class TwoFieldRowForm(forms.Form):
    """The shape the tabular layout exists for: a type and a value."""

    kind = forms.CharField(label="Kind")
    value = forms.CharField(label="Value", required=False)


TwoFieldFormSet = forms.formset_factory(TwoFieldRowForm, can_delete=True, extra=2)

HELP_TEXT = "How many units were ordered."


class HelpTextRowForm(forms.Form):
    kind = forms.CharField(label="Kind")
    value = forms.CharField(label="Value", help_text=HELP_TEXT)


HelpTextFormSet = forms.formset_factory(HelpTextRowForm, can_delete=True, extra=2)


def _tabular(formset, **context):
    return render(
        '<c-mvp.form.formset :formset="formset" layout="tabular" />',
        formset=formset,
        **context,
    )


class TestFormsetLayoutDefault:
    def test_default_layout_renders_exactly_what_it_did_before(self):
        assert render(
            '<c-mvp.form.formset :formset="formset" />', formset=TwoFieldFormSet()
        ) == render(
            '<c-mvp.form.formset :formset="formset" layout="stacked" />',
            formset=TwoFieldFormSet(),
        )

    def test_stacked_emits_no_column_tracks(self):
        html = render(
            '<c-mvp.form.formset :formset="formset" />', formset=TwoFieldFormSet()
        )

        assert "grid-template-columns" not in html


class TestFormsetTabularHeadings:
    def test_one_heading_per_visible_field_in_field_order(self):
        soup = BeautifulSoup(_tabular(TwoFieldFormSet()), "html.parser")

        heading_row = soup.select_one("div[style*='grid-template-columns']")
        assert heading_row is not None
        headings = [text.get_text(strip=True) for text in heading_row.select("p")]
        assert headings == ["Kind*", "Value"]

    def test_delete_gets_no_heading_of_its_own(self):
        html = _tabular(TwoFieldFormSet())

        assert "Delete" not in html


class TestFormsetTabularColumnTracks:
    def test_tracks_cover_every_visible_field_plus_the_remove_column(self):
        html = _tabular(TwoFieldFormSet())

        assert "grid-template-columns: repeat(2, minmax(0, 1fr)) auto;" in html

    def test_a_set_that_cannot_delete_reserves_no_trailing_track(self):
        formset = forms.formset_factory(TwoFieldRowForm, can_delete=False, extra=1)()

        html = _tabular(formset)

        assert "grid-template-columns: repeat(2, minmax(0, 1fr));" in html

    def test_the_rows_and_their_headings_use_the_same_tracks(self):
        soup = BeautifulSoup(_tabular(TwoFieldFormSet()), "html.parser")

        tracks = {
            grid["style"] for grid in soup.select("div[style*='grid-template-columns']")
        }
        assert len(tracks) == 1, "a row on different tracks would not line up"

    def test_the_empty_form_template_is_on_the_same_tracks(self):
        soup = BeautifulSoup(_tabular(TwoFieldFormSet()), "html.parser")

        template = soup.find("template")
        assert template.decode_contents().count("grid-template-columns") == 1


class TestFormsetTabularLabels:
    def test_every_field_keeps_its_own_label(self):
        soup = BeautifulSoup(_tabular(TwoFieldFormSet()), "html.parser")

        labelled = {
            label["for"] for label in soup.select("label[for]") if label.get("for")
        }
        assert "id_form-0-kind" in labelled
        assert "id_form-0-value" in labelled

    def test_the_label_is_demoted_rather_than_dropped(self):
        soup = BeautifulSoup(_tabular(TwoFieldFormSet()), "html.parser")

        label = soup.select_one('label[for="id_form-0-kind"]')
        assert "sm:sr-only" in label.get("class", []), (
            "the label must stay available to a screen reader at every width, "
            "and stay drawn below the breakpoint where the row is stacked"
        )

    def test_the_stacked_layout_leaves_labels_alone(self):
        soup = BeautifulSoup(
            render(
                '<c-mvp.form.formset :formset="formset" />', formset=TwoFieldFormSet()
            ),
            "html.parser",
        )

        label = soup.select_one('label[for="id_form-0-kind"]')
        assert "sm:sr-only" not in label.get("class", [])


class CheckboxRowForm(forms.Form):
    kind = forms.CharField(label="Kind")
    active = forms.BooleanField(label="Active", required=False)


CheckboxFormSet = forms.formset_factory(CheckboxRowForm, extra=1)


class TestFormsetTabularCheckbox:
    def test_a_checkbox_is_not_hidden_with_its_label(self):
        # A checkbox is drawn inside its own label, so demoting that label
        # would take the control off the screen with it.
        soup = BeautifulSoup(_tabular(CheckboxFormSet()), "html.parser")

        checkbox = soup.select_one("div.group #id_form-0-active")
        hidden_ancestors = [
            parent
            for parent in checkbox.parents
            if "sm:sr-only" in (parent.get("class") or [])
        ]
        assert hidden_ancestors == []


class TestFormsetTabularHelpText:
    def _formset(self):
        return HelpTextFormSet()

    def test_the_heading_carries_the_columns_help_text(self):
        soup = BeautifulSoup(_tabular(self._formset()), "html.parser")

        heading_row = soup.select_one("div[style*='grid-template-columns']")
        assert HELP_TEXT in heading_row.get_text()

    def test_the_stacked_layout_keeps_help_text_under_every_field(self):
        html = render(
            '<c-mvp.form.formset :formset="formset" />', formset=self._formset()
        )

        # Two extra rows and the empty-form template, and no heading to hold
        # a shared copy — the stacked layout puts it under every control.
        assert html.count(HELP_TEXT) == 3


class TestFormsetTabularRowChrome:
    def test_delete_is_still_a_hidden_input_never_a_column(self):
        html = _tabular(TwoFieldFormSet())

        assert 'name="form-0-DELETE"' in html
        assert 'type="hidden" name="form-0-DELETE"' in html


class TestFormsetTabularErrors:
    def test_a_non_field_error_renders_full_width_above_the_columns(self):
        formset = ErrorRowFormSet(
            {
                "form-TOTAL_FORMS": "1",
                "form-INITIAL_FORMS": "0",
                "form-MIN_NUM_FORMS": "0",
                "form-MAX_NUM_FORMS": "1000",
                "form-0-name": "Widget",
            }
        )
        formset.is_valid()

        soup = BeautifulSoup(_tabular(formset), "html.parser")
        row = soup.select_one("div.group")
        grid = row.select_one("div[style*='grid-template-columns']")
        message = "Something is wrong with this row."

        assert message in row.get_text()
        assert message not in grid.get_text(), (
            "the error belongs to the row, not to one of its columns, "
            "so it sits above the grid rather than inside a cell"
        )


class TestFormsetTabularMachineryIsUnchanged:
    def test_the_management_form_add_control_and_prefix_all_survive(self):
        html = _tabular(TwoFieldFormSet())

        assert 'name="form-TOTAL_FORMS"' in html
        assert "form-__prefix__-kind" in html
        assert "addRow()" in html
        assert "mvpFormset(" in html

    def test_removed_but_not_detached_semantics_survive(self):
        html = _tabular(TwoFieldFormSet())

        assert 'x-show="!removed"' in html
        assert "removed ? 'on' : ''" in html


class LayoutRowForm(forms.Form):
    """A row whose helper lays the field out with a prefix."""

    url = forms.CharField()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(Join(HTML("https://"), "url", label="Link"))


class HelperOnlyRowForm(forms.Form):
    """A row with a helper that sets no layout."""

    url = forms.CharField()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()


class LayoutQuantityRowForm(forms.Form):
    """A row whose helper sets its two fields side by side, one of them a number."""

    name = forms.CharField()
    qty = forms.IntegerField()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(Row("name", "qty"))

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("name") == "clash":
            raise forms.ValidationError("This row clashes with another.")
        return cleaned


LayoutRowFormSet = forms.formset_factory(LayoutRowForm, can_delete=True, extra=1)
LayoutQuantityRowFormSet = forms.formset_factory(LayoutQuantityRowForm, extra=1)
HelperOnlyRowFormSet = forms.formset_factory(
    HelperOnlyRowForm, can_delete=True, extra=1
)


class TestFormsetRowHelperLayout:
    def row_soup(self, formset_class, layout="stacked"):
        form = formset_class().forms[0]
        html = render(
            f'<c-mvp.form.formset.row :form="form" can-delete layout="{layout}" />',
            form=form,
        )
        return BeautifulSoup(html, "html.parser")

    def test_a_row_draws_its_form_through_the_helper_layout(self):
        soup = self.row_soup(LayoutRowFormSet)
        assert "https://" in soup.get_text()
        assert soup.select("input[name='form-0-url']")

    def test_the_layout_does_not_nest_a_form_tag_or_a_csrf_input(self):
        soup = self.row_soup(LayoutRowFormSet)
        assert not soup.find("form")
        assert not soup.select("input[name='csrfmiddlewaretoken']")

    def test_the_row_keeps_its_delete_input_and_remove_control(self):
        soup = self.row_soup(LayoutRowFormSet)
        assert len(soup.select("input[name='form-0-DELETE']")) == 1
        assert soup.select("button[aria-label='Remove']")

    def test_a_tabular_row_with_a_layout_keeps_its_grid_and_trailing_remove_column(
        self,
    ):
        soup = BeautifulSoup(_tabular(LayoutRowFormSet()), "html.parser")

        field = soup.select_one("input[name='form-0-url']")
        grid = field.find_parent(style=re.compile("grid-template-columns"))
        assert "https://" in grid.get_text()
        assert grid.select("button[aria-label='Remove']")

    def test_a_helper_with_no_layout_draws_the_row_as_before(self):
        soup = self.row_soup(HelperOnlyRowFormSet)
        assert "https://" not in soup.get_text()
        assert soup.select("input[name='form-0-url']")

    def bound_row(self, name, qty):
        formset = LayoutQuantityRowFormSet(
            {
                "form-TOTAL_FORMS": "1",
                "form-INITIAL_FORMS": "0",
                "form-0-name": name,
                "form-0-qty": qty,
            }
        )
        formset.is_valid()
        form = formset.forms[0]
        html = render('<c-mvp.form.formset.row :form="form" />', form=form)
        return form, BeautifulSoup(html, "html.parser")

    def test_a_field_error_in_a_layout_row_shows_its_message_and_error_border(self):
        form, soup = self.bound_row("lamp", "x")

        assert form.errors["qty"][0] in soup.get_text()
        assert "input-error" in soup.select_one("input[name='form-0-qty']")["class"]

    def test_a_layout_rows_own_error_is_shown_once(self):
        form, soup = self.bound_row("clash", "1")

        assert soup.get_text().count(form.non_field_errors()[0]) == 1

    def test_a_tabular_layout_rows_own_error_sits_above_its_columns(self):
        formset = LayoutQuantityRowFormSet(
            {
                "form-TOTAL_FORMS": "1",
                "form-INITIAL_FORMS": "0",
                "form-0-name": "clash",
                "form-0-qty": "1",
            }
        )
        formset.is_valid()

        soup = BeautifulSoup(_tabular(formset), "html.parser")
        row = soup.select_one("div.group")
        grid = row.select_one("div[style*='grid-template-columns']")
        message = formset.forms[0].non_field_errors()[0]
        assert message in row.get_text()
        assert message not in grid.get_text()
