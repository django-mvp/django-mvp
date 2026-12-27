"""Template tags that resolve the brand's avatar, logo and icon images."""

from typing import Any

from django import template

from .. import utils

register = template.Library()


@register.simple_tag
def avatar_url(user: Any, size: str):
    """Return the URL for a user's avatar image at a given size.

    The resolver is the function ``MVP_CONFIG["brand"]["avatar_resolver"]`` names,
    called with the user and size. The default returns ``None``, which falls back
    to an anonymous-user SVG icon in the avatar component.

    Args:
        user: The user to resolve an avatar for.
        size: Size keyword, e.g. "sm", "md", "lg".

    Returns:
        The avatar image URL, or ``None`` if unresolved or the resolver fails.

    Raises:
        ImproperlyConfigured: The resolver's path does not import.
    """
    return utils.call_brand_resolver("avatar_resolver", None, user, size)


@register.simple_tag(takes_context=True)
def logo_url(context: template.Context, height: int, theme: str = "light"):
    """Return the URL for the brand logo image at a given height and theme.

    The resolver is the function ``MVP_CONFIG["brand"]["logo_resolver"]`` names,
    called with the request, the height and the theme. The default is
    ``mvp.utils.logo_url``, which gives the light logo for every theme when no
    dark one is bundled.

    Args:
        context: The template context, used to read the request.
        height: Requested logo height.
        theme: "light" or "dark".

    Returns:
        The logo image URL, or "" if unresolved or the resolver fails.

    Raises:
        ImproperlyConfigured: The resolver's path does not import.
    """
    return utils.call_brand_resolver(
        "logo_resolver", "", context.get("request"), height, theme
    )


@register.simple_tag(takes_context=True)
def icon_url(context: template.Context, height: int, theme: str = "light"):
    """Return the URL for the brand icon image at a given height and theme.

    The resolver is the function ``MVP_CONFIG["brand"]["icon_resolver"]`` names,
    called with the request, the height and the theme. The default is
    ``mvp.utils.icon_url``, which routes light and dark to ``icon_light.svg`` and
    ``icon_dark.svg`` and falls back to ``icon.svg`` for other themes.

    Args:
        context: The template context, used to read the request.
        height: Requested icon height.
        theme: "light" or "dark".

    Returns:
        The icon image URL, or "" if unresolved or the resolver fails.

    Raises:
        ImproperlyConfigured: The resolver's path does not import.
    """
    return utils.call_brand_resolver(
        "icon_resolver", "", context.get("request"), height, theme
    )
