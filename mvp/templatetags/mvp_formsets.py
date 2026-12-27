"""Template tags and filters that draw formsets and crispy form cells."""

import copy

from crispy_forms.templatetags.crispy_forms_filters import as_crispy_field
from crispy_forms.utils import render_crispy_form
from django import template
from django.forms import CheckboxInput
from django.forms.formsets import ORDERING_FIELD_NAME
from django.utils.translation import gettext_lazy as _

from .. import utils

register = template.Library()

#: Draws a formset row's helper layout without the template pack's error summary.
ROW_LAYOUT_TEMPLATE = "mvp/formset/row_layout.html"


@register.filter
def formset_row_label(form):
    """Return a human label for one formset row.

    A row usually edits a related object, and the page is much easier to read
    when it says which one. A saved row shows the object's own string; an
    unsaved row has nothing meaningful to show, since ``str()`` on an
    unsaved model gives ``Thing object (None)``, so it is named by its model
    instead.

    Returns an empty string for a plain (non-model) form, which has no
    instance to name.
    """
    instance = getattr(form, "instance", None)
    if instance is None or not hasattr(instance, "_meta"):
        return ""
    if instance.pk:
        return str(instance)
    return _("New %(model)s") % {"model": utils.model_label(instance)}


@register.filter
def formset_label(formset):
    """Return the default heading for a set: its model's plural name.

    Used when the developer sets no title of their own. A plain (non-model)
    formset has no model to name and gets no default.
    """
    model = getattr(formset, "model", None)
    if model is None:
        return ""
    return utils.model_label(model, plural=True)


@register.filter
def formset_rows(formset):
    """Return the set's forms in the order to draw them.

    A set that can order and carries a submission is drawn in the order the
    person left the rows in, so an invalid submission does not put them back
    where they started. A blank or unreadable ``ORDER`` sorts last, and rows
    that tie keep their places. Every other set is drawn as it is.

    Args:
        formset: The formset to draw.

    Returns:
        The forms, as a list.
    """
    forms = list(formset.forms)
    if not (getattr(formset, "can_order", False) and formset.is_bound):
        return forms

    def position(form):
        submitted = formset.data.get(form.add_prefix(ORDERING_FIELD_NAME))
        try:
            return (0, int(submitted))
        except (TypeError, ValueError):
            return (1, 0)

    return sorted(forms, key=position)


@register.filter
def formset_row_keeps_order(form, formset):
    """Return True when a row's ``ORDER`` is written by the browser.

    This is Django's own rule for which rows ``ordered_forms`` reads: a saved
    row, or an extra row that has changed. A blank extra row is left without a
    value, so it stays blank and the set stays valid.

    Args:
        form: One row of the set.
        formset: The set it belongs to.

    Returns:
        Whether the row's ``ORDER`` takes a number.
    """
    # The row's own index, read from its prefix: a view's ``sort_forms`` can
    # move a form to another place in ``formset.forms``.
    index = int(form.prefix.rsplit("-", 1)[1])
    return index < formset.initial_form_count() or form.has_changed()


@register.filter
def formset_columns(formset):
    """Return the fields a tabular set shows as columns, in render order.

    Read from ``empty_form`` rather than a bound form, because it is the one
    form a set always has: an unbound set with no extras has no rows to read
    the columns off, and under ``can_delete_extra=False`` the fields differ
    between initial and extra rows. ``DELETE`` is excluded for the same reason
    a row does not render it as a field — it drives the remove control, which
    gets a column of its own. ``ORDER`` is left out likewise: the browser
    writes it, and the move controls take its place.
    """
    empty_form = getattr(formset, "empty_form", None)
    if empty_form is None:
        return []
    return [
        field
        for field in empty_form.visible_fields()
        if field.name not in {"DELETE", ORDERING_FIELD_NAME}
    ]


@register.filter
def formset_grid_style(formset):
    """Return the ``grid-template-columns`` a tabular set's rows share.

    One equal-width track per column plus a narrow trailing one for the move
    controls when the set can order and one for the remove control, as an
    inline style rather than a utility class because the column
    count is only known at render time and Tailwind emits classes it can find
    as literal text at build time.

    Every row is its own grid rather than the set being one grid with rows
    spanning it: ``minmax(0, 1fr)`` tracks resolve identically across sibling
    grids of the same width, so the columns line up either way, and a row that
    keeps its own box can carry its own hairline, hover state and error line.
    """
    columns = formset_columns(formset)
    if not columns:
        return ""
    tracks = f"repeat({len(columns)}, minmax(0, 1fr))"
    if getattr(formset, "can_order", False):
        tracks = f"{tracks} auto"
    if getattr(formset, "can_delete", False):
        tracks = f"{tracks} auto"
    return f"grid-template-columns: {tracks};"


@register.filter
def as_crispy_cell(field):
    """Render one field for a tabular row: the same control, label demoted.

    Goes through crispy's own filter rather than a copy of its template, so a
    cell's control stays identical to the same field on a single form. One
    presentation argument differs:

    ``sm:sr-only`` keeps the label in the document at every width — it is what
    names the input to a screen reader, and a column header does not, because
    nothing associates the two. It only stops being drawn once the layout is
    wide enough for the header row to carry the name for sighted readers.

    A checkbox keeps its label drawn at every width: the template pack draws
    the checkbox inside its label, so hiding one hides the other.
    """
    if isinstance(field.field.widget, CheckboxInput):
        return as_crispy_field(field)
    return as_crispy_field(field, label_class="sm:sr-only")


@register.filter
def as_crispy_layout(form):
    """Render a row's form through its form helper's layout, or return ``""``.

    A row whose form has a helper with a ``layout`` is drawn through that layout,
    so a prefixed input or a grouped set of fields looks the same in a row as it
    does on a form of its own. A form with no helper, or a helper with no layout,
    returns an empty string and the row draws its fields one by one.

    The helper is copied before it is changed, because it belongs to the form.
    The copy drops the ``<form>`` tag and the CSRF input, which the page already
    carries, and is drawn without the pack's error summary, which the row draws
    itself above its fields. ``form_show_errors`` stays as the form set it,
    because the pack uses that one switch for each field's message and error
    border as well as the summary.
    """
    helper = getattr(form, "helper", None)
    if helper is None or not getattr(helper, "layout", None):
        return ""
    helper = copy.copy(helper)
    helper.form_tag = False
    helper.disable_csrf = True
    helper.template = ROW_LAYOUT_TEMPLATE
    return render_crispy_form(form, helper)


@register.filter
def any_multipart(formsets):
    """Return True when any set in the list needs multipart encoding.

    The form component decides the page's encoding from the parent form and
    every set together, and emits one attribute however many of them need it.
    Testing each set inside the tag instead would write the attribute once per
    multipart set, which browsers accept and the markup contract does not.
    """
    return any(formset.is_multipart() for formset in formsets or [])
