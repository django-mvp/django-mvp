"""``robots.txt``, ``sitemap.xml`` and the registry of sitemaps behind it.

Both are served from ``mvp.urls`` only while ``MVP_CONFIG["seo"]`` is set. A
project adds its own sitemaps with :func:`register`, and a mounted app hands
one over through :attr:`~mvp.mounted.MountedApp.sitemap`, so its pages are
listed under whatever prefix the host mounted it at. ``django.contrib.sitemaps``
draws the XML. See docs/developer/search-engines.md.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any, cast

from django.contrib.sitemaps import Sitemap
from django.contrib.sitemaps.views import sitemap as sitemap_view
from django.contrib.sites.shortcuts import get_current_site
from django.core.exceptions import ImproperlyConfigured
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.urls import reverse

from mvp.config import MVP_CONFIG
from mvp.mounted import MountedApp

__all__ = ["register", "registry", "robots_txt", "sitemap", "sitemaps"]

#: What a sitemap may be given as: a ``Sitemap`` instance, a ``Sitemap``
#: subclass, or a function returning an instance. Django's sitemap view calls a
#: callable for its instance.
SitemapSource = Sitemap | type[Sitemap] | Callable[[], Sitemap]

#: The project's sitemaps, by name, in the order they were registered.
registry: dict[str, SitemapSource] = {}


def register(name: str, sitemap_source: SitemapSource) -> SitemapSource:
    """Add a sitemap to the site's ``sitemap.xml``.

    Call it from an ``AppConfig.ready()`` or the project's ``urls.py``.

    Args:
        name: The sitemap's name, unique in the project.
        sitemap_source: A ``Sitemap`` instance or subclass, or a function
            returning an instance.

    Returns:
        ``sitemap_source``, unchanged.

    Raises:
        ImproperlyConfigured: A sitemap is already registered under ``name``.
    """
    if name in registry:
        raise ImproperlyConfigured(f"A sitemap named {name!r} is already registered.")
    registry[name] = sitemap_source
    return sitemap_source


def sitemaps(request: HttpRequest | None = None) -> dict[str, SitemapSource]:
    """Return every sitemap ``sitemap.xml`` lists for ``request``.

    The registered ones come first, then one for each mounted app that has a
    ``sitemap`` and permits the request, keyed by the route it is mounted at so
    two mounts of one app never share a name.

    Args:
        request: The request being served, or ``None`` for ``ROOT_URLCONF``.

    Returns:
        The sitemaps by name, as Django's sitemap view takes them.
    """
    found = dict(registry)
    for mount_ in MountedApp.mounts(request):
        app = mount_.app
        if app.sitemap is None:
            continue
        if request is not None and not app.has_permission(request):
            continue
        found[f"mounted:{mount_.pattern}"] = app.sitemap
    return found


def robots_rules() -> Mapping[str, Any]:
    """Return the rules ``robots.txt`` is drawn from.

    Returns:
        ``MVP_CONFIG["seo"]["robots"]``, or an empty dict when it is not a dict.
    """
    seo = MVP_CONFIG["seo"]
    robots = seo.get("robots") if isinstance(seo, Mapping) else None
    return robots if isinstance(robots, Mapping) else {}


def robots_txt(request: HttpRequest) -> HttpResponse:
    """Return ``robots.txt``, drawn from ``mvp/seo/robots.txt``.

    Its paths come from ``MVP_CONFIG["seo"]["robots"]``, and it ends with the
    sitemap's address on the current ``Site``'s domain.

    Args:
        request: The current request.

    Returns:
        The file, as plain text.
    """
    rules = robots_rules()
    domain = get_current_site(request).domain
    address = reverse("mvp-seo-sitemap")
    context = {
        "allow": list(rules.get("allow", [])),
        "disallow": list(rules.get("disallow", [])),
        "sitemap_url": f"{request.scheme}://{domain}{address}",
    }
    return render(
        request, "mvp/seo/robots.txt", context, content_type="text/plain; charset=utf-8"
    )


def sitemap(request: HttpRequest) -> HttpResponse:
    """Return ``sitemap.xml``, listing every sitemap :func:`sitemaps` finds.

    Args:
        request: The current request.

    Returns:
        Django's sitemap response.
    """
    found = cast("dict[str, Any]", sitemaps(request))
    return sitemap_view(request, sitemaps=found)  # type: ignore[no-any-return]
