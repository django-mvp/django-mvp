"""Context processors for django-mvp."""

from django.forms import Media
from django.http import HttpRequest
from django.utils.functional import SimpleLazyObject

from .config import MVP_CONFIG
from .mounted import MountedApp
from .site_settings import get_site_settings
from .utils import site_name

__all__ = ["mvp_config"]


def mvp_config(request: HttpRequest) -> dict:
    """Provide MVP configuration and the current mounted app to all templates.

    Exposes the merged MVP_CONFIG dict as ``mvp_config`` so templates and
    Cotton components can read settings-driven configuration, e.g.
    ``{{ mvp_config.layout.sidebar.breakpoint }}``.

    ``site_name`` is the name the shell gives the site in page titles, the brand
    mark, the sidebar's back link and the search: ``MVP_CONFIG["site_name"]`` when
    set, else the current site's name, else the request's host. It needs no
    middleware, because it asks the sites framework itself. It is lazy too.

    It also exposes two lazy values that the shell reads. ``mounted_app`` is the
    app to name in the page title and the sidebar's back link, and
    ``mounted_menu`` is the menu the sidebar draws. Each is false when there is
    nothing to name or draw. Nothing is looked up until a template reads one, so
    a page that never asks pays nothing::

        {% if mounted_app %}{{ mounted_app.name }}{% endif %}

    ``icon_stylesheet_url`` is the address of ``MVP_CONFIG["icon_stylesheet"]``,
    by the rule form media uses: a full URL or a path starting with ``/`` stays
    as written, and anything else is a static file path.

    ``site_settings`` is the current site's record of the model
    ``MVP_CONFIG["site_settings"]`` names, read when a template first asks for
    it, and ``None`` when the setting is unset.

    Args:
        request: The current request.

    Returns:
        A dict with "mvp_config", "site_name", "mounted_app", "mounted_menu",
        "icon_stylesheet_url" and "site_settings".
    """
    icon_stylesheet = MVP_CONFIG["icon_stylesheet"]
    return {
        "mvp_config": MVP_CONFIG,
        "site_name": SimpleLazyObject(
            lambda: MVP_CONFIG["site_name"] or site_name(request)
        ),
        "mounted_app": SimpleLazyObject(lambda: MountedApp.shell(request).app),
        "mounted_menu": SimpleLazyObject(lambda: MountedApp.shell(request).menu),
        "icon_stylesheet_url": SimpleLazyObject(
            lambda: icon_stylesheet and Media().absolute_path(str(icon_stylesheet))
        ),
        "site_settings": SimpleLazyObject(lambda: get_site_settings(request)),
    }
