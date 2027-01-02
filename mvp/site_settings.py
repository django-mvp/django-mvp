"""Settings that belong to the running site, edited by administrators in the admin.

A project subclasses :class:`SiteSettings` with its own fields, registers the
subclass with :class:`SiteSettingsAdmin`, and names it in
``MVP_CONFIG["site_settings"]``. Each ``Site`` has at most one record, created
with its defaults the first time it is read. Templates read the current site's
record as ``site_settings``. See docs/developer/site-settings.md.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Self

from django.apps import apps
from django.contrib import admin
from django.contrib.sites.shortcuts import get_current_site
from django.core.cache import cache
from django.core.exceptions import PermissionDenied
from django.db import models
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from mvp.config import MVP_CONFIG

if TYPE_CHECKING:
    from django.contrib.sites.models import Site

__all__ = ["SiteSettings", "SiteSettingsAdmin", "get_site_settings"]


class SiteSettings(models.Model):
    """The base of a project's site settings: one record per ``Site``.

    Subclass it, add the fields the site needs (each with a default, so a new
    site's record can be created without input), and run ``makemigrations``.
    Read a site's record with :meth:`for_site` or :meth:`current`, never with a
    query of your own: those create the record when it is missing and keep it in
    the cache, which saving or deleting the record clears.

    Attributes:
        site: The site these settings belong to.
    """

    # Named by label, so importing this module never needs the sites framework:
    # a project without it imports django-mvp's context processor.
    site: models.OneToOneField[Site, Site] = models.OneToOneField(
        "sites.Site",
        on_delete=models.CASCADE,
        related_name="+",
        verbose_name=_("site"),
        help_text=_("The site these settings belong to."),
    )

    class Meta:
        abstract = True

    def __str__(self) -> str:
        """Name the site the settings belong to."""
        return str(self.site)

    @classmethod
    def cache_key(cls, site_id: int) -> str:
        """Return the cache key a site's record is kept under.

        Args:
            site_id: The site's primary key.

        Returns:
            A key naming the model and the site.
        """
        return f"mvp-site-settings:{cls._meta.label_lower}:{site_id}"

    @classmethod
    def for_site(cls, site: Site) -> Self:
        """Return ``site``'s record, creating it with its defaults if missing.

        Args:
            site: The site to read the settings of.

        Returns:
            The record, from the cache when it is there.
        """
        key = cls.cache_key(site.pk)
        found = cache.get(key)
        if found is None:
            manager = cls.objects  # type: ignore[attr-defined]
            found = manager.get_or_create(site=site)[0]
            cache.set(key, found)
        return found  # type: ignore[no-any-return]

    @classmethod
    def current(cls, request: HttpRequest | None = None) -> Self:
        """Return the current site's record.

        The site is ``request.site`` when ``CurrentSiteMiddleware`` set it, else
        the one the sites framework finds for the request, and the one
        ``SITE_ID`` names when there is no request, such as in a management
        command or an email.

        Args:
            request: The request being served, or ``None``.

        Returns:
            The current site's record.
        """
        from django.contrib.sites.models import Site

        site = getattr(request, "site", None)
        if not isinstance(site, Site):
            site = (
                get_current_site(request)
                if request is not None
                else Site.objects.get_current()
            )
        return cls.for_site(site)  # type: ignore[arg-type]

    def save(self, *args: Any, **kwargs: Any) -> None:
        """Save the record and drop its site's cached copy."""
        super().save(*args, **kwargs)
        cache.delete(self.cache_key(self.site_id))  # type: ignore[attr-defined]

    def delete(self, *args: Any, **kwargs: Any) -> Any:
        """Delete the record and drop its site's cached copy."""
        key = self.cache_key(self.site_id)  # type: ignore[attr-defined]
        result = super().delete(*args, **kwargs)
        cache.delete(key)
        return result


def get_site_settings(request: HttpRequest | None = None) -> SiteSettings | None:
    """Return the current site's record of the model ``MVP_CONFIG`` names.

    Args:
        request: The request being served, or ``None`` outside a request.

    Returns:
        The record, or ``None`` when ``MVP_CONFIG["site_settings"]`` is unset.
    """
    label = MVP_CONFIG["site_settings"]
    if not label:
        return None
    model = apps.get_model(str(label))
    return model.current(request)  # type: ignore[no-any-return,attr-defined]


class SiteSettingsAdmin(admin.ModelAdmin):
    """The admin for a :class:`SiteSettings` subclass.

    With one site, the list goes straight to that site's record. With several,
    it lists one record per site, and adding is offered only while a site has
    none. A second record for the same site is refused by the form.
    """

    def changelist_view(
        self, request: HttpRequest, extra_context: dict[str, Any] | None = None
    ) -> HttpResponse:
        """Open the only site's record instead of a list of one."""
        from django.contrib.sites.models import Site

        if not self.has_view_or_change_permission(request):
            raise PermissionDenied
        sites = Site.objects.all()[:2]
        if len(sites) == 1:
            record = self.model.for_site(sites[0])  # type: ignore[attr-defined]
            opts = self.model._meta
            return redirect(
                reverse(
                    f"admin:{opts.app_label}_{opts.model_name}_change",
                    args=[record.pk],
                    current_app=self.admin_site.name,
                )
            )
        return super().changelist_view(request, extra_context)

    def has_add_permission(self, request: HttpRequest) -> bool:
        """Offer adding only while some site has no record."""
        from django.contrib.sites.models import Site

        if not super().has_add_permission(request):
            return False
        taken = self.model._default_manager.values("site")
        return Site.objects.exclude(pk__in=taken).exists()
