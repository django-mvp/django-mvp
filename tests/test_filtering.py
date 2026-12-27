"""Tests for ``mvp.filtering``: where a filter layout puts each field, and how an applied filter reads."""

import django_filters
import pytest
from crispy_forms.helper import FormHelper
from crispy_forms.layout import HTML, Fieldset, Layout, Submit
from django import forms
from django.core.exceptions import ImproperlyConfigured
from mvp_forms.layout import ToolbarDropdown, ToolbarInline

from demo.models import Category, Product
from mvp.filters import SearchFilter, SortFilter
from mvp.views.list import (
    MVPListView,
)


class TestFilterDisplay:
    def build_view(self, rf, filterset_class):
        view_cls = type(
            "StubDisplayListView",
            (MVPListView,),
            {"model": Product, "filterset_class": filterset_class},
        )
        view = view_cls()
        view.setup(rf.get("/products/"))
        return view, filterset_class({}, queryset=Product.objects.none())

    def _filterset_class(self):
        import django_filters

        class ProductFilterSet(django_filters.FilterSet):
            price = django_filters.RangeFilter()
            is_available = django_filters.BooleanFilter()
            status = django_filters.MultipleChoiceFilter(
                choices=Product._meta.get_field("status").flatchoices
            )

            class Meta:
                model = Product
                fields = ["name"]

        return ProductFilterSet

    def test_a_range_with_only_a_lower_bound_names_that_bound(self, rf, db):
        view, filterset = self.build_view(rf, self._filterset_class())

        display = view.get_filter_display(filterset, "price", slice(5, None))

        assert "5" in display

    def test_a_range_with_only_an_upper_bound_names_that_bound(self, rf, db):
        view, filterset = self.build_view(rf, self._filterset_class())

        display = view.get_filter_display(filterset, "price", slice(None, 20))

        assert "20" in display
        assert "None" not in display

    def test_a_boolean_is_not_shown_as_a_python_literal(self, rf, db):
        view, filterset = self.build_view(rf, self._filterset_class())

        yes = view.get_filter_display(filterset, "is_available", True)
        no = view.get_filter_display(filterset, "is_available", False)

        assert yes != no
        assert {yes, no}.isdisjoint({"True", "False"})

    def test_several_choices_show_each_choice_label(self, rf, db):
        view, filterset = self.build_view(rf, self._filterset_class())
        labels = dict(Product._meta.get_field("status").flatchoices)
        first, second = list(labels)[:2]

        display = view.get_filter_display(filterset, "status", [first, second])

        assert display == f"{labels[first]}, {labels[second]}"

    def test_a_filter_drawn_with_plain_split_inputs_reads_one_param_each(self, rf, db):
        import django_filters
        from django import forms

        class SplitWidget(forms.MultiWidget):
            def __init__(self):
                super().__init__([forms.TextInput, forms.TextInput])

            def decompress(self, value):
                return [None, None]

        class ProductFilterSet(django_filters.FilterSet):
            name = django_filters.CharFilter(widget=SplitWidget())

            class Meta:
                model = Product
                fields = ["name"]

        view, filterset = self.build_view(rf, ProductFilterSet)

        assert view.get_filter_params(filterset, "name") == ["name_0", "name_1"]


class LaidOutForm(forms.Form):
    """A filter form that arranges its fields in a layout."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            ToolbarInline("is_featured"),
            ToolbarDropdown("status"),
            ToolbarDropdown("category", "statuses", label="More"),
            Fieldset("Price", "price"),
        )


class LaidOutFilter(django_filters.FilterSet):
    q = SearchFilter(fields=["name"])
    name = django_filters.CharFilter(lookup_expr="icontains")
    status = django_filters.ChoiceFilter(choices=Product.STATUS_CHOICES)
    category = django_filters.ModelChoiceFilter(queryset=Category.objects.all())
    statuses = django_filters.MultipleChoiceFilter(
        field_name="status", choices=Product.STATUS_CHOICES
    )
    is_featured = django_filters.BooleanFilter()
    price = django_filters.RangeFilter()
    o = SortFilter(options=[("name", "Name", ["name", "pk"])])

    class Meta:
        model = Product
        form = LaidOutForm
        fields: list[str] = []


class PlainFormFilter(LaidOutFilter):
    class Meta(LaidOutFilter.Meta):
        form = forms.Form


class TestFilterLayout:
    def laid_out_view(self, rf, filterset_class, **attrs):
        view_cls = type(
            "StubLayoutListView",
            (MVPListView,),
            {"model": Product, "filterset_class": filterset_class, **attrs},
        )
        view = view_cls()
        view.setup(rf.get("/products/"))
        return view

    def test_the_forms_own_layout_is_the_layout(self, rf, db):
        view = self.laid_out_view(rf, LaidOutFilter)
        filterset = view.get_filterset()

        assert view.get_filter_layout(filterset) is filterset.form.helper.layout

    def test_the_view_supplies_one_when_the_form_has_none(self, rf, db):
        layout = Layout("status")
        view = self.laid_out_view(rf, PlainFormFilter, filter_layout=layout)

        assert view.get_filter_layout(view.get_filterset()) is layout

    def test_the_forms_layout_wins_over_the_views(self, rf, db):
        view = self.laid_out_view(rf, LaidOutFilter, filter_layout=Layout("status"))
        filterset = view.get_filterset()

        assert view.get_filter_layout(filterset) is filterset.form.helper.layout

    def test_there_is_none_when_neither_is_given(self, rf, db):
        view = self.laid_out_view(rf, PlainFormFilter)

        assert view.get_filter_layout(view.get_filterset()) is None

    def test_the_toolbar_settings_default_to_a_collapsible_row_that_scrolls(self):
        assert (MVPListView.toolbar_collapsible, MVPListView.toolbar_wrap) == (
            True,
            False,
        )


class TestFilterPlacement:
    def laid_out_view(self, rf, filterset_class=LaidOutFilter, **attrs):
        view_cls = type(
            "StubPlacementListView",
            (MVPListView,),
            {"model": Product, "filterset_class": filterset_class, **attrs},
        )
        view = view_cls()
        view.setup(rf.get("/products/"))
        return view

    def place(self, rf, layout=None, **attrs):
        view = self.laid_out_view(rf, **attrs)
        filterset = view.get_filterset()
        layout = layout if layout is not None else view.get_filter_layout(filterset)
        return view.get_filter_placement(filterset, layout)

    def test_toolbar_objects_are_the_toolbars_in_order(self, rf, db):
        placement = self.place(rf)

        assert placement.toolbar_names == [
            "is_featured",
            "status",
            "category",
            "statuses",
        ]
        assert len(placement.toolbar_items) == 3

    def test_the_rest_is_the_panels_with_unmentioned_fields_after_it(self, rf, db):
        placement = self.place(rf)

        assert placement.panel_names == ["price", "name"]
        assert isinstance(placement.panel_layout.fields[0], Fieldset)
        assert placement.panel_layout.fields[1:] == ["name"]

    def test_search_and_sort_belong_to_neither(self, rf, db):
        layout = Layout(ToolbarInline("q", "is_featured"), "o", "price")

        placement = self.place(rf, layout)

        assert placement.toolbar_names == ["is_featured"]
        assert "q" not in placement.panel_names + placement.toolbar_names
        assert "o" not in placement.panel_names + placement.toolbar_names

    def test_a_toolbar_object_left_with_nothing_is_dropped(self, rf, db):
        layout = Layout(ToolbarInline("q"), ToolbarDropdown("status"))

        placement = self.place(rf, layout)

        assert len(placement.toolbar_items) == 1

    def test_a_dropdown_nested_in_another_object_is_the_panels(self, rf, db):
        layout = Layout(Fieldset("More", ToolbarDropdown("status")), "price")

        placement = self.place(rf, layout)

        assert placement.toolbar_items == []
        assert "status" in placement.panel_names

    def test_a_dropped_filter_is_skipped(self, rf, db):
        layout = Layout(ToolbarInline("is_featured"), "price")

        placement = self.place(rf, layout, dropped_filters=["is_featured", "name"])

        assert placement.toolbar_items == []
        assert "name" not in placement.panel_names
        assert "is_featured" not in placement.panel_names

    def test_a_name_the_filterset_lacks_is_refused(self, rf, db):
        layout = Layout(ToolbarInline("nope"))

        with pytest.raises(ImproperlyConfigured) as error:
            self.place(rf, layout)

        assert "StubPlacementListView" in str(error.value)
        assert "'nope'" in str(error.value)

    @pytest.mark.parametrize(
        "layout",
        [
            Layout(ToolbarInline("status"), ToolbarDropdown("status")),
            Layout(ToolbarInline("status"), "status"),
            Layout("status", Fieldset("Again", "status")),
            Layout(ToolbarInline("status", "status")),
        ],
        ids=[
            "two-toolbar-objects",
            "toolbar-and-panel",
            "twice-in-panel",
            "twice-in-one",
        ],
    )
    def test_a_name_held_twice_is_refused(self, rf, db, layout):
        with pytest.raises(ImproperlyConfigured) as error:
            self.place(rf, layout)

        assert "StubPlacementListView" in str(error.value)
        assert "'status'" in str(error.value)
        assert "twice" in str(error.value)


class TestLayoutWithout:
    def test_the_names_go_from_every_depth_and_the_original_stays(self, rf, db):
        layout = Layout(Fieldset("A", "status", "price"), "name")
        view = TestFilterPlacement().laid_out_view(rf)

        trimmed = view.layout_without(layout, ["status", "name"])

        assert [p.name for p in trimmed.get_field_names()] == ["price"]
        assert [p.name for p in layout.get_field_names()] == [
            "status",
            "price",
            "name",
        ]

    def test_a_piece_emptied_by_the_removal_goes_with_it(self, rf, db):
        layout = Layout(Fieldset("A", "status"), "price")
        view = TestFilterPlacement().laid_out_view(rf)

        trimmed = view.layout_without(layout, ["status"])

        assert trimmed.fields == ["price"]

    def test_a_piece_that_holds_no_field_stays_in_the_panel(self, rf, db):
        layout = Layout(
            HTML("<p>Narrow the list</p>"),
            ToolbarInline("is_featured"),
            Fieldset("Price", HTML("<hr>"), "price"),
            Submit("go", "Go"),
        )

        placement = TestFilterPlacement().place(rf, layout=layout)

        assert placement.toolbar_names == ["is_featured"]
        kinds = [type(piece).__name__ for piece in placement.panel_layout.fields]
        assert kinds[:3] == ["HTML", "Fieldset", "Submit"]
        assert "price" in placement.panel_names
