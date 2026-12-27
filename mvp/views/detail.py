"""Detail views and the CRUD link directory mixins that object pages share."""

from typing import Any

from django.core.exceptions import ImproperlyConfigured
from django.urls import NoReverseMatch, reverse
from django.utils.functional import cached_property
from django.utils.translation import gettext_lazy as _
from django.views import generic

from ..config import get_config
from ..utils import model_label
from .base import BaseTemplateNameMixin, ModelInfoMixin, PageMixin

__all__ = ["CRUDDirectoryMixin", "MVPDetailView", "PageObjectMixin"]


_UNSET = object()


class CRUDDirectoryMixin(ModelInfoMixin):
    """Mixin to provide URLs for related CRUD views in the template context.

    This mixin assumes a standard set of CRUD view names based on the model name
    and action (list, detail, create, update, delete).

    The ``show_<action>_action`` attributes decide whether a **link** to that action
    is offered on this page. They are display flags, not access control.

    An action link is drawn on one view and points at another. ``show_delete_action``
    on a detail view says "this page offers a delete link", and the delete view it
    points at is a different class that never sees the attribute. Restricting who may
    delete belongs on the delete view, through Django's ``LoginRequiredMixin``,
    ``PermissionRequiredMixin`` or ``UserPassesTestMixin``, or through a package such
    as django-guardian for object-level rules. Hiding a button is not authorization::

        class ProductDetailView(MVPDetailView):
            model = Product

            def show_delete_action(self, user):  # hides the button
                return user.is_staff


        class ProductDeleteView(
            PermissionRequiredMixin, MVPDeleteView
        ):  # closes the door
            model = Product
            permission_required = "shop.delete_product"

    Each attribute accepts a boolean or a callable taking the request user.

    The pre-0.16 ``has_<action>_permission`` names are no longer read. A view that
    still sets one raises ``ImproperlyConfigured`` naming the replacement, because
    the alternative — ignoring it — would draw a link the project had hidden.
    """

    directory: list[str] = []
    show_list_action = False
    show_detail_action = False
    show_create_action = False
    show_update_action = False
    show_delete_action = False

    @cached_property
    def crud_views(self) -> dict[str, str]:
        """Return the URL name pattern of each CRUD action.

        Read from ``MVP_CONFIG["view_names"]`` when the view asks.

        A subclass, or a keyword to ``as_view()``, replaces the whole mapping.

        Returns:
            The action names mapped to their URL name patterns.
        """
        return get_config()["view_names"]  # type: ignore[return-value]

    def get_context_data(self, **kwargs):
        """Add the resolved CRUD link directory to the context as ``directory``."""
        context = super().get_context_data(**kwargs)
        context["directory"] = self.get_directory()
        return context

    def _get_view_name(self, action: str):
        """Return the URL name for a CRUD action.

        Args:
            action: A key of ``crud_views``, e.g. ``"list"`` or ``"update"``.

        Returns:
            The configured URL name, formatted with the model's app label and name.

        Raises:
            ValueError: If ``action`` is not a key of ``crud_views``.
        """
        if action not in self.crud_views:
            raise ValueError(
                f"Invalid action '{action}'. Must be one of: {', '.join(self.crud_views.keys())}"
            )
        return self.crud_views[action].format(
            model_name=self.model_meta.model_name, app_name=self.model_meta.app_label
        )

    def get_url_kwargs(self, action: str) -> dict | None:
        """Return URL kwargs for reversing the URL for ``action``.

        ``"list"`` and ``"create"`` are collection-level and get ``{}``. Every other
        action gets a copy of ``self.kwargs``, or ``None`` when that is empty.

        Override to branch on ``action`` for nested URL patterns.

        Args:
            action: The CRUD action being linked, e.g. ``"detail"``.

        Returns:
            The kwargs for ``reverse()``, or ``None`` to suppress the action silently
            (no URL generated, no error raised).

        Example::

            def get_url_kwargs(self, action: str) -> dict | None:
                if action in {"list", "create"}:
                    return {"project_pk": self.kwargs["project_pk"]}
                pk = self.kwargs.get("pk")
                if pk is None:
                    return None
                return {"project_pk": self.kwargs["project_pk"], "pk": pk}
        """
        if action in {"list", "create"}:
            return {}
        return dict(self.kwargs) or None  # type: ignore[attr-defined]

    def show_action(self, action: str) -> bool:
        """Return whether a link to ``action`` should be offered on this page.

        Reads ``show_<action>_action``, calling it with the request user when it is a
        callable. An action with no attribute at all is not shown, so a custom action
        added to ``directory`` stays hidden until the view opts into it.

        This is a display decision. It has no bearing on whether the target view
        accepts the request — see the class docstring.

        Args:
            action: The CRUD action to check, e.g. ``"delete"``.

        Returns:
            ``True`` when the link should be drawn.

        Raises:
            ImproperlyConfigured: If the view still sets the pre-0.16
                ``has_<action>_permission`` name. Ignoring it silently would reveal
                a link the project had chosen to hide, so it fails instead.
        """
        legacy_name = f"has_{action}_permission"
        if getattr(self, legacy_name, _UNSET) is not _UNSET:
            raise ImproperlyConfigured(
                f"{type(self).__name__} sets {legacy_name}. That attribute was "
                f"renamed to show_{action}_action in 0.16 and is no longer read. "
                f"Rename it. Either way it decides only whether the link is drawn — "
                f"it does not restrict access to the {action} view, which needs its "
                f"own access mixin."
            )

        flag = getattr(self, f"show_{action}_action", None)
        if flag is None:
            return False
        return bool(flag(self.request.user)) if callable(flag) else bool(flag)  # type: ignore[attr-defined]

    def resolve_crud_url(self, action: str) -> str | None:
        """Resolve the URL of a link to a single CRUD action.

        A shown action whose route does not exist raises ``NoReverseMatch`` rather
        than dropping the link, so the misconfiguration surfaces. Suppress an action
        deliberately by returning ``None`` from ``get_url_kwargs``.

        Args:
            action: The CRUD action to resolve, e.g. ``"list"``.

        Returns:
            The reversed URL, or ``None`` when ``get_url_kwargs`` returns ``None``
            or ``show_action`` returns ``False``.
        """
        if self.get_url_kwargs(action) is None or not self.show_action(action):
            return None
        return self.reverse_crud_url(action)

    def reverse_crud_url(self, action: str) -> str | None:
        """Reverse the URL of a CRUD action, whether or not its link is shown.

        Redirects use this: where a save or a delete sends the visitor never
        depends on which links the page draws.

        Args:
            action: The CRUD action to reverse, e.g. ``"list"``.

        Returns:
            The reversed URL, or ``None`` when ``get_url_kwargs`` returns ``None``.

        Raises:
            NoReverseMatch: No URL is registered under the action's name. The
                message names it.
        """
        url_kwargs = self.get_url_kwargs(action)
        if url_kwargs is None:
            return None

        url_name = self._get_view_name(action)
        try:
            return reverse(url_name, kwargs=url_kwargs)
        except NoReverseMatch as exc:
            raise NoReverseMatch(
                f"{type(self).__name__} needs a URL named '{url_name}' for its "
                f"'{action}' action. Register one."
            ) from exc

    def get_directory(self) -> dict[str, str]:
        """Return a dict mapping ``{action}_url`` keys to resolved URLs.

        Only actions listed in ``self.directory`` are included. Entries whose
        resolved URL is ``None`` (e.g. suppressed by a ``get_url_kwargs``
        return of ``None`` or a hidden action) are omitted from the result.

        Returns:
            The resolved URLs, keyed ``"<action>_url"``.
        """
        result = {}
        for action in self.directory:
            url = self.resolve_crud_url(action)
            if url is not None:
                result[f"{action}_url"] = url
        return result


class PageObjectMixin(CRUDDirectoryMixin, PageMixin):
    """Page metadata and breadcrumbs for views built around one model object.

    Set ``list_view_title`` to override the model's plural verbose name in the
    breadcrumb that links back to the list view.
    """

    object: Any
    list_view_title = ""

    def get_page_class(self):
        """Return the base page class plus a ``<model_name>-page`` class.

        Returns:
            The space-separated CSS classes for the page wrapper.
        """
        model = self.get_model_class_or_none()
        model_page_class = f"{model._meta.model_name}-page" if model else None
        return " ".join(filter(None, [super().get_page_class(), model_page_class]))

    def get_list_title(self):
        """Return the title to use for the list view link in the form header.

        Returns:
            ``list_view_title`` when set, else the model's plural name from
            ``model_label``.
        """
        return self.list_view_title or model_label(self.get_model_class(), plural=True)

    def get_breadcrumbs(self):
        """Return the list of breadcrumb items for the form view.

        By default, includes a link back to the list view and a final item for
        the current form, named for the object when the page's title is hidden.
        The list-view crumb is omitted entirely on a model-less view (a plain
        ``MVPFormView``, by design) — there is no list view for it to link to.

        Returns:
            Breadcrumb items, each with ``"text"`` and an optional ``"href"``.
        """
        breadcrumbs = []
        if self.get_model_class_or_none() is not None:
            breadcrumbs.append(
                {
                    "text": self.get_list_title(),
                    "href": self.resolve_crud_url("list") or "",
                }
            )
        breadcrumbs.append({"text": self.get_page_title() or self.get_untitled_crumb()})
        return breadcrumbs

    def get_untitled_crumb(self):
        """Return the trail's last step for a page whose title is hidden.

        Returns:
            The object's name, or ``"Create"`` when the page has no object yet.
        """
        if getattr(self, "object", None) is not None:
            return str(self.object)
        return _("Create") if self.get_model_class_or_none() is not None else ""


class MVPDetailView(BaseTemplateNameMixin, PageObjectMixin, generic.DetailView):
    """DetailView that renders one object inside the application shell."""

    base_template_name = "detail_view.html"
    page_class = "mvp-detail-page"

    #: Actions offered in the page header, each still gated by its ``show_*`` flag.
    #: The list action is left out because the breadcrumb trail already links it.
    directory = ["update", "delete"]

    def get_page_title(self):
        """Return the page title for the object being shown.

        Returns:
            The object's string representation, or ``False`` when ``page_title``
            is ``False``, which hides the title.
        """
        if self.page_title is False:
            return False
        return str(self.object)
