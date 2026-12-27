"""The filter toolbar engine.

Reads a filterset and its crispy layout and describes the toolbar, the panel and the
summary.

Nothing here needs a list view. ``FilterContextMixin`` goes on any class-based view
whose context holds a django-filter ``FilterSet`` as ``filter``, and the view supplies
``get_url_without()``.
"""

import copy
import warnings
from numbers import Number
from typing import Any, NamedTuple

from crispy_forms.layout import Layout
from django import forms
from django.core.exceptions import ImproperlyConfigured
from django.db.models import BLANK_CHOICE_DASH, Model, QuerySet
from django.utils import formats
from django.utils.choices import flatten_choices
from django.utils.translation import gettext_lazy as _
from django_filters import (
    BooleanFilter,
    CharFilter,
    ChoiceFilter,
    ModelChoiceFilter,
    ModelMultipleChoiceFilter,
    MultipleChoiceFilter,
)
from mvp_forms.layout import ToolbarItem

from .filters import SearchFilter, SortFilter
from .warnings import MVPDeprecationWarning

__all__ = ["FilterContextMixin", "FilterPlacement"]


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
            url_without = self.get_url_without  # type: ignore[attr-defined]
            context["clear_panel_url"] = url_without(*params)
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
