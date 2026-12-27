"""One page per kind of view, each with a Configure panel.

Each playground is a packaged view with ``PlaygroundMixin`` in front of it and
a settings form naming what the panel can change. The view's own class
attributes are the defaults the panel starts at. Nothing a playground is sent
is saved: its forms show what happens and go back to the page.
"""

from django.contrib import messages
from django.db.models import Count
from django.db.models.functions import Length
from django.http import Http404
from django.shortcuts import redirect

from demo.access import OpenToEveryone
from demo.filters import (
    DropdownsProductFilter,
    InlineProductFilter,
    PanelOnlyProductFilter,
    ProductFilter,
)
from demo.forms import LaidOutOrderLineForm, LayoutDemoForm, ProductForm
from demo.models import Product, Project
from demo.views import OrderLineInline, ProjectNoteInline, ProjectTaskInline
from mvp.playground import (
    Choice,
    Number,
    PageSettings,
    PlaygroundMixin,
    Text,
    Toggle,
)
from mvp.utils import model_label
from mvp.views import MVPCreateView, MVPDeleteView, MVPDetailView, MVPTemplateView
from mvp.views.list import MVPListView

PAGE_INFO = (
    "Every product in the catalogue. Search by name or description, narrow the "
    "list with the filters, and sort it with the ordering control."
)
SHARE = [{"text": "Share", "icon": "share", "href": "#", "ghost": True}]
PRODUCT_FIELDS = ["name", "slug", "category", "description", "price", "stock", "status"]

#: Which product a detail or delete playground shows.
RECORDS = [
    ("typical", "Typical"),
    ("long", "Long text"),
    ("bare", "Bare"),
    ("ordered", "With orders"),
]


def pick_product(which):
    """Return the product a detail or delete playground shows.

    Raises ``Http404`` when the catalogue has no products.
    """
    products = Product.objects.all()
    found = None
    if which == "long":
        found = (
            products.annotate(size=Length("name") + Length("description"))
            .order_by("-size")
            .first()
        )
    elif which == "bare":
        found = products.order_by("category", Length("description")).first()
    elif which == "ordered":
        found = (
            products.annotate(n=Count("order_lines"))
            .filter(n__gt=0)
            .order_by("-n")
            .first()
        )
    found = found or products.order_by("pk").first()
    if found is None:
        raise Http404("The catalogue has no products to show.")
    return found


# -- Basic page -------------------------------------------------------------


class BasicSettings(PageSettings):
    """What the basic page playground can change: what every page has."""

    page_actions = Toggle(label="Actions", values=([], SHARE))

    sections = [
        (PageSettings.sections[0][0], [*PageSettings.sections[0][1], "page_actions"]),
        *PageSettings.sections[1:],
    ]


class BasicPlayground(PlaygroundMixin, MVPTemplateView):
    """A page with nothing on it but its title, to try what every page has."""

    playground_form_class = BasicSettings
    playground_class_name = "AboutView"
    template_name = "demo/basic_page.html"
    page_eyebrow = "Demo"
    page_title = "Basic page"
    page_lead = (
        "A page drawn by MVPTemplateView, with nothing of its own but this placeholder."
    )
    page_actions = SHARE
    breadcrumbs = [{"text": "Basic page"}]


# -- List page --------------------------------------------------------------


class ListSettings(PageSettings):
    """What the list playground can change."""

    filters = Choice(
        label="Filters",
        attributes=True,
        choices=[
            ("both", "Both"),
            ("inline", "Inline"),
            ("dropdowns", "Dropdowns"),
            ("panel", "Panel only"),
            ("none", "None"),
        ],
        values={
            "both": {"filterset_class": ProductFilter, "toolbar_filters": []},
            "inline": {
                "filterset_class": InlineProductFilter,
                "toolbar_filters": [],
            },
            "dropdowns": {
                "filterset_class": DropdownsProductFilter,
                "toolbar_filters": [],
            },
            "panel": {
                "filterset_class": PanelOnlyProductFilter,
                "toolbar_filters": [],
            },
            "none": {"filterset_class": None, "toolbar_filters": []},
        },
        help_text="Which filters sit in the toolbar, and which in the side panel.",
    )
    toolbar_collapsible = Toggle(
        label="Collapsible filter row",
        help_text="On a phone, the filter button shows and hides the row of filters.",
    )
    toolbar_wrap = Toggle(
        label="Wrap toolbar filters",
        help_text="Off, the filters stay on one row that scrolls sideways.",
    )
    show_create_action = Toggle(label="Add button")
    create_form_class = Toggle(
        label="Add in a dialog",
        values=(None, ProductForm),
        help_text="Off, the Add button links to the create page.",
    )
    page_info = Toggle(label="Info button", values=({}, {"text": PAGE_INFO}))
    grid_mobile = Choice(
        label="Mobile columns",
        attribute="grid",
        key="cols",
        choices=[("1", "1"), ("2", "2")],
        values={"1": 1, "2": 2},
    )
    grid_desktop = Choice(
        label="Desktop columns",
        attribute="grid",
        key="lg",
        drops=("md", "xl"),
        choices=[("1", "1"), ("2", "2"), ("3", "3"), ("4", "4")],
        values={"1": 1, "2": 2, "3": 3, "4": 4},
        help_text="From 1024px wide.",
    )
    paginate_by = Number(
        label="Items per page", help_text="Empty shows every item on one page."
    )
    records = Choice(
        label="Limit records",
        attribute=False,
        choices=[("all", "All"), ("few", "Five"), ("none", "Empty")],
        help_text=(
            "Five fits on one page, so the pager goes. Empty shows the empty state."
        ),
    )
    empty_state_heading = Text(label="Empty state heading")
    empty_state_message = Text(label="Empty state message")

    sections = [
        (
            PageSettings.sections[0][0],
            [*PageSettings.sections[0][1], "show_create_action", "create_form_class"],
        ),
        *PageSettings.sections[1:],
        ("Toolbar", ["filters", "toolbar_collapsible", "toolbar_wrap"]),
        ("List results", ["grid_mobile", "grid_desktop", "paginate_by"]),
        ("Records", ["records", "empty_state_heading", "empty_state_message"]),
    ]


class ListPlayground(PlaygroundMixin, MVPListView):
    """The product list, every setting the panel names open to change."""

    playground_form_class = ListSettings
    playground_class_name = "ProductListView"
    model = Product
    create_form_class = ProductForm
    show_create_action = True
    page_eyebrow = "Catalogue"
    page_lead = "Check out our amazing products!"
    page_info = {"text": PAGE_INFO}
    list_item_template = "cards/product_card.html"
    grid = {"cols": 1, "md": 2, "xl": 3, "gap": 2}
    paginate_by = 10
    filterset_class = ProductFilter
    toolbar_collapsible = True
    toolbar_wrap = False

    def get_playground_badges(self):
        """Count the products beside "All"."""
        return {"records": {"all": Product.objects.count()}}

    def get_queryset(self):
        """Return all, five or none of the products."""
        products = super().get_queryset().order_by("name")
        if self.playground.get("records") == "none":
            return products.none()
        if self.playground.get("records") == "few":
            return products.filter(
                pk__in=list(products.values_list("pk", flat=True)[:5])
            )
        return products


# -- Form page --------------------------------------------------------------


class LaidOutOrderLineInline(OrderLineInline):
    """The order lines, each drawn through its form's helper layout."""

    form = LaidOutOrderLineForm

    def get_formset_kwargs(self):
        """Bind one row with a quantity that is not a number for the errors state."""
        kwargs = super().get_formset_kwargs()
        if (
            self.request.method == "GET"
            and self.view.playground.get("state") == "errors"
        ):
            prefix = self.get_formset_class().get_default_prefix()
            kwargs["data"] = {
                f"{prefix}-TOTAL_FORMS": "1",
                f"{prefix}-INITIAL_FORMS": "0",
                f"{prefix}-0-quantity": "several",
            }
        return kwargs


class FormSettings(PageSettings):
    """What the form playground can change."""

    form = Choice(
        label="Form",
        attributes=True,
        choices=[
            ("fields", "Fields"),
            ("rows", "Fields and a row set"),
            ("two_sets", "Two row sets"),
            ("laid_out", "Laid out with a helper"),
            ("laid_out_rows", "A row set laid out with a helper"),
        ],
        values={
            "fields": {
                "model": Product,
                "form_class": None,
                "fields": PRODUCT_FIELDS,
                "inlines": [],
            },
            "rows": {
                "model": Product,
                "form_class": None,
                "fields": ["name", "category"],
                "inlines": [OrderLineInline],
            },
            "two_sets": {
                "model": Project,
                "form_class": None,
                "fields": ["name"],
                "inlines": [ProjectTaskInline, ProjectNoteInline],
                # Projects have no list page to go back to.
                "show_list_action": False,
            },
            "laid_out": {
                "model": Product,
                "form_class": LayoutDemoForm,
                "fields": None,
                "inlines": [],
            },
            "laid_out_rows": {
                "model": Product,
                "form_class": None,
                "fields": ["name", "category"],
                "inlines": [LaidOutOrderLineInline],
            },
        },
        help_text="Row sets are formsets drawn under the fields.",
    )
    show_list_action = Toggle(label="Back to the list")
    state = Choice(
        label="State",
        attribute=False,
        choices=[("blank", "Blank"), ("errors", "With errors")],
        help_text=(
            "With errors submits the form empty, and a row set laid out with a helper "
            "with a quantity that is not a number, to show their error messages."
        ),
    )
    success_message = Text(label="Success message")

    sections = [
        *PageSettings.sections,
        ("Form", ["form", "show_list_action", "success_message"]),
        ("State", ["state"]),
    ]


class FormPlayground(OpenToEveryone, PlaygroundMixin, MVPCreateView):
    """A create page, its form and row sets chosen from the panel. It saves nothing."""

    playground_form_class = FormSettings
    playground_class_name = "ProductCreateView"
    model = Product
    form_class = None
    fields = PRODUCT_FIELDS
    inlines = []
    page_eyebrow = "Catalogue"
    page_lead = "Add a product to the catalogue. It stays a draft until you publish it."
    show_list_action = True

    def setup(self, request, *args, **kwargs):
        """Apply the panel, then drop the list link for a model with no list page."""
        super().setup(request, *args, **kwargs)
        if self.model is Project:
            self.show_list_action = False

    def get_form_kwargs(self):
        """Leave out the instance a plain form cannot take; bind it empty for errors."""
        kwargs = super().get_form_kwargs()
        if self.form_class is LayoutDemoForm:
            kwargs.pop("instance", None)
        if self.request.method == "GET" and self.playground.get("state") == "errors":
            kwargs["data"] = {}
        return kwargs

    def get(self, request, *args, **kwargs):
        """Show the form, run through validation when the state asks for errors."""
        if self.playground.get("state") == "errors":
            self.object = None
            form = self.get_form()
            form.is_valid()
            return self.form_invalid(form)
        return super().get(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        """Check what was sent and go back to the page, saving nothing."""
        self.object = None
        form = self.get_form()
        if not form.is_valid():
            return self.form_invalid(form)
        messages.success(
            request,
            (self.success_message or "Saved.")
            % {"verbose_name": model_label(self.model)}
            + " (The playground saves nothing.)",
        )
        return redirect(request.path)


# -- Detail page ------------------------------------------------------------


class DetailSettings(PageSettings):
    """What the detail playground can change."""

    record = Choice(label="Product", attribute=False, choices=RECORDS)
    show_list_action = Toggle(label="Back to the list")
    show_update_action = Toggle(label="Edit button")
    show_delete_action = Toggle(label="Delete button")
    page_actions = Toggle(label="Share button", values=([], SHARE))
    local_menu = Toggle(
        label="Tabs under the header",
        context="local_menu",
        values=(None, "ProductMenu"),
        initial="on",
        help_text='local_menu = "ProductMenu" in the view\'s context.',
    )

    sections = [
        *PageSettings.sections,
        (
            "Actions",
            [
                "show_list_action",
                "show_update_action",
                "show_delete_action",
                "page_actions",
            ],
        ),
        ("Navigation", ["local_menu"]),
        ("Record", ["record"]),
    ]


class DetailPlayground(PlaygroundMixin, MVPDetailView):
    """A product's detail page, its record and actions chosen from the panel."""

    playground_form_class = DetailSettings
    playground_class_name = "ProductDetailView"
    model = Product
    template_name = "demo/product_detail.html"
    extra_context = {"local_menu": "ProductMenu"}
    show_list_action = True
    show_update_action = True
    show_delete_action = True
    page_actions = SHARE

    def get_object(self, queryset=None):
        """Return the product the panel chose."""
        return pick_product(self.playground.get("record"))

    def get_page_eyebrow(self):
        """Name the category, unless the panel set an eyebrow."""
        return self.page_eyebrow or self.object.category or "Product"

    def get_page_lead(self):
        """Use the description, unless the panel set a lead."""
        return self.page_lead or self.object.description


# -- Delete page ------------------------------------------------------------


class DeleteSettings(PageSettings):
    """What the delete playground can change."""

    record = Choice(
        label="Product", attribute=False, choices=RECORDS, initial="ordered"
    )
    show_related_objects = Toggle(label="List what goes with it")
    require_confirmation = Toggle(label="Type the name to confirm")
    confirmation_label = Text(label="Confirmation label")
    show_list_action = Toggle(label="Back to the list")

    sections = [
        *PageSettings.sections,
        (
            "Delete",
            [
                "show_related_objects",
                "require_confirmation",
                "confirmation_label",
                "show_list_action",
            ],
        ),
        ("Record", ["record"]),
    ]


class DeletePlayground(OpenToEveryone, PlaygroundMixin, MVPDeleteView):
    """A product's delete page. Confirming deletes nothing."""

    playground_form_class = DeleteSettings
    playground_class_name = "ProductDeleteView"
    model = Product
    show_list_action = True

    def get_object(self, queryset=None):
        """Return the product the panel chose."""
        return pick_product(self.playground.get("record"))

    def post(self, request, *args, **kwargs):
        """Check the confirmation and go back to the page, deleting nothing."""
        self.object = self.get_object()
        form = self.get_form()
        if not form.is_valid():
            return self.form_invalid(form)
        messages.success(
            request,
            f"{self.object} would be deleted. (The playground deletes nothing.)",
        )
        return redirect(request.path)
