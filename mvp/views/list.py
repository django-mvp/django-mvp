"""List views, which take their search, sort and filters from one filterset."""

import copy
import warnings
from numbers import Number
from typing import Any, NamedTuple

from crispy_forms.layout import Layout
from django import forms
from django.core.exceptions import ImproperlyConfigured
from django.db.models import BLANK_CHOICE_DASH, Model, QuerySet
from django.utils import formats
from django.utils.cache import patch_vary_headers
from django.utils.choices import flatten_choices
from django.utils.functional import Promise
from django.utils.translation import gettext_lazy as _
from django.views.generic import ListView
from django_filters import (
    BooleanFilter,
    CharFilter,
    ChoiceFilter,
    ModelChoiceFilter,
    ModelMultipleChoiceFilter,
    MultipleChoiceFilter,
)
from django_filters.filterset import filterset_factory
from django_filters.views import FilterMixin
from mvp_forms.layout import ToolbarItem

from ..filters import SearchFilter, SortFilter
from ..utils import model_label
from ..warnings import MVPDeprecationWarning
from .base import BaseTemplateNameMixin, PageMixin
from .detail import CRUDDirectoryMixin


class FilterPlacement(NamedTuple):
    """Where a filter layout puts every field of a filterset.

    Attributes:
        toolbar_items: The layout's top-level toolbar objects, in order, with the
            search and the sort taken out.
        panel_layout: Everything else, followed by every field the layout never
            names, as a ``Layout`` the filter panel draws.
        toolbar_names: The fields the toolbar objects hold, in order.
        panel_names: The fields the panel draws, in order.
    """

    toolbar_items: list[Any]
    panel_layout: Layout
    toolbar_names: list[str]
    panel_names: list[str]


class FilterContextMixin:
    """Publish the state of the list's filterset to the page.

    The one place filter state is computed. A no-op unless the context holds
    a filterset as ``filter``, which ``MVPListViewMixin`` puts there.

    A ``SortFilter`` orders the list and never narrows it, so it is never an
    applied filter and neither clear action removes it. A ``SearchFilter`` is
    an applied filter like any other, labelled by its own label.

    Context (only when a filterset is present):
        applied_filters (dict): Field name to value, for filters actually set.
        applied_filter_count (int): ``len(applied_filters)``.
        clear_filters_url (str): Present only when at least one filter is
            applied. The current URL with the filterset's own fields removed,
            except the sort.
        sort_label (str): The label of the chosen sort option, or ``""``.
        toolbar_fields (list[dict]): The fields ``toolbar_filters`` names, in
            that order and each once, as ``get_toolbar_field()`` describes
            them. The sort is never among them. Empty with a layout.
        toolbar_sort (dict | None): The sort, described the same way. The page
            draws it at the end of the row. With a layout it is the filterset's
            sort; without one, the sort ``toolbar_filters`` names.
        toolbar_search (dict | None): The search, described the same way.
        toolbar_items (list): With a layout, its top-level toolbar objects in
            order, drawn with ``{% mvp_filter_layout %}``. Absent without one.
        panel_layout (Layout | None): With a layout, everything it leaves to the
            filter panel, then every field it never names. ``None`` when the
            panel has no field, and without a layout.
        toolbar_applied (int): How many of the toolbar's fields, the search
            aside, are applied filters or carry an error, so the filter row is
            drawn open to show it.
        filter_row (bool): Whether the toolbar holds any item besides the search
            and the sort.
        toolbar_collapsible (bool): The view's ``toolbar_collapsible``.
        toolbar_wrap (bool): The view's ``toolbar_wrap``.
        panel_fields (list[BoundField]): Every field the toolbar does not draw,
            for the filter panel, and the fields of ``panel_layout`` with a layout.
            Each widget carries ``form="filterForm"``, so
            the field joins the toolbar's form from outside it.
        panel_applied_count (int): How many of the panel's fields are applied
            filters — the panel button's badge.
        clear_panel_url (str): Present only when a panel field is applied. The
            current URL with the panel's fields and the page number removed;
            the toolbar's fields and the sort, wherever it is drawn, are kept.

    Override hooks:
        get_active_filters(): Return the filters that are actually set.
        get_filter_params(): Return the query parameters one filter reads.
        get_filter_label(): Return the words that name one filter.
        get_filter_display(): Return one filter's value as the reader set it.
        get_clear_filters_url(): Return the URL with every filter removed.
        get_sort_label(): Return the label of the chosen sort option.
        get_toolbar_field(): Describe one field the way the toolbar draws it.
    """

    def get_context_data(self, **kwargs):
        """Add the applied filters and a clear-filters URL when a filterset exists."""
        context = super().get_context_data(**kwargs)
        filterset = context.get("filter", None)
        if filterset is None:
            return context

        active = self.get_active_filters(filterset)
        context["applied_filters"] = active
        context["applied_filter_count"] = len(active)
        if active:
            context["clear_filters_url"] = self.get_clear_filters_url(filterset)
        context["sort_label"] = self.get_sort_label(filterset)

        layout = self.get_filter_layout(filterset)
        if layout is None:
            toolbar_names = self.get_toolbar_names(filterset)
            fields = [self.get_toolbar_field(filterset, n) for n in toolbar_names]
            context["toolbar_fields"] = [f for f in fields if f["kind"] != "sort"]
            context["toolbar_sort"] = next(
                (f for f in fields if f["kind"] == "sort"), None
            )
            context["toolbar_search"] = next(
                (f for f in fields if f["kind"] == "search"), None
            )
            panel_names = [n for n in filterset.form.fields if n not in toolbar_names]
            panel_layout = None
            filter_row = any(f["kind"] not in ("search", "sort") for f in fields)
            if toolbar_names:
                warnings.warn(
                    "toolbar_filters is deprecated, use ToolbarInline and "
                    "ToolbarDropdown in the filter form's layout.",
                    MVPDeprecationWarning,
                    stacklevel=2,
                )
        else:
            placement = self.get_filter_placement(filterset, layout)
            toolbar_names = placement.toolbar_names
            panel_names = placement.panel_names
            panel_layout = placement.panel_layout if panel_names else None
            context["toolbar_items"] = placement.toolbar_items
            context["toolbar_fields"] = []
            context["toolbar_search"] = self.get_fixed_field(filterset, SearchFilter)
            context["toolbar_sort"] = self.get_fixed_field(filterset, SortFilter)
            filter_row = bool(toolbar_names)
            if getattr(self, "toolbar_filters", ()):
                warnings.warn(
                    "toolbar_filters is ignored because the filter form has a layout.",
                    MVPDeprecationWarning,
                    stacklevel=2,
                )
        context["panel_layout"] = panel_layout
        context["filter_row"] = filter_row
        context["toolbar_collapsible"] = getattr(self, "toolbar_collapsible", True)
        context["toolbar_wrap"] = getattr(self, "toolbar_wrap", False)
        context["toolbar_applied"] = len(
            [
                n
                for n in toolbar_names
                if (n in active or n in filterset.form.errors)
                and not isinstance(filterset.filters.get(n), SearchFilter)
            ]
        )
        for name in panel_names:
            filterset.form.fields[name].widget.attrs["form"] = "filterForm"
        context["panel_fields"] = [filterset.form[n] for n in panel_names]
        panel_active = [n for n in active if n in panel_names]
        context["panel_applied_count"] = len(panel_active)
        if panel_active:
            params = [
                p
                for n in panel_names
                if not isinstance(filterset.filters.get(n), SortFilter)
                for p in self.get_filter_params(filterset, n)
            ]
            context["clear_panel_url"] = self.get_url_without(*params)  # type: ignore[attr-defined]
        return context

    def get_filter_layout(self, filterset: Any) -> Any:
        """Return the layout that says where every filter goes, or ``None``.

        The filter form's own layout wins; ``filter_layout`` on the view serves a
        filterset whose form has none. Only the layout is read: the helper's other
        settings do not apply on the list page.

        Args:
            filterset: The django-filter ``FilterSet`` from the context.

        Returns:
            The form's ``helper.layout`` when it has one, else the view's
            ``filter_layout``, else ``None``.
        """
        helper = getattr(filterset.form, "helper", None)
        layout = getattr(helper, "layout", None)
        if layout is not None:
            return layout
        return getattr(self, "filter_layout", None)

    @staticmethod
    def layout_without(obj: Any, names: Any) -> Any:
        """Return a copy of a layout object with some fields taken out.

        The names go from every ``fields`` list at any depth. A nested piece the
        removal leaves with no field goes too. The original is untouched.

        Args:
            obj: A crispy layout object, such as a ``Layout`` or a ``Fieldset``.
            names: The field names to remove.

        Returns:
            The trimmed copy.
        """
        trimmed = copy.deepcopy(obj)
        FilterContextMixin.strip_names(trimmed, set(names))
        return trimmed

    @staticmethod
    def strip_names(obj: Any, names: set[str]) -> None:
        """Remove ``names`` from ``obj`` and the pieces inside it, in place.

        A piece left holding no field once the names are gone is dropped. A piece
        that never held one, such as an ``HTML`` block, is kept.

        Args:
            obj: A crispy layout object, or anything a layout may hold.
            names: The field names to remove.
        """
        kept = []
        for child in getattr(obj, "fields", []):
            if isinstance(child, str):
                if child not in names:
                    kept.append(child)
                continue
            held = bool(Layout(child).get_field_names())
            FilterContextMixin.strip_names(child, names)
            if held and not Layout(child).get_field_names():
                continue
            kept.append(child)
        if hasattr(obj, "fields"):
            obj.fields = kept

    def get_filter_placement(self, filterset: Any, layout: Any) -> FilterPlacement:
        """Say where a layout puts every field of the filterset.

        Top-level ``ToolbarItem`` objects are the toolbar's, in order. Everything
        else in the layout is the panel's, arranged as the layout arranges it, and
        so is every field the layout never names. The search and the sort keep
        their fixed places and are taken out of every piece. A name in
        ``dropped_filters`` is skipped.

        Args:
            filterset: The django-filter ``FilterSet`` from the context.
            layout: The layout from ``get_filter_layout()``.

        Returns:
            Where the toolbar and the panel get each field.

        Raises:
            ImproperlyConfigured: The layout names a field the filterset lacks, or
                holds a field more than once.
        """
        form = filterset.form
        view = self.__class__.__name__
        dropped = set(getattr(self, "dropped_filters", ()))
        fixed = {
            name
            for name, flt in filterset.filters.items()
            if isinstance(flt, (SearchFilter, SortFilter))
        }
        wheres: dict[str, list[str]] = {}
        for index, piece in enumerate(layout.fields, start=1):
            where = (
                f"toolbar item {index}"
                if isinstance(piece, ToolbarItem)
                else "the panel"
            )
            for pointer in Layout(piece).get_field_names():
                wheres.setdefault(pointer.name, []).append(where)
        for name, places in wheres.items():
            if name not in form.fields and name not in dropped:
                raise ImproperlyConfigured(
                    f"The filter layout of {view} names {name!r}, which "
                    f"{filterset.__class__.__name__} has no field for."
                )
            if len(places) > 1:
                raise ImproperlyConfigured(
                    f"The filter layout of {view} holds {name!r} twice, in "
                    f"{' and in '.join(places)}. A field is drawn in one place."
                )

        removed = fixed | dropped
        toolbar_items = []
        panel_pieces = []
        for piece in layout.fields:
            if isinstance(piece, str):
                if piece not in removed:
                    panel_pieces.append(piece)
                continue
            held = bool(Layout(piece).get_field_names())
            trimmed = self.layout_without(piece, removed)
            if held and not Layout(trimmed).get_field_names():
                continue
            if isinstance(piece, ToolbarItem):
                toolbar_items.append(trimmed)
            else:
                panel_pieces.append(trimmed)

        toolbar_names = [
            name for item in toolbar_items for name in item.held_names(form)
        ]
        panel_layout = Layout(*panel_pieces)
        panel_names = [
            pointer.name
            for pointer in panel_layout.get_field_names()
            if pointer.name in form.fields
        ]
        named = set(wheres)
        for name in form.fields:
            if name not in named and name not in removed:
                panel_layout.fields.append(name)
                panel_names.append(name)
        return FilterPlacement(toolbar_items, panel_layout, toolbar_names, panel_names)

    def get_fixed_field(self, filterset: Any, kind: type) -> dict[str, Any] | None:
        """Describe the filterset's search or sort the way the toolbar draws it.

        Args:
            filterset: The django-filter ``FilterSet`` from the context.
            kind: ``SearchFilter`` or ``SortFilter``.

        Returns:
            ``get_toolbar_field()`` of the first filter of that class the form
            has, or ``None``.
        """
        for name, flt in filterset.filters.items():
            if isinstance(flt, kind) and name in filterset.form.fields:
                return self.get_toolbar_field(filterset, name)
        return None

    def get_toolbar_names(self, filterset: Any) -> list[str]:
        """Return the names of the fields the toolbar draws, each once.

        A name a subclass dropped from its filterset (listed on
        ``dropped_filters``) is skipped.

        Args:
            filterset: The django-filter ``FilterSet`` from the context.

        Returns:
            The names in ``toolbar_filters``, in that order, duplicates dropped.

        Raises:
            ImproperlyConfigured: A name is not a field of the filterset.
        """
        dropped = getattr(self, "dropped_filters", ())
        names = [
            name
            for name in dict.fromkeys(getattr(self, "toolbar_filters", ()))
            if name not in dropped
        ]
        for name in names:
            if name not in filterset.form.fields:
                raise ImproperlyConfigured(
                    f"{self.__class__.__name__}.toolbar_filters names {name!r}, "
                    f"which {filterset.__class__.__name__} has no field for."
                )
        return names

    def get_toolbar_field(self, filterset: Any, name: str) -> dict[str, Any]:
        """Describe one filterset field the way the toolbar draws it.

        Override to draw a filter class the toolbar does not cover: return a
        dict with a ``kind`` of your own and draw it in your template.

        A filter whose widget is not its field's default is drawn by that
        widget, as it is. It gains the daisyUI class of its control, and an
        ``aria-label`` of the filter's label, unless it has its own.

        Args:
            filterset: The django-filter ``FilterSet`` from the context.
            name: The field's name on the filterset.

        Returns:
            ``name``, ``label`` and ``kind``, one of ``widget`` (with
            ``bound``), ``search`` or ``text`` (with ``value``), ``sort`` (with
            ``value`` and ``choices``), ``choice`` (with ``value``, ``choices``
            and ``empty_label``), ``multichoice`` (with ``choices``) or
            ``toggle`` (with ``checked``). Each choice is ``(key, label,
            selected)``, without the empty choice. ``empty_label`` names the
            item that clears the filter: the filter's own ``empty_label``,
            "Any" where the filter left it at the default dashes, or ``None``
            where the filter has no empty choice.

        Raises:
            ImproperlyConfigured: The toolbar cannot draw the filter.
        """
        flt = filterset.filters[name]
        bound = filterset.form[name]
        item: dict[str, Any] = {"name": name, "label": str(bound.label)}
        widget = bound.field.widget
        value = bound.value()

        if type(widget) is not type(bound.field).widget and not isinstance(
            flt, SortFilter
        ):
            control = "select" if isinstance(widget, forms.Select) else "input"
            widget.attrs.setdefault("class", f"{control} w-full")
            widget.attrs.setdefault("aria-label", item["label"])
            item.update(kind="widget", bound=bound)
        elif isinstance(flt, SearchFilter):
            item.update(kind="search", value=value or "")
        elif isinstance(flt, CharFilter):
            item.update(kind="text", value=value or "")
        elif isinstance(flt, BooleanFilter):
            item.update(kind="toggle", checked=value is True)
        elif isinstance(flt, (MultipleChoiceFilter, ModelMultipleChoiceFilter)):
            chosen = [str(v) for v in value or []]
            item.update(kind="multichoice", choices=self._choices(bound, chosen))
        elif isinstance(flt, SortFilter):
            current = "" if value is None else str(value)
            item.update(
                kind="sort", value=current, choices=self._choices(bound, [current])
            )
        elif isinstance(flt, (ChoiceFilter, ModelChoiceFilter)):
            current = "" if value is None else str(value)
            item.update(
                kind="choice",
                value=current,
                choices=self._choices(bound, [current]),
                empty_label=self.empty_choice_label(bound),
            )
        else:
            raise ImproperlyConfigured(
                f"{self.__class__.__name__}.toolbar_filters names {name!r}, a "
                f"{flt.__class__.__name__} the toolbar cannot draw. Leave it in "
                "the filter panel."
            )
        return item

    @staticmethod
    def empty_choice_label(bound: Any) -> str | None:
        """Return the words for a choice field's empty item, or ``None`` for none.

        The dashes Django and django-filter put on an empty choice by default
        stand in for words a select box has no room for, so they become "Any".

        Args:
            bound: The field's bound field.

        Returns:
            The field's ``empty_label``, "Any" in place of the default dashes,
            or ``None`` when the field offers no empty choice.
        """
        label = getattr(bound.field, "empty_label", "")
        if label is None:
            return None
        if not label or str(label) == BLANK_CHOICE_DASH[0][1]:
            return str(_("Any"))
        return str(label)

    @staticmethod
    def _choices(bound: Any, chosen: list[str]) -> list[tuple[str, str, bool]]:
        """Return a choice field's choices as the toolbar lists them.

        Args:
            bound: The field's bound field.
            chosen: The keys the request chose.

        Returns:
            ``(key, label, selected)`` for each choice but the empty one.
        """
        out: list[tuple[str, str, bool]] = []
        pairs: Any = flatten_choices(bound.field.choices)
        for raw_key, label in pairs:
            key = "" if raw_key is None else str(getattr(raw_key, "value", raw_key))
            if key:
                out.append((key, str(label), key in chosen))
        return out

    def get_active_filters(self, filterset: Any):
        """Return the subset of the filterset's fields that are actually set.

        ``None`` and empty values (an empty string, list or queryset) are what
        an untouched filter field cleans to, so they are not applied filters
        and are dropped here. A number is always kept: ``0`` is a real choice.
        So is the ``False`` of a ``BooleanFilter`` the request named: only a
        chosen "No" gives one. Any other ``False`` is dropped.

        Args:
            filterset: The django-filter ``FilterSet`` from the context.

        Returns:
            Field name to cleaned value, for each filter that is set.
        """
        active: dict[str, Any] = {}
        if not hasattr(filterset.form, "cleaned_data"):
            return active

        for name, value in filterset.form.cleaned_data.items():
            if isinstance(filterset.filters.get(name), SortFilter):
                continue
            if value is None:
                continue
            if value is False and not self._is_chosen_no(filterset, name):
                continue
            if not isinstance(value, Number) and not value:
                continue
            active[name] = value

        return active

    def _is_chosen_no(self, filterset: Any, name: str) -> bool:
        """Return whether a ``False`` came from a "No" the request chose.

        A checkbox cleans to ``False`` when it is absent, so only a
        ``BooleanFilter`` whose parameter is in the request counts. A filter
        drawn as a checkbox has no "No" to choose: unticked is not applied,
        whatever its parameter says.

        Args:
            filterset: The django-filter ``FilterSet`` from the context.
            name: The filter's name on the filterset.

        Returns:
            ``True`` for a ``BooleanFilter`` the request carries a value for.
        """
        if not isinstance(filterset.filters.get(name), BooleanFilter):
            return False
        if isinstance(filterset.form.fields[name].widget, forms.CheckboxInput):
            return False
        data = filterset.data or {}
        return any(param in data for param in self.get_filter_params(filterset, name))

    def get_clear_filters_url(self, filterset: Any):
        """Return the current URL with the filterset's fields removed, but not the sort.

        The sort orders the list rather than narrowing it, so clearing the
        filters keeps it. Pagination is reset, since the cleared result set may
        not have as many pages.

        Args:
            filterset: The django-filter ``FilterSet`` from the context.

        Returns:
            The current path, with the remaining query string when there is one.
        """
        params = [
            param
            for name in filterset.form.fields
            if not isinstance(filterset.filters.get(name), SortFilter)
            for param in self.get_filter_params(filterset, name)
        ]
        return self.get_url_without(*params)  # type: ignore[attr-defined]

    def get_sort_label(self, filterset: Any) -> str:
        """Return the label of the sort option the request chose.

        Args:
            filterset: The django-filter ``FilterSet`` from the context.

        Returns:
            The chosen option's label, or ``""`` when the filterset has no
            sort, or none was chosen, or the address named an unknown one.
        """
        cleaned = getattr(filterset.form, "cleaned_data", {})
        for name, flt in filterset.filters.items():
            if isinstance(flt, SortFilter) and cleaned.get(name):
                labels = {key: label for key, label, _columns in flt.options}
                return str(labels.get(cleaned[name], ""))
        return ""

    def get_filter_params(self, filterset: Any, name: str) -> list[str]:
        """Return the query parameters one filter reads its value from.

        Most filters read one parameter, named after the filter. A filter
        drawn with several inputs, such as a range, reads one per input.

        Args:
            filterset: The django-filter ``FilterSet`` from the context.
            name: The filter's name on the filterset.

        Returns:
            The parameter names, in the order the inputs are drawn.
        """
        if not isinstance(filterset.form.fields[name].widget, forms.MultiWidget):
            return [name]
        widget: Any = filterset.form.fields[name].widget
        if hasattr(widget, "suffixed"):
            return [widget.suffixed(name, suffix) for suffix in widget.suffixes]
        return [f"{name}{suffix}" for suffix in widget.widgets_names]

    def get_filter_label(self, filterset: Any, name: str) -> str:
        """Return the words that name one filter to the reader.

        Args:
            filterset: The django-filter ``FilterSet`` from the context.
            name: The filter's name on the filterset.

        Returns:
            The label of the filter's form field.
        """
        return filterset.form[name].label

    def get_filter_display(self, filterset: Any, name: str, value: Any) -> str:
        """Return one applied filter's value in the words the reader chose.

        A choice is shown by its label and a related record by its string
        form, never by the stored key. A range is shown by its bounds.

        Args:
            filterset: The django-filter ``FilterSet`` from the context.
            name: The filter's name on the filterset.
            value: The filter's cleaned value.

        Returns:
            The value as text.
        """
        if isinstance(value, slice):
            if value.start is None:
                return _("up to %(stop)s") % {"stop": formats.localize(value.stop)}
            if value.stop is None:
                return _("%(start)s or more") % {"start": formats.localize(value.start)}
            return _("%(start)s to %(stop)s") % {
                "start": formats.localize(value.start),
                "stop": formats.localize(value.stop),
            }

        if isinstance(value, (list, tuple, QuerySet)):
            return ", ".join(
                self.get_filter_display(filterset, name, item) for item in value
            )

        if isinstance(value, bool):
            return str(_("Yes") if value else _("No"))

        field = filterset.form.fields[name]
        if isinstance(value, Model) or not isinstance(field, forms.ChoiceField):
            return str(formats.localize(value))

        choices: Any = field.choices
        pairs: Any = flatten_choices(choices)
        labels = {str(key): label for key, label in pairs}
        return str(labels.get(str(value), value))


# Settings list views used to read, with the filter on a filterset that replaces each.
REMOVED_SETTINGS = {
    "search_fields": "SearchFilter",
    "max_search_words": "SearchFilter",
    "get_search_fields": "SearchFilter",
    "order_by": "SortFilter",
    "get_order_by_choices": "SortFilter",
}


class MVPListViewMixin(
    BaseTemplateNameMixin,
    FilterContextMixin,
    CRUDDirectoryMixin,
    PageMixin,
):
    """Foundation mixin for paginated list pages that take their search, sort and filters from a filterset.

    Composes ``BaseTemplateNameMixin``, ``FilterContextMixin``, ``CRUDDirectoryMixin``, and
    ``PageMixin`` into a single base class. Subclass this directly (instead of ``MVPListView``)
    when you need to compose with another base class, such as a table view's. The mixin builds
    its own filterset, so it refuses django-filter's ``FilterView``, and it refuses the removed
    ``search_fields``, ``max_search_words``, ``order_by``, ``get_search_fields`` and
    ``get_order_by_choices`` when the class is defined.

    The mixin limits CRUD URL injection to the create action only (``directory = ["create"]``).
    Detail, update, and delete URLs belong on object pages, not list pages.

    Config:
        base_template_name (str): Fallback template. Default: ``"list_view.html"``.
        list_item_template (str | None): Explicit path to the partial template for each item.
            When ``None`` (the default), the path is derived from the model's app label and
            model name: ``"<app_label>/<model_name>_list_item.html"``.
        grid (dict): Responsive grid breakpoint dict passed through to context unchanged
            as ``grid_config``. Default: ``{}``.
        empty_state_heading (str | None): Heading shown when the queryset is empty.
            Default: ``_("There's nothing here yet")``.
        empty_state_message (str | None): Body text shown when the queryset is empty and the
            user may create a record. A user who may not sees the heading alone, since the
            message exists to point at the create button. Set to ``None`` to suppress the
            paragraph for everyone. Default: translated library string.
        page_title (str | Promise): Overrides the model-derived page title. When falsy, the
            title falls back to the model's plural name from ``model_label``.
        filterset_class (type[FilterSet] | None): The filterset every search, sort and filter
            comes from. Declare the search with ``mvp.filters.SearchFilter`` and the sort with
            ``mvp.filters.SortFilter``. Default: ``None``.
        filterset_fields (list[str] | None): Model field names django-filter generates a
            filterset from when ``filterset_class`` is unset. Default: ``None``.
        toolbar_filters (list[str]): The filterset fields drawn in the toolbar, in this order;
            the sort among them is drawn at the end of the row. Every other field is drawn
            in the filter panel. Default: ``[]``.
        filter_layout (Layout | None): Where every filter goes, for a filterset whose
            form has no layout of its own: top-level ``ToolbarInline`` and
            ``ToolbarDropdown`` objects are the toolbar's, everything else is the filter
            panel's. A layout on the filterset's form wins. Default: ``None``.
        toolbar_collapsible (bool): Whether the filter row folds away on a phone while
            nothing in it is applied. Default: ``True``.
        toolbar_wrap (bool): Whether the filter row wraps onto more lines in place of
            scrolling sideways. Default: ``False``.
        create_form_class (type[Form] | None): Django form class for inline object creation
            in a modal. When ``None`` (the default), inline create is disabled. When set, the
            mixin injects an unbound form instance into context as ``create_form`` (if the user
            has create permission). Default: ``None``.
        create_modal_title (str | None): Override the modal title for inline create. When
            ``None`` (the default), auto-derives as ``"Add <verbose_name>"`` (e.g. "Add Product").
            Default: ``None``.
        list_region_id (str): The id of the region a filter, a chip, a column heading or the
            pager swaps in place with htmx. Default: ``"mvp-list"``.
        filter_panel_attrs (dict): The attributes of the filter panel's ``<c-mvp.page.side>``
            (``position``, ``align``, ``width``, ``breakpoint``, ``collapse``). A subclass's
            dict replaces the default whole. Default: ``{"position": "end"}``. The
            panel aligns with the content at the end and with the title at the start, unless
            ``align`` is set.
        filter_panel_id (str): The id of the filter panel's root element, which the toolbar's
            button opens and every list update refreshes. Default: ``"filters"``.
        partial_base_template (str): What the page extends in place of ``base.html`` when
            htmx asks for the region alone. Default: ``"mvp/partial.html"``.

    Override hooks:
        get_list_item_template(): Return the item partial path; override for full control.
        get_empty_state_heading(): Return the empty-state heading string (or ``None``).
        get_empty_state_message(): Return the empty-state message string (or ``None``).
        get_grid_config(): Return the grid breakpoint dict passed to context.
        get_page_title(): Return the page title; falls back to the model's plural name.
        get_breadcrumbs(): Return the breadcrumb list. Default is empty: a list is
            usually at the top of the site's navigation.
        get_filterset_class(): Return the filterset class, declared or generated.
        get_filterset(): Return this request's filterset, built once.
        get_create_form(): Instantiate and return the create form, or ``None`` if not configured.
            Default implementation returns ``self.create_form_class()`` (unbound). Override to pass
            additional kwargs (e.g. request, user, initial data).
        get_result_count(): Return how many records the list holds across every page.
        get_refinements(): Return what is narrowing the list: each applied filter, the search
            among them.
        get_url_without(): Return the current URL with the named query parameters removed.
        is_region_request(): Return whether htmx asked for the list region alone.

    Context (always injected):
        result_count (int): How many records the list holds across every page, after the
            search and filters are applied.
        refinements (list[dict]): What is narrowing the list: each applied filter of the
            filterset, a search among them, in the filterset's order. The sort is never one.
            Each entry has ``kind`` (``"filter"``), ``name``, ``label``, ``value`` and
            ``remove_url``, the URL that removes that one entry and keeps the rest. Empty
            when nothing is applied.
        clear_refinements_url (str): Present only when ``refinements`` is not empty. The
            current URL with the search and every filter removed. The sort is kept.
        list_item_template (str): Resolved partial template path.
        empty_state (dict): ``{"heading": str | None, "message": str | None}``.
        grid_config (dict): Grid breakpoint configuration (may be empty).
        directory (dict): CRUD URLs; only ``create_url`` is injected (when permitted).
        page (dict): PageMixin metadata — ``title``, ``title_args``, ``icon``, ``class``,
            ``breadcrumbs``.
        create_form (Form): Unbound form instance for inline create modal (only when
            ``create_form_class`` is set and ``show_create_action`` is ``True``).
        create_modal_title (str): Resolved modal title for inline create (only when
            ``create_form`` is also injected).
        filter / filterset (FilterSet): The request's filterset, under both names, only when
            the view has one.
        list_region_id (str): The id of the region swapped in place.
        filter_panel_attrs / filter_panel_id: The filter panel's attributes and root id.
        page_base_template (str): ``partial_base_template``, only when the request asked for
            the region alone.
        applied_filters / applied_filter_count / clear_filters_url / sort_label: Injected by
            ``FilterContextMixin`` when the view has a filterset — see there.

    Example::

        from django.views.generic import ListView
        from mvp.views.list import MVPListViewMixin


        class ProductListView(MVPListViewMixin, ListView):
            model = Product
            filterset_class = ProductFilter
            list_item_template = "shop/product_card.html"
    """

    base_template_name = "list_view.html"
    directory = ["create"]
    list_item_template = None
    grid: dict = {}
    empty_state_heading: str | Promise | None = _("There's nothing here yet")
    empty_state_message: str | Promise | None = _(
        "You haven't added any records yet. Click the button below to get started."
    )
    create_form_class = None
    create_modal_title = None
    filterset_class = None
    filterset_fields = None
    toolbar_filters: list[str] = []
    filter_layout = None
    toolbar_collapsible = True
    toolbar_wrap = False
    list_region_id = "mvp-list"
    filter_panel_attrs: dict = {"position": "end"}
    filter_panel_id = "filters"
    partial_base_template = "mvp/partial.html"

    def __init_subclass__(cls, **kwargs):
        """Refuse a removed search or sort setting, or ``FilterView``, as the class is defined.

        Checking here rather than on a request means Django raises while
        importing the module that declares the view, naming what to move.

        Raises:
            ImproperlyConfigured: The class declares a removed setting, or also
                inherits django-filter's ``FilterMixin``.
        """
        super().__init_subclass__(**kwargs)
        for name, replacement in REMOVED_SETTINGS.items():
            if name.startswith("get_"):
                found = hasattr(cls, name)
            else:
                found = bool(getattr(cls, name, None))
            if found:
                raise ImproperlyConfigured(
                    f"{cls.__name__} declares {name!r}, which list views no "
                    f"longer read. Declare a {replacement} from mvp.filters on "
                    "the view's filterset and set filterset_class."
                )
        if issubclass(cls, FilterMixin):
            raise ImproperlyConfigured(
                f"{cls.__name__} composes django-filter's FilterView, but a list "
                "view builds its own filterset. Drop FilterView and set "
                "filterset_class (or filterset_fields) on the view."
            )

    def get_filterset_class(self):
        """Return the filterset class the list takes its search, sort and filters from.

        Returns:
            ``filterset_class`` when set, else a filterset django-filter
            generates from ``filterset_fields``, else ``None``.
        """
        if self.filterset_class is not None:
            return self.filterset_class
        if self.filterset_fields:
            return filterset_factory(
                self.get_model_class(), fields=self.filterset_fields
            )
        return None

    def get_filterset(self, filterset_class=None):
        """Return this request's filterset, built on the first call.

        The filterset narrows the view's own queryset, the one the list would
        show unfiltered, so a value the request carries for one filter that the
        filter cannot accept is dropped for that filter alone.

        Args:
            filterset_class: The class to build. Defaults to
                ``get_filterset_class()``; the signature matches
                django-filter's ``FilterMixin.get_filterset``.

        Returns:
            The bound filterset, or ``None`` when the view has none.
        """
        if not hasattr(self, "_filterset"):
            filterset_class = filterset_class or self.get_filterset_class()
            self._filterset = None
            if filterset_class is not None:
                self._filterset = filterset_class(
                    data=self.request.GET or None,
                    queryset=self.get_queryset(),  # type: ignore[attr-defined]
                    request=self.request,
                )
        return self._filterset

    def get(self, request, *args, **kwargs):
        """List the records the filterset leaves, or every record without one."""
        filterset = self.get_filterset()
        if filterset is None:
            return super().get(request, *args, **kwargs)  # type: ignore[misc]
        self.object_list = filterset.qs
        return self.render_to_response(self.get_context_data())  # type: ignore[attr-defined]

    def get_context_data(self, **kwargs):
        """Add the filterset, grid, empty-state, item-template and inline-create context."""
        filterset = self.get_filterset()
        if filterset is not None:
            kwargs.setdefault("filter", filterset)
            kwargs.setdefault("filterset", filterset)
        context = super().get_context_data(**kwargs)
        context["grid_config"] = self.get_grid_config()
        context["empty_state"] = {
            "heading": self.get_empty_state_heading(),
            "message": self.get_empty_state_message(),
        }
        context["list_item_template"] = self.get_list_item_template()

        context["result_count"] = self.get_result_count(context)

        refinements = self.get_refinements(context)
        context["refinements"] = refinements
        if refinements:
            params = [param for item in refinements for param in item["params"]]
            context["clear_refinements_url"] = self.get_url_without(*params)

        if self.show_action("create") and self.create_form_class:
            context["create_form"] = self.get_create_form()
            title = self.create_modal_title or _("Add %(verbose_name)s") % {
                "verbose_name": model_label(self.get_model_class())
            }
            context["create_modal_title"] = title

        context["list_region_id"] = self.list_region_id
        context["filter_panel_attrs"] = self.filter_panel_attrs
        context["filter_panel_id"] = self.filter_panel_id
        if self.is_region_request():
            context["page_base_template"] = self.partial_base_template

        return context

    def is_region_request(self) -> bool:
        """Return whether htmx asked for the list region alone.

        Read from the header htmx sends rather than ``request.htmx``, so the
        list page needs no middleware. A boosted link elsewhere, such as the
        sidebar's, targets the whole body and gets the whole page.

        Returns:
            ``True`` when the request's ``HX-Target`` is the list region.
        """
        return self.request.headers.get("HX-Target") == self.list_region_id  # type: ignore[attr-defined]

    def render_to_response(self, context, **response_kwargs):
        """Render the page, varying on ``HX-Target`` so a cache keeps both forms apart."""
        response = super().render_to_response(context, **response_kwargs)  # type: ignore[misc]
        patch_vary_headers(response, ["HX-Target"])
        return response

    def get_result_count(self, context: dict[str, Any]) -> int:
        """Return how many records the list holds across every page.

        Args:
            context: The context built so far, read for the paginator and
                the list itself.

        Returns:
            The paginator's count, or the length of an unpaginated list.
        """
        paginator = context.get("paginator")
        return paginator.count if paginator else len(context["object_list"])

    def get_refinements(self, context: dict[str, Any]) -> list[dict[str, Any]]:
        """Return what is narrowing the list, as one entry per applied filter.

        The list page draws each entry as a control that removes it. An entry
        carries ``kind``, ``name``, ``label``, ``value``, ``params`` (the query
        parameters it occupies) and ``remove_url``.

        Args:
            context: The context built so far, read for the applied filters.

        Returns:
            One entry per applied filter, a search among them; never the sort.
        """
        refinements: list[dict[str, Any]] = []

        filterset = context.get("filter")
        for name, value in context.get("applied_filters", {}).items():
            refinements.append(
                {
                    "kind": "filter",
                    "name": name,
                    "label": self.get_filter_label(filterset, name),
                    "value": self.get_filter_display(filterset, name, value),
                    "params": self.get_filter_params(filterset, name),
                }
            )

        for item in refinements:
            item["remove_url"] = self.get_url_without(*item["params"])
        return refinements

    def get_url_without(self, *params: str) -> str:
        """Return the current URL with the named query parameters removed.

        The page number is removed with them: what is left may not have as
        many pages.

        Args:
            *params: The query parameters to remove.

        Returns:
            The current path, with the remaining query string when there is one.
        """
        request = self.request  # type: ignore[attr-defined]
        querydict = request.GET.copy()
        for param in (*params, getattr(self, "page_kwarg", "page")):
            querydict.pop(param, None)
        query_string = querydict.urlencode()
        return f"{request.path}?{query_string}" if query_string else request.path

    def get_create_form(self):
        """Instantiate and return the create form, or None if not configured.

        Default implementation returns ``self.create_form_class()`` (unbound).
        Override to pass additional kwargs (e.g. request, user, initial data).

        Returns:
            An unbound form instance, or ``None`` when ``create_form_class`` is unset.
        """
        if self.create_form_class is None:
            return None
        return self.create_form_class()

    def get_list_item_template(self):
        """Return the template path for rendering individual list items.

        If ``list_item_template`` is explicitly set, it is used. Otherwise the
        path follows the pattern ``"<app_label>/<model_name>_list_item.html"``.

        Returns:
            Template path for the list item partial.

        Raises:
            AttributeError: If model is not defined on the view.
        """
        if self.list_item_template:
            return self.list_item_template

        model = self.get_model_class_or_none()
        if model is None:
            msg = (
                f"{self.__class__.__name__} is missing a model. "
                "Define {0}.model or override "
                "{0}.get_list_item_template()."
            ).format(self.__class__.__name__)
            raise AttributeError(msg)

        opts = model._meta
        return f"{opts.app_label}/{opts.model_name}_list_item.html"

    def paginate_queryset(self, queryset, page_size):
        """Paginate ``queryset``, clamping a page number that does not exist.

        A page past the last one shows the last page, and a number that is not
        positive or not a number shows the first, so a shared link or a reader
        left on page 5 by deleted records never meets a 404.

        Args:
            queryset: The filtered records.
            page_size: How many records a page holds.

        Returns:
            The ``(paginator, page, object_list, is_paginated)`` quadruple
            ``MultipleObjectMixin`` returns.
        """
        paginator = self.get_paginator(
            queryset,
            page_size,
            orphans=self.get_paginate_orphans(),
            allow_empty_first_page=self.get_allow_empty(),
        )
        page = self.kwargs.get(self.page_kwarg) or self.request.GET.get(self.page_kwarg)
        if page == "last":
            page = paginator.num_pages
        page_obj = paginator.get_page(page)
        return (paginator, page_obj, page_obj.object_list, page_obj.has_other_pages())

    def get_empty_state_heading(self) -> str | Promise | None:
        """Return the heading shown when the list is empty.

        Returns:
            ``empty_state_heading``, or ``None`` to show no heading.
        """
        return self.empty_state_heading

    def get_empty_state_message(self) -> str | Promise | None:
        """Return the empty-state body text, or ``None`` to show none.

        The message points the reader at the create button, so it is dropped
        for a user whose create action is hidden: the heading already says
        the page is empty, and there is no button for the message to name.

        Returns:
            ``empty_state_message``, or ``None`` when the create action is hidden.
        """
        if not self.show_action("create"):
            return None
        return self.empty_state_message

    def get_grid_config(self):
        """Return the responsive grid breakpoints passed to the template.

        Returns:
            The ``grid`` breakpoint dict, unchanged.
        """
        return self.grid

    def get_page_title(self):
        """Return the page title, falling back to the model's plural name.

        Returns:
            ``page_title`` when set, ``False`` when it is ``False``, which hides
            the title, else the title-cased ``verbose_name_plural``.
        """
        if self.page_title is False:
            return False
        if self.page_title:
            return self.page_title
        return model_label(self.get_model_class(), plural=True)


class MVPListView(MVPListViewMixin, ListView):
    """Concrete list view; subclass with only ``model`` for a fully functional page.

    Extends ``MVPListViewMixin`` with a default ``paginate_by = 24`` (divisible by
    1, 2, 3, and 4 — safe for single, two, three, and four-column grids). Override
    ``paginate_by`` on your subclass to change the page size.

    Config:
        paginate_by (int): Default page size. Default: ``24``.
        (all other config inherited from ``MVPListViewMixin``)

    Override hooks:
        (all hooks inherited from ``MVPListViewMixin``)

    Example::

        from mvp.views.list import MVPListView


        class ProductListView(MVPListView):
            model = Product
            # That's it — a paginated list page.


        # With a search, a sort and filters, all from one filterset:
        class ProductFilter(django_filters.FilterSet):
            q = SearchFilter(fields=["name", "description"])
            o = SortFilter(
                options=[
                    ("name", "Name (A-Z)", ["name", "pk"]),
                    ("-name", "Name (Z-A)", ["-name", "-pk"]),
                ]
            )

            class Meta:
                model = Product
                fields = ["status"]


        class ProductListView(MVPListView):
            model = Product
            filterset_class = ProductFilter
    """

    paginate_by = 24
