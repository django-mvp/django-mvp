"""Filtersets for the demo's list and table pages.

One filterset serves the product list and the product table: the table leaves
out its sort, since a table sorts by its column headers.
"""

import django_filters
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Fieldset, Layout
from django import forms
from mvp_forms.layout import ToolbarDropdown, ToolbarInline
from mvp_forms.widgets import TomSelect, TomSelectMultiple

from mvp.filters import SearchFilter, SortFilter

from .models import Category, Product


def sku_choices():
    """Every SKU in the catalogue, read when the form is drawn."""
    skus = (
        Product.objects.exclude(sku=None).order_by("sku").values_list("sku", flat=True)
    )
    return [(sku, sku) for sku in skus]


class LaidOutFilterForm(forms.Form):
    """A filter form whose layout says where each filter is drawn.

    Subclasses return the layout's items from ``layout_items``. Search and sort
    are left out of it, so they keep their places in the toolbar.
    """

    def __init__(self, *args, **kwargs):
        """Attach the layout to the form's helper."""
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(*self.layout_items())

    def layout_items(self):
        """Return the items of the layout."""
        return []


class ProductFilterForm(LaidOutFilterForm):
    """The product list's form: three filters in the toolbar, the rest in the panel."""

    def layout_items(self):
        """Return the toolbar's items, then the panel's."""
        return [
            ToolbarInline("is_featured"),
            ToolbarDropdown("status"),
            ToolbarDropdown("category"),
            Fieldset("Catalogue", "priority", "sku"),
            Fieldset("Price and stock", "price", "stock"),
            "release_date",
            "is_available",
        ]


class InlineFilterForm(LaidOutFilterForm):
    """Three filters inline in the toolbar, the rest in the panel."""

    def layout_items(self):
        """Return one inline group, then the panel's fields."""
        return [
            ToolbarInline("status", "is_featured", "is_available"),
            "category",
            "priority",
            "sku",
            "price",
            "stock",
            "release_date",
        ]


class DropdownsFilterForm(LaidOutFilterForm):
    """Enough dropdowns to make the toolbar scroll, with price and stock in the panel."""

    def layout_items(self):
        """Return one dropdown for each of seven filters, then the panel's."""
        return [
            ToolbarDropdown("status"),
            ToolbarDropdown("category"),
            ToolbarDropdown("priority"),
            ToolbarDropdown("sku"),
            ToolbarDropdown("is_featured"),
            ToolbarDropdown("is_available"),
            ToolbarDropdown("release_date"),
            "price",
            "stock",
        ]


class PanelOnlyFilterForm(LaidOutFilterForm):
    """Every filter in the panel, none in the toolbar."""

    def layout_items(self):
        """Return the filters as the panel's fields."""
        return [
            "status",
            "category",
            "is_featured",
            "priority",
            "sku",
            "price",
            "stock",
            "release_date",
            "is_available",
        ]


class ProductFilter(django_filters.FilterSet):
    """Every way the product list can be narrowed or ordered."""

    q = SearchFilter(fields=["name", "description", "category__name"])
    status = django_filters.ChoiceFilter(choices=Product.STATUS_CHOICES, label="Status")
    category = django_filters.ModelMultipleChoiceFilter(
        queryset=Category.objects.order_by("name"),
        label="Category",
        widget=TomSelectMultiple(counted=True, none_text="Category"),
    )
    is_featured = django_filters.BooleanFilter(label="Featured only")
    priority = django_filters.ChoiceFilter(
        choices=Product.PRIORITY_CHOICES,
        label="Priority",
        widget=TomSelect(placeholder="Any priority", clear_button=True),
    )
    sku = django_filters.MultipleChoiceFilter(
        method="filter_sku",
        label="SKU",
        help_text="Type to find a SKU. The control counts the ones chosen.",
        widget=TomSelectMultiple(counted=True, none_text="Any SKU"),
    )
    price = django_filters.RangeFilter(label="Price")
    stock = django_filters.RangeFilter(label="Stock")
    release_date = django_filters.DateFromToRangeFilter(label="Release date")
    is_available = django_filters.BooleanFilter(label="Available")
    o = SortFilter(
        options=[
            ("name", "Name (A–Z)", ["name", "pk"]),  # noqa: RUF001
            ("-name", "Name (Z–A)", ["-name", "-pk"]),  # noqa: RUF001
            ("price", "Price, lowest first", ["price", "pk"]),
            ("-price", "Price, highest first", ["-price", "-pk"]),
            ("-release_date", "Newest first", ["-release_date", "-pk"]),
        ]
    )

    class Meta:
        model = Product
        fields: list[str] = []
        form = ProductFilterForm

    def __init__(self, *args, **kwargs):
        """Read the SKUs on offer for this request."""
        super().__init__(*args, **kwargs)
        self.filters["sku"].extra["choices"] = sku_choices()

    def filter_sku(self, queryset, name, value):
        """Keep the products whose SKU was chosen."""
        return queryset.filter(sku__in=value) if value else queryset


class InlineProductFilter(ProductFilter):
    """The product filters with three of them inline in the toolbar."""

    class Meta(ProductFilter.Meta):
        form = InlineFilterForm


class DropdownsProductFilter(ProductFilter):
    """The product filters with seven dropdowns, so the toolbar scrolls."""

    class Meta(ProductFilter.Meta):
        form = DropdownsFilterForm


class PanelOnlyProductFilter(ProductFilter):
    """The product filters with none of them in the toolbar."""

    class Meta(ProductFilter.Meta):
        form = PanelOnlyFilterForm


class ProductQuickFilter(django_filters.FilterSet):
    """A short filterset: everything fits in the toolbar, so there is no modal."""

    q = SearchFilter(fields=["name", "description"])
    status = django_filters.ChoiceFilter(choices=Product.STATUS_CHOICES, label="Status")
    is_featured = django_filters.BooleanFilter(label="Featured only")
    o = ProductFilter.base_filters["o"]

    class Meta:
        model = Product
        fields: list[str] = []
