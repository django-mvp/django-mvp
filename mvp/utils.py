"""Default resolvers, icon aliases and small helpers for django-mvp."""

import functools
import json
import logging
from collections.abc import Callable
from typing import Any

from django.apps import apps
from django.conf import settings
from django.contrib.sites.shortcuts import get_current_site
from django.contrib.staticfiles import finders
from django.core.exceptions import (
    DisallowedHost,
    ImproperlyConfigured,
    ObjectDoesNotExist,
)
from django.http import HttpRequest
from django.templatetags.static import static
from django.urls import NoReverseMatch, reverse
from django.utils.module_loading import import_string
from django.utils.text import capfirst

from .config import get_config

__all__ = [
    "BS5_ICONS",
    "action_tags",
    "app_is_installed",
    "message_action",
    "model_label",
    "reverse_or_none",
    "site_name",
]

logger = logging.getLogger(__name__)


@functools.cache
def import_brand_resolver(name: str, path: str) -> Callable[..., Any]:
    """Import a brand resolver, once for each setting and path.

    Args:
        name: The key under ``MVP_CONFIG["brand"]`` that holds the path.
        path: The resolver's dotted path.

    Returns:
        The function the path names.

    Raises:
        ImproperlyConfigured: If the path does not import. The message names the
            setting.
    """
    try:
        return import_string(path)
    except ImportError as error:
        raise ImproperlyConfigured(
            f'MVP_CONFIG["brand"]["{name}"] "{path}" could not be imported: {error}'
        ) from error


def call_brand_resolver(name: str, fallback: Any, *args: Any) -> Any:
    """Call the project's brand resolver the same way for every kind.

    A resolver that raises is logged with its traceback. It then raises again
    while ``DEBUG`` is on, so the project sees its own mistake at once, and
    gives ``fallback`` in production so a page still draws.

    Args:
        name: The key under ``MVP_CONFIG["brand"]``: ``avatar_resolver``,
            ``logo_resolver`` or ``icon_resolver``.
        fallback: What to give when the resolver raises or returns ``None``.
        *args: What the resolver is called with.

    Returns:
        What the resolver returned, or ``fallback``.
    """
    path = get_config()["brand"][name]  # type: ignore[index]
    resolver = import_brand_resolver(name, path)
    try:
        result = resolver(*args)
    except Exception:
        logger.exception('MVP_CONFIG["brand"]["%s"] raised an error', name)
        if settings.DEBUG:
            raise
        return fallback
    return fallback if result is None else result


def model_label(model: Any, plural: bool = False) -> str:
    """Return the name a page uses for a model, with its first letter capitalised.

    Every title, breadcrumb and heading that names a model takes it from here, so
    the same model reads the same way everywhere. A name whose first word carries
    a capital of its own ("iPhone case") is left as written, and the name stays
    translatable because it starts from the model's own ``verbose_name``.

    Args:
        model: A model class or instance.
        plural: Use ``verbose_name_plural`` rather than ``verbose_name``.

    Returns:
        The capitalised name as a string.
    """
    meta = model._meta
    name = str(meta.verbose_name_plural if plural else meta.verbose_name)
    if any(letter.isupper() for letter in name.split(" ", 1)[0]):
        return name
    return str(capfirst(name))


def avatar_url(user: Any, size: str) -> None:
    """Default avatar resolver.

    Args:
        user: The user to resolve an avatar for.
        size: Size token requested by the avatar component, e.g. "sm", "md".
            Unused by the default resolver.

    Returns:
        None, unconditionally, so the avatar component falls back to its
        anonymous-user glyph.
    """
    return None


def logo_url(request: HttpRequest | None, height: int, theme: str) -> str:
    """Default logo resolver.

    Returns brand/logo.svg for light theme. For dark theme, returns
    brand/logo_dark.svg if that asset is present, otherwise falls back
    to brand/logo.svg. Unrecognised themes also fall back to brand/logo.svg.

    Args:
        request: The current HttpRequest, or None (e.g. management commands).
        height: Advisory max image height in pixels. Unused by the default resolver.
        theme: Theme identifier ('light', 'dark', or any other string).

    Returns:
        Static URL for the appropriate brand logo asset.
    """
    if theme == "dark" and finders.find("brand/logo_dark.svg"):
        return static("brand/logo_dark.svg")

    return static("brand/logo.svg")


def icon_url(request: HttpRequest | None, height: int, theme: str) -> str:
    """Default icon resolver.

    Returns brand/icon.svg for light theme and unrecognised themes. For dark
    theme, returns brand/icon_dark.svg if that asset is present, otherwise
    falls back to brand/icon.svg.

    Args:
        request: The current HttpRequest, or None (e.g. management commands).
        height: Advisory max image height in pixels. Unused by the default resolver.
        theme: Theme identifier ('light', 'dark', or any other string).

    Returns:
        Static URL for the appropriate brand icon asset.
    """
    if theme == "dark" and finders.find("brand/icon_dark.svg"):
        return static("brand/icon_dark.svg")

    return static("brand/icon.svg")


def app_is_installed(app_name: str) -> bool:
    """Return whether a Django app is installed.

    Args:
        app_name: The app name or app config label to check for. Either
            the full path (e.g., "crispy_forms") or a label (e.g., "admin").

    Returns:
        True if the app is installed in INSTALLED_APPS, False otherwise.

    Example:
        >>> from mvp.utils import app_is_installed
        >>> CRISPY_FORMS = app_is_installed("crispy_forms")
        >>> if CRISPY_FORMS:
        ...     from crispy_forms.helper import FormHelper
    """
    return apps.is_installed(app_name)


# Comma-separated keys declare aliases for one icon (expanded by django-easy-icons).
# Classes are checked in tests/test_utils.py against a vendored name list keyed to
# the Bootstrap Icons version in the "icon_stylesheet" default in mvp/config.py.
BS5_ICONS = {
    # Actions
    "add, plus, create": "bi bi-plus",
    "minus, dash": "bi bi-dash",
    "delete, remove, trash": "bi bi-trash",
    "edit, pencil": "bi bi-pencil",
    "copy, duplicate, clone": "bi bi-copy",
    "search, find": "bi bi-search",
    "filter": "bi bi-funnel",
    "check, tick, confirm": "bi bi-check-lg",
    "x, close, cancel": "bi bi-x-lg",
    "share": "bi bi-share",
    "copy-link, link": "bi bi-link-45deg",
    "login": "bi bi-box-arrow-in-right",
    "logout": "bi bi-box-arrow-right",
    "save": "bi bi-save2",
    "print": "bi bi-printer",
    "view, preview, eye": "bi bi-eye",
    "hide, eye-slash": "bi bi-eye-slash",
    "import, upload": "bi bi-upload",
    "export, download": "bi bi-download",
    "refresh, reload, sync": "bi bi-arrow-clockwise",
    "undo": "bi bi-arrow-counterclockwise",
    "archive": "bi bi-archive",
    "drag, move, grip": "bi bi-grip-vertical",
    # Navigation & layout
    "home, house": "bi bi-house",
    "menu": "bi bi-list",
    "account_center": "bi bi-person-gear",
    "admin-site": "bi bi-sliders",
    "overview": "bi bi-grid",
    "navbar": "bi bi-window",
    "table": "bi bi-table",
    "sidebar-left": "bi bi-layout-sidebar",
    "sidebar-right": "bi bi-layout-sidebar-reverse",
    "maximize": "bi bi-arrows-fullscreen",
    "minimize": "bi bi-arrows-angle-contract",
    "arrow-right": "bi bi-arrow-right",
    "arrow-left": "bi bi-arrow-left",
    "chevron-up": "bi bi-chevron-up",
    "chevron-down": "bi bi-chevron-down",
    "chevron-left": "bi bi-chevron-left",
    "chevron-right": "bi bi-chevron-right",
    "expand, chevron-expand": "bi bi-chevron-expand",
    "collapse, chevron-contract": "bi bi-chevron-contract",
    "grid-view, grid": "bi bi-grid-3x3-gap",
    "list-view": "bi bi-view-list",
    "more, options, kebab": "bi bi-three-dots-vertical",
    "ellipsis": "bi bi-three-dots",
    "external-link": "bi bi-box-arrow-up-right",
    # The install page
    "install": "bi bi-download",
    "install.share": "bi bi-box-arrow-up",
    "install.add": "bi bi-plus-square",
    "install.menu": "bi bi-three-dots-vertical",
    # Sorting
    # A sort control that is not currently sorting anything uses "sort"; the
    # directional pair is for a header that is showing the direction it sorted
    # by, so each has to point the way it reads.
    "sort": "bi bi-sort-down",
    "sort-asc": "bi bi-arrow-up-short",
    "sort-desc": "bi bi-arrow-down-short",
    # People
    "person, user, account": "bi bi-person",
    "people, users": "bi bi-people",
    # Settings & theme
    "settings, gear, cog, gears": "bi bi-gear",
    "configure, sliders": "bi bi-sliders",
    "code, source": "bi bi-code-slash",
    "theme.auto": "bi bi-circle-half",
    "theme.dark": "bi bi-moon-stars-fill",
    "theme.light": "bi bi-sun",
    # Communication
    "email, envelope": "bi bi-envelope",
    "phone, telephone": "bi bi-telephone",
    "chat, message, comment": "bi bi-chat-dots",
    "notification, bell": "bi bi-bell",
    "attachment, paperclip": "bi bi-paperclip",
    # Time & location
    "calendar, date": "bi bi-calendar",
    "clock, time": "bi bi-clock",
    "location, map, map-pin": "bi bi-geo-alt",
    # Files & media
    "document, file": "bi bi-file-earmark",
    "folder": "bi bi-folder",
    "image, photo": "bi bi-image",
    "video": "bi bi-camera-video",
    "audio, music": "bi bi-music-note-beamed",
    "pdf": "bi bi-file-earmark-pdf",
    "database": "bi bi-database",
    "cloud": "bi bi-cloud",
    # Security
    "lock, locked": "bi bi-lock",
    "unlock, unlocked": "bi bi-unlock",
    "key, password": "bi bi-key",
    # Social
    "github": "bi bi-github",
    "facebook": "bi bi-facebook",
    "twitter": "bi bi-twitter-x",
    "reddit": "bi bi-reddit",
    "pinterest": "bi bi-pinterest",
    "linkedin": "bi bi-linkedin",
    "youtube": "bi bi-youtube",
    "instagram": "bi bi-instagram",
    "whatsapp": "bi bi-whatsapp",
    "telegram": "bi bi-telegram",
    "mastodon": "bi bi-mastodon",
    "bluesky": "bi bi-bluesky",
    "discord": "bi bi-discord",
    "slack": "bi bi-slack",
    # Misc glyphs
    "circle": "bi bi-circle",
    "globe": "bi bi-globe",
    "life-preserver": "bi bi-life-preserver",
    "help, question": "bi bi-question-circle",
    "star, favorite": "bi bi-star",
    "bookmark": "bi bi-bookmark",
    # Status (keyed to alert/badge variant names so a component can pass
    #    its variant straight through to <c-icon>)
    "info": "bi bi-info-circle-fill",
    "success, dropdown_check": "bi bi-check-circle-fill",
    "warning": "bi bi-exclamation-triangle-fill",
    "error": "bi bi-x-circle-fill",
}


#: What an action's tags start with, so they are never taken for ordinary tags.
MESSAGE_ACTION_PREFIX = "mvp-action:"


def action_tags(label, url, *, method="get", target="", swap="outerHTML"):
    """Return the ``extra_tags`` that give a Django message one action.

    Pass the result as ``extra_tags`` to any of Django's messages calls. The
    message is then drawn with a link, or with a button that posts, beside its
    text, and it stays until it is used or dismissed.

    Args:
        label: The words of the link or button, such as ``"Undo"``.
        url: Where the link goes, or where the button posts.
        method: ``"get"`` draws a link, ``"post"`` a button in a form that posts
            to ``url`` with the CSRF token.
        target: For a ``"post"`` action, a selector that its answer replaces.
            With one the button is sent with htmx instead of loading a page.
        swap: How the answer replaces ``target``.

    Returns:
        A string to use as the message's ``extra_tags``. It replaces any other
        extra tags.

    Raises:
        ValueError: ``method`` is neither ``"get"`` nor ``"post"``.
    """
    if method not in ("get", "post"):
        raise ValueError(f"method must be 'get' or 'post', not {method!r}")
    action = {
        "label": str(label),
        "url": str(url),
        "method": method,
        "target": target,
        "swap": swap,
    }
    return MESSAGE_ACTION_PREFIX + json.dumps(action)


def message_action(message):
    """Return the action ``action_tags`` wrote into a message, or ``None``.

    Args:
        message: A Django message.

    Returns:
        A dict with ``label``, ``url``, ``method``, ``target`` and ``swap``, or
        ``None`` when the message carries no action.
    """
    tags = message.extra_tags or ""
    if not tags.startswith(MESSAGE_ACTION_PREFIX):
        return None
    try:
        action = json.loads(tags[len(MESSAGE_ACTION_PREFIX) :])
    except ValueError:
        return None
    return action if isinstance(action, dict) else None


def reverse_or_none(name):
    """Return the URL for ``name``, or ``None`` when the root include is not mounted."""
    try:
        return reverse(name)
    except NoReverseMatch:
        return None


def site_name(request):
    """Return the current site's name, or the request host when there is none.

    ``get_current_site`` raises when the sites framework is installed but no
    ``Site`` matches, and a ``Site`` may carry an empty name. Either way the
    application still needs a name, so a page never fails over it.
    """
    try:
        name = get_current_site(request).name
    except ObjectDoesNotExist:
        name = ""
    try:
        return name or request.get_host()
    except DisallowedHost:
        return ""
