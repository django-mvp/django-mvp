"""Template tags that resolve the brand's avatar, logo and icon images."""

from typing import Any

from django import template
from django.core.exceptions import ImproperlyConfigured
from django.utils.module_loading import import_string

from ..config import MVP_CONFIG

register = template.Library()


@register.simple_tag
def avatar_url(user: Any, size: str):
    """Return the URL for a user's avatar image at a given size.

    The implementation is resolved from the ``MVP_AVATAR_URL_FUNCTION``
    setting, a callable accepting a user and size and returning a URL
    string. The default implementation returns ``None``, which falls back
    to an anonymous-user SVG icon in the avatar component.

    Args:
        user: The user to resolve an avatar for.
        size: Size keyword, e.g. "sm", "md", "lg".

    Returns:
        The avatar image URL, or ``None`` if unresolved.
    """
    func = import_string(MVP_CONFIG["brand"]["avatar_resolver"])  # type: ignore[index]
    return func(user, size)


@register.simple_tag(takes_context=True)
def logo_url(context: template.Context, height: int, theme: str = "light"):
    """Return the URL for the brand logo image at a given height and theme.

    The resolver callable is read from the ``MVP_LOGO_RESOLVER`` setting,
    accepting ``(request, height, theme)`` and returning a URL string or
    ``None``. Defaults to ``mvp.utils.logo_url`` (light-theme fallback for
    all themes — no dark logo asset is bundled).

    Args:
        context: The template context, used to read the request.
        height: Requested logo height.
        theme: "light" or "dark".

    Returns:
        The logo image URL, or "" if unresolved or the resolver errors.

    Raises:
        ImproperlyConfigured: ``MVP_LOGO_RESOLVER`` names a non-existent
            import path.
    """
    try:
        func = import_string(MVP_CONFIG["brand"]["logo_resolver"])  # type: ignore[index]
    except ImportError as exc:
        raise ImproperlyConfigured(
            f"MVP_CONFIG['brand']['logo_resolver'] '{MVP_CONFIG['brand']['logo_resolver']}' could not be imported: {exc}"  # type: ignore[index]
        ) from exc
    try:
        result = func(context.get("request"), height, theme)
    except Exception:
        return ""
    return result if result is not None else ""


@register.simple_tag(takes_context=True)
def icon_url(context: template.Context, height: int, theme: str = "light"):
    """Return the URL for the brand icon image at a given height and theme.

    The resolver callable is read from the ``MVP_ICON_RESOLVER`` setting,
    accepting ``(request, height, theme)`` and returning a URL string or
    ``None``. Defaults to ``mvp.utils.icon_url`` (light/dark routing via
    icon_light.svg / icon_dark.svg; falls back to icon.svg for unknown
    themes).

    Args:
        context: The template context, used to read the request.
        height: Requested icon height.
        theme: "light" or "dark".

    Returns:
        The icon image URL, or "" if unresolved or the resolver errors.

    Raises:
        ImproperlyConfigured: ``MVP_ICON_RESOLVER`` names a non-existent
            import path.
    """
    try:
        func = import_string(MVP_CONFIG["brand"]["icon_resolver"])  # type: ignore[index]
    except ImportError as exc:
        raise ImproperlyConfigured(
            f"MVP_CONFIG['brand']['icon_resolver'] '{MVP_CONFIG['brand']['icon_resolver']}' could not be imported: {exc}"  # type: ignore[index]
        ) from exc
    try:
        result = func(context.get("request"), height, theme)
    except Exception:
        return ""
    return result if result is not None else ""
