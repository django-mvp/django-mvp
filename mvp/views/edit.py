"""Form, create, update and delete views with redirect and message handling."""

import logging
from collections import Counter, defaultdict
from functools import cached_property
from itertools import chain
from typing import Any
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth import get_permission_codename
from django.contrib.auth.views import RedirectURLMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.core.exceptions import ImproperlyConfigured
from django.db.models import QuerySet
from django.db.models.deletion import Collector, ProtectedError, RestrictedError
from django.http import HttpResponseRedirect
from django.urls import NoReverseMatch, reverse
from django.utils.functional import Promise
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.text import camel_case_to_spaces
from django.utils.translation import gettext_lazy as _
from django.views import generic

from ..forms import DeleteConfirmForm
from ..utils import model_label
from .base import BaseTemplateNameMixin, PageWidth
from .detail import PageObjectMixin
from .inline import InlinesMixin

__all__ = [
    "MVPCreateView",
    "MVPDeleteView",
    "MVPFormBase",
    "MVPFormView",
    "MVPModelFormBase",
    "MVPUpdateView",
    "NextURLMixin",
    "RelatedRecords",
]


logger = logging.getLogger(__name__)


class NextURLMixin(RedirectURLMixin):
    """Mixin to determine the next URL to redirect to after form submission.

    Every return address a page accepts, ``next`` here and ``back`` on the delete
    page, passes ``get_return_url()``. Django's ``success_url_allowed_hosts`` lets
    a project allow a second host.
    """

    def get_return_url(self, candidate):
        """Return ``candidate`` when it is safe to send the visitor to, else ``None``.

        A path on this site, or an address on a host the view allows, passes. A bare
        word (``"list"``), another host and an unsafe scheme do not. Each refusal is
        logged at debug level.

        Args:
            candidate: A return address taken from the request, or ``None``.

        Returns:
            ``candidate`` when safe, otherwise ``None``.
        """
        if not candidate:
            return None
        if (
            candidate.startswith("/") or "://" in candidate
        ) and url_has_allowed_host_and_scheme(
            url=candidate,
            allowed_hosts=self.get_success_url_allowed_hosts(),
            require_https=self.request.is_secure(),
        ):
            return candidate
        logger.debug(
            "return address %r rejected (unsafe or cross-origin); "
            "falling back to default destination.",
            candidate,
        )
        return None

    def get_next_candidate(self):
        """Return the raw next URL candidate from the request, without validation.

        On POST, an explicit ``next`` value (the hidden field carrying a caller-
        supplied ``?next=`` through the form) always wins. ``default_next`` — the
        name/value pair contributed by whichever submit button was clicked, e.g.
        "Save & continue" → ``default_next=list`` — is consulted only when no
        explicit ``next`` was supplied. A button must never override a caller's
        destination; it only proposes one when the caller didn't ask for a
        specific place to land.

        Returns:
            The unvalidated ``next`` candidate, or ``None`` when the request has none.
        """
        if self.request.method == "POST":
            return self.request.POST.get("next") or self.request.POST.get(
                "default_next"
            )
        return self.request.GET.get("next")

    def get_next_url(self):
        """Return a validated ``next`` URL from the current request, or ``None``.

        On POST requests reads from POST data; on GET requests reads from the
        query string. The candidate URL is validated against the current host
        via ``url_has_allowed_host_and_scheme`` to prevent open redirects.

        Validation is ``get_return_url()``'s: bare words and other hosts are refused.

        Returns:
            Validated URL path, or ``None`` if absent or unsafe.
        """
        return self.get_return_url(self.get_next_candidate())

    def get_context_data(self, **kwargs):
        """Add the validated ``next`` URL to the context as ``next_url``."""
        context = super().get_context_data(**kwargs)
        context["next_url"] = self.get_next_url()
        return context


class MVPFormBase(
    SuccessMessageMixin, BaseTemplateNameMixin, NextURLMixin, PageObjectMixin
):
    """Base class for form views: page layout, ``next`` handling and redirects."""

    base_template_name = "form_view.html"
    page_class = "mvp-form-page"
    page_width = PageWidth.NARROW

    def get_next_url(self):
        """Extend NextURLMixin by resolving CRUD shorthands into real URLs.

        If the candidate is a recognised CRUD shorthand it is reversed via
        ``reverse_crud_url()``, whatever the ``show_*_action`` flags say, and the
        resulting URL is returned directly, bypassing the open-redirect validation
        (the resolved URL is always same-origin).  When resolution fails (no such
        URL, no model, or no pk available yet on a create view) ``None`` is
        returned, because the candidate came from the request, not from the
        developer.

        Returns:
            The resolved or validated URL, or ``None`` when there is none.
        """
        candidate = self.get_next_candidate()
        if candidate and candidate in self.crud_views:
            try:
                url = self.reverse_crud_url(candidate)
            except (NoReverseMatch, ImproperlyConfigured):
                url = None  # No such URL, or no model on this view.
            if url is None:
                logger.debug(
                    "next shorthand %r could not be resolved; falling back to default destination.",
                    candidate,
                )
            return url
        return super().get_next_url()

    def get_context_data(self, **kwargs):
        """Say whether the page can offer the list and edit save destinations."""
        context = super().get_context_data(**kwargs)
        context["offer_save_destinations"] = self.get_model_class_or_none() is not None
        return context

    def get_success_url(self):
        """Prefer a validated ``next`` URL or CRUD shorthand over ``success_url``.

        Returns:
            The URL to redirect to.

        Raises:
            ImproperlyConfigured: If there is no ``next`` URL and no ``success_url``.
        """
        if next_url := self.get_next_url():
            return next_url
        if getattr(self, "success_url", None):
            return str(self.success_url)
        raise ImproperlyConfigured(
            f"'{self.__class__.__name__}' must define 'success_url' or override 'get_success_url()'."
        )


class MVPModelFormBase(MVPFormBase):
    """Base class for model form views, with model-aware titles and messages."""

    page_title: str | Promise = ""

    def get_page_title(self) -> str:
        """Return a model-aware page title, or the explicit override if set.

        When ``page_title`` is not falsy, it is interpolated with the model's
        title-cased ``verbose_name``. For ``page_title = _("Create %(verbose_name)s")``
        a ``Product`` model gives ``"Create Product"``, and a model with
        ``verbose_name = "order line"`` gives ``"Create Order Line"``.

        Returns:
            The page title to display, or ``""`` when ``page_title`` is unset.
        """
        if not self.page_title:
            return ""
        return self.page_title % {"verbose_name": model_label(self.get_model_class())}

    def get_success_message(self, cleaned_data: dict[str, Any]):
        """Return the interpolated success message for this form submission.

        ``%(verbose_name)s`` is always substituted with the model's verbose name.
        Any other ``%(key)s`` placeholders present in ``success_message`` are
        filled from ``cleaned_data``; keys absent from ``cleaned_data`` (e.g.
        ``%(name)s`` on a delete view, which has no form fields) silently
        substitute ``""`` via ``collections.defaultdict(str)`` — no
        ``KeyError`` is raised.

        Args:
            cleaned_data: Validated form field values (may be empty on delete views).

        Returns:
            The formatted success message.
        """
        data = defaultdict(str, cleaned_data)
        data["verbose_name"] = self.model_meta.verbose_name
        return self.success_message % data

    def get_url_kwargs(self, action: str) -> dict | None:
        """Extend base URL kwargs with a CreateView fallback.

        After saving a new object ``self.kwargs`` is still empty, but
        ``self.object`` now has a pk, so we use that to allow ``next=detail``
        redirects after creation.

        Args:
            action: The CRUD action being linked, e.g. ``"detail"``.

        Returns:
            The kwargs for ``reverse()``, or ``None`` to suppress the action.
        """
        result = super().get_url_kwargs(action)
        if result is not None:
            return result
        if obj := getattr(self, "object", None):
            return {self.pk_url_kwarg: obj.pk}  # type: ignore[attr-defined]
        return None

    def resolve_success_url(self, raw: str) -> str:
        """Turn a ``success_url`` into the address to redirect to.

        A string containing ``/`` is a path, filled in from the record's fields as
        Django's own ``success_url`` is (``"/products/{id}/"``). Any other string
        must be a CRUD shorthand (``"list"``, ``"detail"`` …), reversed from its
        registered URL name whatever the ``show_*_action`` flags say.

        Args:
            raw: The view's ``success_url``.

        Returns:
            The URL to redirect to.

        Raises:
            NoReverseMatch: A shorthand names a URL that is not registered.
            ImproperlyConfigured: ``raw`` is neither a path nor a shorthand, or
                the shorthand needs a record the view does not have.
        """
        if "/" in raw:
            obj = getattr(self, "object", None)
            return raw.format(**obj.__dict__) if obj is not None else raw
        if raw not in self.crud_views:
            raise ImproperlyConfigured(
                f"'{type(self).__name__}.success_url' is {raw!r}, which is neither "
                f"a path (it has no '/') nor one of {', '.join(self.crud_views)}."
            )
        url = self.reverse_redirect_url(raw)
        if url is None:
            raise ImproperlyConfigured(
                f"'{type(self).__name__}.success_url' is {raw!r}, which needs a "
                f"record the view does not have here. Set a path instead."
            )
        return url

    def reverse_redirect_url(self, action: str) -> str | None:
        """Reverse ``action``'s URL for a redirect.

        Args:
            action: The CRUD action to reverse, e.g. ``"list"``.

        Returns:
            The URL, or ``None`` when ``get_url_kwargs`` returns ``None``.

        Raises:
            NoReverseMatch: No URL is registered under the action's name.
        """
        try:
            return self.reverse_crud_url(action)
        except NoReverseMatch as exc:
            raise NoReverseMatch(
                f"{exc} Or set 'success_url' on {type(self).__name__} to a path."
            ) from exc

    def get_success_url(self):
        """Fall back from ``next`` and ``success_url`` to ``get_absolute_url()``.

        Returns:
            The URL to redirect to.

        Raises:
            NoReverseMatch: ``success_url`` is a shorthand whose URL is not
                registered.
            ImproperlyConfigured: If no ``next`` URL, ``success_url`` or
                ``get_absolute_url()`` is available.
        """
        if next_url := self.get_next_url():
            return next_url

        if raw := getattr(self, "success_url", None):
            return self.resolve_success_url(str(raw))

        obj = getattr(self, "object", None)
        if obj is not None and callable(getattr(obj, "get_absolute_url", None)):
            return obj.get_absolute_url()

        raise ImproperlyConfigured(
            f"'{self.__class__.__name__}' could not determine a redirect URL. "
            f"Set 'success_url' (e.g. 'list'), or ensure the model defines "
            f"'get_absolute_url()'."
        )


class MVPFormView(MVPFormBase, generic.FormView):
    """FormView for a form with no model behind it, rendered in the page layout.

    Combines ``MVPFormBase`` with Django's ``FormView``, so it inherits their
    attributes and methods.

    Attributes:
        page_class: CSS class(es) applied to the page wrapper.

    Example:
        class ContactView(MVPFormView):
            form_class = ContactForm
            success_url = "/contact/success/"
            page_title = "Contact Us"
    """

    page_class = "mvp-form-page"

    def get_success_message(self, cleaned_data: dict[str, Any]):
        """Return the interpolated success message for a non-model form submission.

        Unlike :meth:`MVPModelFormBase.get_success_message`, this method does
        **not** inject ``verbose_name`` into the substitution dict — there is no
        model associated with a plain ``FormView``.  Any ``%(key)s`` placeholder
        absent from ``cleaned_data`` silently substitutes ``""`` via
        ``collections.defaultdict(str)``; no ``KeyError`` is raised.

        Args:
            cleaned_data: Validated form field values from the submitted form.

        Returns:
            The formatted success message, or ``""`` when ``success_message`` is
            falsy.
        """
        if not self.success_message:
            return ""
        data = defaultdict(str, cleaned_data)
        return self.success_message % data

    def get_page_title(self):
        """Return the page title for this form view.

        When :attr:`page_title` is set (truthy), returns it directly.
        When :attr:`page_title` is falsy (unset or empty), derives a readable
        default from the concrete class name using
        :func:`django.utils.text.camel_case_to_spaces` and capitalises each
        word with ``.title()``.

        Returns:
            The page title to display in the template.
        """
        if self.page_title:
            return str(self.page_title)
        return camel_case_to_spaces(self.__class__.__name__).title()


class MVPCreateView(InlinesMixin, MVPModelFormBase, generic.CreateView):
    """CreateView rendered in the page layout, with an optional set of inlines.

    Set ``inlines`` to add one or more related row sets to the page — see
    ``InlinesMixin``. Leaving ``inlines`` unset is a no-op: the view behaves
    exactly like a plain ``CreateView``.
    """

    page_title = _("Create %(verbose_name)s")
    page_class = "mvp-form-page mvp-create-page"
    success_message = _("%(verbose_name)s successfully created.")

    def get_success_message(self, cleaned_data):
        """Capitalise ``verbose_name`` so the message opens with a capital letter."""
        data = defaultdict(str, cleaned_data)
        data["verbose_name"] = model_label(self.get_model_class())
        return self.success_message % data


class MVPUpdateView(InlinesMixin, MVPModelFormBase, generic.UpdateView):
    """Concrete model update view with zero-config page layout integration.

    A minimal subclass needs only ``model`` and ``fields``; everything else is
    auto-derived from the model's ``verbose_name``.  The page title, breadcrumb,
    and delete-button visibility all adapt automatically to whatever CRUD directory
    the developer has configured.

    Set ``inlines`` to add one or more related row sets to the page — see
    ``InlinesMixin``. Leaving ``inlines`` unset is a no-op: the view behaves
    exactly like a plain ``UpdateView``.

    Config:
        page_title (str | lazy str): Interpolation template for the page heading.
            Defaults to ``_("Update %(verbose_name)s")``; ``%(verbose_name)s`` is
            replaced at runtime with the title-cased model verbose name.
        page_class (str): CSS class(es) applied to the page wrapper.
            Defaults to ``"mvp-form-page mvp-update-page"``.
        success_message (str | lazy str): Flash message template shown after a
            successful save.  ``%(verbose_name)s`` is replaced with the
            title-cased model verbose name (e.g. "Product").
            Defaults to ``_("%(verbose_name)s successfully updated.")``.
        success_url (str | None): Redirect target after save.  Accepts literal
            URL paths or CRUD action shorthands (``"list"``, ``"detail"``).
            Defaults to ``None`` (falls back to ``get_absolute_url()`` then
            ``ImproperlyConfigured``).
        fields (list[str]): Required. Model fields to include in the form.
        model (Model): Required. The Django model class to update.

    Override hooks:
        get_breadcrumbs(): Returns the three-level breadcrumb list.  Override to
            replace the default list → detail → form structure.
        get_delete_url(): Returns the delete-button href with ``?back`` and
            ``?next`` params, or ``""`` when the delete view is not registered.
        get_page_title(): Inherited from ``MVPModelFormBase``; interpolates
            ``page_title`` with the model's title-cased ``verbose_name``.
        get_success_message(cleaned_data): Inherited from ``MVPModelFormBase``;
            interpolates ``success_message`` with ``verbose_name`` and
            ``cleaned_data``.
        get_success_url(): Inherited from ``MVPModelFormBase``; priority chain:
            next URL → ``success_url`` → ``object.get_absolute_url()``.

    Example::

        class ProductUpdateView(MVPUpdateView):
            model = Product
            fields = ["name", "slug", "price"]
            show_list_action = True
            show_detail_action = True
            show_delete_action = True
    """

    page_title = _("Update %(verbose_name)s")
    page_class = "mvp-form-page mvp-update-page"
    success_message = _("%(verbose_name)s successfully updated.")

    def get_context_data(self, **kwargs):
        """Add the delete button's URL to the context as ``delete_url``."""
        context = super().get_context_data(**kwargs)
        context["delete_url"] = self.get_delete_url()
        return context

    def get_breadcrumbs(self):
        """Return the list of breadcrumb items for the form view.

        By default, includes a link back to the list view, a link to the detail
        view (gated by ``show_detail_action``), and a final item for the current
        form.  When a permission is falsy the affected breadcrumb renders as plain
        text (the ``href|yesno`` filter in the Cotton breadcrumbs component handles
        the ``None``/empty-href case automatically).

        Returns:
            Breadcrumb items, each with ``"text"`` and an optional ``"href"``.
        """
        return [
            {"text": self.get_list_title(), "href": self.resolve_crud_url("list")},
            {"text": str(self.object), "href": self.resolve_crud_url("detail")},
            {"text": self.get_page_title() or _("Edit")},
        ]

    def get_delete_url(self):
        """Return the URL to use for the delete view link in the form header.

        Routes through ``resolve_crud_url("delete")`` so that
        ``show_delete_action`` gates the URL. Appends
        ``?back=<update url>&next=<list url>`` so the delete view redirects to the
        list after successful deletion; the list address is there whether or not
        the list link is shown.

        Returns:
            URL for the delete view link, or empty string when suppressed.
        """
        url = self.resolve_crud_url("delete")
        if not url:
            return ""
        # Not resolve_crud_url("update"): that gates on show_update_action (default
        # False) and would silently drop the back URL.
        try:
            back_url = reverse(
                self._get_view_name("update"), kwargs=self.get_url_kwargs("update")
            )
        except NoReverseMatch:
            back_url = ""
        try:
            next_url = self.reverse_crud_url("list") or ""
        except NoReverseMatch:
            next_url = ""
        params = urlencode({"back": back_url, "next": next_url})
        return f"{url}?{params}"


class RelatedRecords:
    """The records of one model that a delete would remove, read only as far as asked.

    Django's collector hands back some of them as instances it has already
    loaded and others as querysets it has not run. ``len()`` counts them
    (``COUNT`` for a queryset), slicing fetches only the rows asked for, and
    iterating reads them all.
    """

    def __init__(self, sources):
        self.sources = sources

    @cached_property
    def total(self) -> int:
        """Return how many records there are, counting without loading them."""
        return sum(
            source.count() if isinstance(source, QuerySet) else len(source)
            for source in self.sources
        )

    def __len__(self) -> int:
        """Return how many records there are."""
        return self.total

    def __iter__(self):
        """Iterate over every record, loading them all."""
        return chain.from_iterable(self.sources)

    def __getitem__(self, key: slice) -> list:
        """Return the records a slice picks, fetching no more than that."""
        stop = key.stop
        rows: list = []
        for source in self.sources:
            if stop is not None and len(rows) >= stop:
                break
            room = None if stop is None else stop - len(rows)
            rows.extend(
                source[:room] if isinstance(source, QuerySet) else list(source)[:room]
            )
        return rows[key]


class MVPDeleteView(MVPModelFormBase, generic.DeleteView):
    """DeleteView rendered in the page layout, covering four deletion scenarios.

    Scenarios (all configurable via class attributes):

    1. **Basic** (default) — warning message, Go Back, Delete button.
    2. **Related objects summary** — opt-in; shows cascade-deleted related records
       before the user commits. Set ``show_related_objects = True``.
    3. **Protected object** — auto-detected; shows which records block deletion,
       hides the Delete button.
    4. **Type-to-confirm** — opt-in; user must type ``confirmation_value`` into an
       input before the Delete button becomes active.
       Set ``require_confirmation = True``.

    Config:
        show_related_objects (bool): Show a summary of cascade-deleted related
            records. Defaults to ``False``.
        require_confirmation (bool): Require the user to type the object name (or
            a custom string) before deletion proceeds. Defaults to ``False``.
        confirmation_label (str): Label for the confirmation input.
            Defaults to ``"Type the name to confirm"``.
        related_objects_max_per_group (int): Maximum number of related objects
            shown per group before an overflow note is displayed.
            Defaults to ``25``.
        related_objects_attrs (dict): Attributes passed straight to daisy-cotton's
            alert that presents the related-objects summary, e.g.
            ``{"variant": "warning"}`` when the cascade is more consequential
            than a routine cleanup. The alert accepts the variants ``info``,
            ``success``, ``warning`` and ``error``. A view that sets it replaces
            the default rather than adding to it. Defaults to
            ``{"variant": "info"}``.

    The page names the records that block a delete, and the ones it would remove,
    only for models the person has the ``view`` permission on. For every other
    model it shows how many there are. These lists do not follow the view's
    ``get_queryset``: a site that scopes records by owner overrides the hooks below.

    Override hooks:
        get_confirmation_value(): Returns the string the user must type.
            Defaults to ``str(self.object)``.
        can_view_related(model): Returns whether the person may be shown the
            names of that model's records. Defaults to the ``view`` permission.
        filter_related_objects(model, instances): Returns those of the listed
            related records that the person may be shown. Defaults to all of
            them when ``can_view_related(model)`` is true, otherwise none.
        get_protected_display(objs): Returns those of the records that block the
            delete that the person may be shown. Defaults to those of a model
            ``can_view_related`` allows.
        get_back_url(): Returns the URL for the Go Back button.
            Reads ``?back`` from the query string, falling back to the list URL,
            then to ``object.get_absolute_url()`` when there is no list URL. No
            button renders when neither is available.
        get_breadcrumbs(): Returns a three-item breadcrumb list: List → Detail → Delete.
        get_success_url(): Redirect priority: ``?next=`` → ``success_url`` → list URL.
            Does NOT use ``object.get_absolute_url()`` (the object no longer exists
            after deletion).

    Example::

        class ArticleDeleteView(MVPDeleteView):
            model = Article
            require_confirmation = True  # user must type article title
            show_related_objects = True  # preview cascade deletes


        class DatasetDeleteView(MVPDeleteView):
            model = Dataset
            show_related_objects = True
            related_objects_attrs = {"variant": "warning"}  # a consequential cascade
    """

    base_template_name = "delete_view.html"
    page_class = "mvp-delete-page"
    page_title = _("Delete %(verbose_name)s")
    success_message = _("%(verbose_name)s successfully deleted.")

    show_related_objects: bool = False
    require_confirmation: bool = False
    confirmation_label: str | Promise = _("Type the name to confirm")
    related_objects_max_per_group: int = 25
    related_objects_attrs: dict[str, Any] = {"variant": "info"}

    def get_breadcrumbs(self):
        """Return the three-level breadcrumb list: List → Detail → Delete.

        Returns:
            Breadcrumb items, each with ``"text"`` and an optional ``"href"``.
        """
        return [
            {"text": self.get_list_title(), "href": self.resolve_crud_url("list")},
            {"text": str(self.object), "href": self.resolve_crud_url("detail")},
            {"text": self.get_page_title() or _("Delete")},
        ]

    def get_confirmation_value(self) -> str:
        """Return the string the user must type. Override to customise.

        Returns:
            The confirmation string; ``str(self.object)`` by default.
        """
        return str(self.object)

    def _collect_deletion_data(self):
        """Use Django's Collector to inspect what would happen on delete.

        Nothing the cascade would remove is loaded here that Django's collector
        has not loaded itself; the cascades it runs as fast deletes stay
        querysets until the summary reads them.

        Returns:
            A ``(related, protected)`` pair. ``related`` maps each model to a
            ``RelatedRecords`` of what a cascade would delete (excluding the
            object itself), and is empty when protected. ``protected`` lists the
            objects blocking deletion via PROTECT or RESTRICT, and is empty when
            deletion is safe.
        """
        using = self.object._state.db
        collector = Collector(using=using)
        try:
            collector.collect([self.object])
        except ProtectedError as exc:
            return {}, list(exc.protected_objects)
        except RestrictedError as exc:
            return {}, list(exc.restricted_objects)

        sources = defaultdict(list)
        for model, instances in collector.data.items():
            if model is not type(self.object) and instances:
                sources[model].append(instances)

        # Django moves cascades with no children or signal listeners to
        # `fast_deletes`; they are deleted all the same, so reading only
        # `collector.data` would omit the commonest cascade there is.
        for queryset in collector.fast_deletes:
            if queryset.model is not type(self.object):
                sources[queryset.model].append(queryset)

        return {model: RelatedRecords(found) for model, found in sources.items()}, []

    @cached_property
    def deletion_data(self):
        """The ``(related, protected)`` pair, collected once per request."""
        return self._collect_deletion_data()

    def can_view_related(self, model) -> bool:
        """Return whether the person may be shown the names of ``model``'s records.

        Args:
            model: A model a delete would remove records of, or that blocks it.

        Returns:
            ``True`` when the person has the model's ``view`` permission.
        """
        codename = get_permission_codename("view", model._meta)
        permission = f"{model._meta.app_label}.{codename}"
        return self.request.user.has_perm(permission)  # type: ignore[union-attr]

    def filter_related_objects(self, model, instances) -> list:
        """Return the related records the page may name for ``model``.

        Override to follow your own scoping, for example the owner of a record.
        Records left out are counted, never named.

        Args:
            model: The model the records belong to.
            instances: The records the summary would list, at most
                ``related_objects_max_per_group`` of them.

        Returns:
            The instances the person may be shown.
        """
        return list(instances) if self.can_view_related(model) else []

    def get_protected_display(self, objs) -> list:
        """Return the records blocking the delete that the page may name.

        Override to follow your own scoping. Records left out are counted per
        model, never named.

        Args:
            objs: Every record that blocks the delete.

        Returns:
            The objects the person may be shown.
        """
        return [obj for obj in objs if self.can_view_related(type(obj))]

    def get_form_class(self):
        """Use ``DeleteConfirmForm`` when ``require_confirmation`` is set."""
        if self.require_confirmation:
            return DeleteConfirmForm
        return super().get_form_class()

    def get_form_kwargs(self):
        """Pass the confirmation value and label to the form when it is required."""
        kwargs = super().get_form_kwargs()
        if self.require_confirmation:
            kwargs["confirmation_value"] = self.get_confirmation_value()
            kwargs["confirmation_label"] = self.confirmation_label
        return kwargs

    def form_valid(self, form):
        """Delete the object and add the success message before redirecting."""
        success_url = self.get_success_url()
        self.object.delete()
        messages.success(self.request, self.get_success_message({}))
        return HttpResponseRedirect(success_url)

    def get_back_url(self) -> str:
        """Return the URL for the Go Back button.

        Reads ``?back`` from the GET query string, validates it with
        ``get_return_url()``, and falls back to the list URL. When the page's action
        directory carries no list entry, falls back further to the object's
        own ``get_absolute_url()`` — the record still exists at the moment a
        deletion confirmation page is drawn, so there is always a sensible
        destination. Returns ``""`` (no button rendered) only when neither is
        available.

        Returns:
            Validated back URL, list URL, the object's absolute URL, or ``""``.
        """
        if back := self.get_return_url(self.request.GET.get("back")):
            return back

        list_url = self.resolve_crud_url("list")
        if list_url:
            return list_url

        obj = getattr(self, "object", None)
        get_absolute_url = getattr(obj, "get_absolute_url", None)
        if callable(get_absolute_url):
            try:
                return get_absolute_url() or ""
            except NoReverseMatch:
                # A model may declare get_absolute_url for a route the project
                # never mounted. Anything else raised by a consumer's own method
                # is a bug in it and must not be swallowed here.
                return ""

        return ""

    def get_success_url(self):
        """Fall back from ``next`` and ``success_url`` to the registered list URL.

        Returns:
            The URL to redirect to.

        Raises:
            NoReverseMatch: No ``success_url`` is set and no URL is registered
                under the list action's name. The message names it.
            ImproperlyConfigured: The list URL needs kwargs this view cannot supply.
        """
        if next_url := self.get_next_url():
            return next_url

        if raw := getattr(self, "success_url", None):
            return self.resolve_success_url(str(raw))

        # Not object.get_absolute_url(): the object no longer exists after deletion.
        if url := self.reverse_redirect_url("list"):
            return url

        raise ImproperlyConfigured(
            f"'{type(self).__name__}' could not determine a redirect URL. "
            f"Set 'success_url' (e.g. 'list')."
        )

    def get_context_data(self, **kwargs):
        """Add the deletion preview, protection state and confirmation fields."""
        context = super().get_context_data(**kwargs)

        related_map, protected = self.deletion_data

        shown_protected = self.get_protected_display(protected)
        shown = set(shown_protected)
        hidden_protected = Counter(
            model_label(type(obj), plural=True) for obj in protected if obj not in shown
        )

        context["is_protected"] = bool(protected)
        context["protected_objects"] = shown_protected
        context["protected_hidden"] = list(hidden_protected.items())
        context["require_confirmation"] = self.require_confirmation
        context["confirmation_value"] = (
            self.get_confirmation_value() if self.require_confirmation else ""
        )
        context["confirmation_label"] = self.confirmation_label

        # A protected record cannot be deleted, so the page offers no Delete
        # button — and the confirmation field that would sit above it has
        # nothing to submit to. Drop the form so the page renders neither.
        if protected:
            context["form"] = None

        context["related_objects"] = []
        context["related_hidden"] = []
        if self.show_related_objects and not protected:
            cap = self.related_objects_max_per_group
            for model, records in related_map.items():
                if not len(records):
                    continue
                listed = self.filter_related_objects(model, records[:cap])
                label = model_label(model, plural=True)
                if listed:
                    context["related_objects"].append(
                        (label, listed, max(0, len(records) - len(listed)))
                    )
                else:
                    context["related_hidden"].append((label, len(records)))
        context["related_objects_attrs"] = self.related_objects_attrs

        context["back_url"] = self.get_back_url()

        return context

    def post(self, request, *args, **kwargs):
        """Refuse a protected delete before validating the confirmation form."""
        self.object = self.get_object()
        _, protected = self.deletion_data
        if protected:
            return self.render_to_response(self.get_context_data())
        form = self.get_form()
        return self.form_valid(form) if form.is_valid() else self.form_invalid(form)
