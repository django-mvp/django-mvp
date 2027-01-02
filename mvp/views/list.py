"""List views, which take their search, sort and filters from one filterset."""

from typing import Any

from django.core.exceptions import ImproperlyConfigured
from django.utils.cache import patch_vary_headers
from django.utils.functional import Promise
from django.utils.translation import gettext_lazy as _
from django.views.generic import ListView
from django_filters.filterset import filterset_factory
from django_filters.views import FilterMixin

from ..filtering import FilterContextMixin
from ..utils import model_label
from .base import BaseTemplateNameMixin, PageMixin
from .detail import CRUDDirectoryMixin

__all__ = ["FilterContextMixin", "MVPListView", "MVPListViewMixin"]


# Settings list views used to read, with the filter on a filterset that replaces each.
FALLBACK_LIST_ITEM_TEMPLATE = "mvp/list/item.html"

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
            model name: ``"<app_label>/<model_name>_list_item.html"``, and while no
            template exists there each record is drawn with the packaged
            ``mvp/list/item.html``: its name, linked to its ``get_absolute_url()``. An
            explicit path has no fallback, so a mistyped one raises.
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
        list_item_fallback_template (str | None): ``"mvp/list/item.html"`` when
            ``list_item_template`` is unset, drawn in place of a missing item template;
            ``None`` otherwise.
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
        context["list_item_fallback_template"] = (
            None if self.list_item_template else FALLBACK_LIST_ITEM_TEMPLATE
        )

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
        When ``list_item_template`` is unset and no template exists at the
        returned path, each item is drawn with the packaged ``mvp/list/item.html``.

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
            # That's it — a paginated list page, each record drawn by name and linked to
            # its get_absolute_url() until the app has a product_list_item.html.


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
