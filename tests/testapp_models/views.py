"""The views the tests reach through their URL configuration.

They mirror the demo's catalogue pages over the test models, so a request a
test makes is served from ``tests.testapp_models`` and never reads the demo's
tables.
"""

from django.contrib.auth.decorators import login_not_required
from django.utils.decorators import method_decorator
from django.utils.safestring import mark_safe

from mvp.views import (
    InlineFormSet,
    MVPCreateView,
    MVPDeleteView,
    MVPDetailView,
    MVPUpdateView,
)
from mvp.views.list import MVPListView

from .filters import ProductFilter
from .forms import ProductForm
from .models import Article, Category, OrderLine, Product


@method_decorator(login_not_required, name="dispatch")
class OpenToEveryone:
    """Mark a view as open to anyone, signed in or not."""

    def dispatch(self, request, *args, **kwargs):
        """Hand the request on to the view it is mixed into."""
        return super().dispatch(request, *args, **kwargs)


class ProductListView(MVPListView):
    """The product list, with search, filters, sort and a create action.

    Its search, sort and filters all come from ProductFilter, and it has a
    create action, with no view-level plumbing of their own.
    """

    model = Product
    create_form_class = ProductForm
    show_create_action = True
    page_eyebrow = "Catalogue"
    page_lead = "Check out our amazing products!"
    page_info = {
        "text": mark_safe(
            "<p>Every product in the catalogue. Search by name or description, narrow "
            "the list with the filters, and sort it with the ordering control. "
            "Selecting a product opens its detail page.</p>"
            "<table class='table table-sm mt-4'><thead><tr><th>Status</th>"
            "<th>Who sees it</th><th>Can be ordered</th></tr></thead><tbody>"
            "<tr><td>Draft</td><td>Staff only</td><td>No</td></tr>"
            "<tr><td>Published</td><td>Everyone</td><td>Yes, while in stock</td></tr>"
            "<tr><td>Archived</td><td>Staff, and anyone with the link</td>"
            "<td>No</td></tr>"
            "</tbody></table>"
            "<p class='mt-4'>This dialog is drawn wider than the default, with "
            '<code>page_info = {"text": ..., "size": "lg"}</code>.</p>'
        ),
        "size": "lg",
    }
    page_info_actions = [
        {
            "text": "List view documentation",
            "href": "https://github.com/django-mvp/django-mvp/blob/main/docs/views.md",
            "icon": "external-link",
            "target": "_blank",
        }
    ]
    list_item_template = "cards/product_card.html"
    grid = {"cols": 1, "md": 2, "xl": 3, "gap": 2}
    paginate_by = 10
    filterset_class = ProductFilter


class ProductCreateView(OpenToEveryone, MVPCreateView):
    """The product create form, auto-detecting its form renderer and layout."""

    model = Product
    fields = ["name", "slug", "category", "description", "price", "stock", "status"]
    page_eyebrow = "Catalogue"
    page_lead = "Add a product to the catalogue. It stays a draft until you publish it."
    page_info = {
        "text": (
            "A product needs a name before it can be saved. Leave the slug empty "
            "and it is made from the name. Price and stock can be filled in later, "
            "and customers only see the product once its status is Published."
        )
    }
    show_list_action = True
    show_detail_action = True
    show_update_action = True


class ProductDetailView(MVPDetailView):
    """The product detail page, which supplies its own body.

    The edit and delete buttons come from the packaged template and are gated on the
    flags below, so staff users see them and read-only users do not. Hiding a button
    is all these flags do: these pages leave the update and delete views open so the
    flows can be browsed without an account. A real project puts an access mixin on
    those views as well — see "Action links are not access control" in docs/views.md.
    Only testapp_models/product_detail.html's page.content block is written by hand.
    """

    model = Product
    extra_context = {"local_menu": "ProductMenu"}
    show_list_action = True
    show_detail_action = True
    page_actions = [{"text": "Share", "icon": "share", "href": "#", "ghost": True}]

    def get_page_eyebrow(self):
        """Name the product's category above its name."""
        return self.object.category or "Product"

    def get_page_lead(self):
        """Use the product's description as the lead."""
        return self.object.description

    def show_update_action(self, user):
        """Show the edit action to staff only."""
        return user.is_staff

    def show_delete_action(self, user):
        """Show the delete action to staff only."""
        return user.is_staff


class ArticleDetailView(MVPDetailView):
    """The article detail page, with no template override at all.

    Shows what MVPDetailView gives a project for free: breadcrumbs, the object's
    own title as the heading, and an empty body waiting to be filled.
    """

    model = Article


class ProductUpdateView(OpenToEveryone, MVPUpdateView):
    """The product edit form, pre-populated and auto-detecting its layout."""

    model = Product
    extra_context = {"local_menu": "ProductMenu"}
    fields = ["name", "slug", "category", "description", "price", "stock", "status"]
    show_list_action = True
    show_detail_action = True
    show_delete_action = True


class OrderLineInline(InlineFormSet):
    """The order lines shown beneath a product."""

    model = OrderLine
    fields = ["quantity"]
    extra = 1
    title = "Order lines"
    description = (
        "How many of this product each order asked for. Add a row per order, "
        "or remove one to drop it when you save."
    )


class ProductOrderLinesView(OpenToEveryone, MVPUpdateView):
    """A product and its order lines, validated and saved together.

    The worked example docs/formsets.md walks through: one view, no template
    markup for the rows, no code to build, validate or save the set.
    """

    model = Product
    extra_context = {"local_menu": "ProductMenu"}
    fields = ["name", "category"]
    inlines = [OrderLineInline]
    success_url = "list"
    show_list_action = True
    show_detail_action = True


class ProductOrderLinesRowsOnlyView(OpenToEveryone, MVPUpdateView):
    """A product's order lines, with no parent fields on the page at all.

    ``fields = []`` selects the rows-only page: the parent form is never
    saved, and ``touch_parent`` (on by default) records the change on
    ``Product.updated_at`` instead, since that field is ``auto_now``. See
    "The rows-only page" in docs/formsets.md.
    """

    model = Product
    fields = []
    inlines = [OrderLineInline]
    success_url = "list"
    show_list_action = True
    show_detail_action = True


class ProductDeleteView(OpenToEveryone, MVPDeleteView):
    """The product delete confirmation, auto-detecting its form renderer and layout."""

    model = Product
    show_list_action = True


class ProductDeleteWithRelatedView(OpenToEveryone, MVPDeleteView):
    """Delete confirmation that summarises cascade-deleted related records."""

    model = Product
    show_related_objects = True
    show_list_action = True


class ProductDeleteWithConfirmView(OpenToEveryone, MVPDeleteView):
    """Delete confirmation that requires the user to type the product name."""

    model = Product
    require_confirmation = True
    show_list_action = True


class CategoryUpdateView(OpenToEveryone, MVPUpdateView):
    """The category edit form, with no delete view registered.

    Used by E2E tests to verify the delete button is hidden when no delete
    view is configured (show_delete_action defaults to False).
    """

    model = Category
    fields = ["name", "slug"]


class CategoryDeleteWithRelatedView(OpenToEveryone, MVPDeleteView):
    """Delete confirmation for Category — shows cascade-deleted Products as related objects.

    Uses a low cap (3) to allow overflow testing without creating large datasets.
    """

    model = Category
    show_related_objects = True
    related_objects_max_per_group = 3
    success_url = "/"  # No category list URL registered, so redirect home instead
    show_list_action = False


class CategoryDeleteWithRelatedWarningView(CategoryDeleteWithRelatedView):
    """Same as above, with a stronger presentation for a more consequential cascade."""

    related_objects_attrs = {"variant": "warning"}
