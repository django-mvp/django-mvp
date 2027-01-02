"""Package configuration for django-mvp.

MVP_CONFIG is the single source of truth for all package settings. It is built by
deep-merging the packaged ``packaged_defaults()`` with user overrides from
``settings.MVP_CONFIG``. Read it with ``get_config()``; it is one dict object for
the life of the process, so ``from mvp.config import MVP_CONFIG`` sees every
reload. ``reload()`` rebuilds it, and does so by itself whenever
``MVP_CONFIG`` changes through ``override_settings``.
"""

import functools
import warnings
from collections.abc import Mapping
from copy import deepcopy

from django.conf import settings
from django.core.signals import setting_changed
from django.dispatch import receiver
from django.utils.translation import gettext_lazy as _
from mergedeep import merge  # type: ignore[import-untyped]

from mvp.warnings import MVPDeprecationWarning

__all__ = ["MVP_CONFIG", "get_config", "packaged_defaults", "reload"]


MVP_CONFIG = {
    "view_names": {
        "list": "{model_name}-list",
        "detail": "{model_name}-detail",
        "create": "{model_name}-create",
        "update": "{model_name}-update",
        "delete": "{model_name}-delete",
    },
    "brand": {
        "avatar_resolver": "mvp.utils.avatar_url",
        "logo_resolver": "mvp.utils.logo_url",
        "icon_resolver": "mvp.utils.icon_url",
    },
    "theme": {
        # Applied when the visitor has expressed no preference. Any name a
        # theme block exists for: one of the prebuilt DaisyUI themes that ship
        # with the package, or one the project loads from its own stylesheet.
        # A name that matches nothing falls through to the default theme, and
        # is not validated — see docs/adr/0011-theme-names-are-not-validated.md.
        #
        # "light" is DaisyUI's, not a palette this package drew. The package
        # ships no theme of its own, deliberately: a theme is branding, and the
        # branding on an application is the project's rather than its
        # dependency's. Point these two keys at your own pair — writing one is
        # a CSS file and a setting, and docs/theming.md walks through it.
        "default": "light",
        # The theme the packaged toggle switches to, and back from. Paired with
        # "default": the toggle moves between the two, so a project that
        # replaces one usually replaces both. Only consulted while "choices"
        # is empty; with choices set, the switcher is a menu instead.
        "dark": "dark",
        # Themes the packaged switcher offers, in order. Each is a theme name
        # or a (name, label) pair, the way Django's own choices are written:
        # the menu shows the label and sets the name. Empty keeps the
        # two-theme toggle over "default" and "dark".
        "choices": [],
    },
    "layout": {
        # The layout code: three groups of three letters, the top, middle and
        # bottom rows, each read left, centre and right (h header, l left
        # sidebar, p page, r right sidebar, f footer). An upper-case letter keeps
        # that area in place while the layout scrolls.
        "view": "lHh LpR lff",
        "sidebar": {
            # auto | docked | overlay: whether the sidebar sits beside the page
            # at or above its breakpoint, or always overlays it.
            "behavior": "auto",
            # The sidebar's width when open, as a CSS length.
            "width": "16.25rem",
            # Whether a visitor may drag the sidebar's edge to make it wider or
            # narrower while it sits beside the page. The width they choose is
            # remembered in a cookie and drawn by the server on the next page.
            "resizable": False,
            # Tailwind breakpoint at which the sidebar becomes persistent
            # (below it, the sidebar is a mobile drawer):
            # sm | md | lg | xl | 2xl
            # "behavior": "overlay" keeps the sidebar a drawer at every width.
            "breakpoint": "lg",
            # How the sidebar collapses when toggled at or above the breakpoint:
            # "offcanvas" (slides fully away), "icons" (collapses to an icon rail)
            # or "none" (always open there, with no toggle). No effect under the
            # "overlay" behavior.
            "collapse": "offcanvas",
            # Text shown beside the brand icon in the sidebar header. Falsey
            # (the default) falls back to the project's site_name, then the
            # current site's name. Hidden while collapsed to an icon rail.
            "title": None,
            # Whether sidebar links navigate with htmx instead of a full page
            # load (hx-boost). Off by default: boosting swaps the body in
            # place, which suits an app shell but changes how a project's own
            # scripts and third-party widgets see the page. Opt in once the
            # project's pages are happy being swapped rather than reloaded.
            "boost": False,
        },
        # The right sidebar's options, with the same choices as the left's.
        # "label" names it for assistive technology and its toggle.
        "secondary_sidebar": {
            "breakpoint": "xl",
            "behavior": "auto",
            "collapse": "offcanvas",
            "width": "18rem",
            "resizable": False,
            "label": _("Page details"),
        },
        "navbar": {
            # Cotton component names drawn at the end (right side) of the header,
            # before the actions, in order, e.g. "mvp.actions.search" ->
            # <c-mvp.actions.search />. A name is used as written. One list,
            # drawn at every width. Empty by default: the sidebar's footer holds
            # the account and log-in buttons.
            "end": [],
            # Cotton component names drawn as a row of square buttons at the
            # header's end, and again under the sidebar's brand while the sidebar
            # is a drawer, since the header's copy gives way to it there.
            "actions": [
                "mvp.actions.theme-cycle",
                "mvp.actions.language-switcher-modal",
            ],
            # "sidebar_toggle" is whether the header draws its own sidebar
            # toggle below the breakpoint. On by default, because the shell
            # draws no dock and the header's toggle is then the only way to open
            # the sidebar on a phone. Turn it off for a project whose own dock
            # carries a sidebar toggle. It changes nothing at or above the
            # breakpoint, and under the "overlay" behavior the toggle is always
            # drawn.
            "mobile": {"sidebar_toggle": True},
            # Classes for the header's background, at every screen size. The
            # default matches the page, so the header stays solid where an
            # installed app on a phone draws the status bar over it. The
            # translucent look this replaced was "backdrop-blur". A theme
            # recolours it by setting daisyUI's properties on .mvp-header.
            "class": "mvp-header-bg",
        },
    },
    "search": {
        # Names of the registered search kinds to search, in the order their
        # groups are shown. Empty (the default) searches every registered kind,
        # in the order they were registered. See docs/developer/search.md.
        "kinds": [],
    },
    # The stylesheet that draws the icon set. A full URL or a path starting with
    # "/" is linked as written, and anything else is a static file path. None
    # links nothing, for a renderer that needs no stylesheet. The package ships
    # no icon set, so the default is the set BS5_ICONS names, from its CDN. See
    # docs/adr/0038-the-package-ships-no-icon-set.md.
    "icon_stylesheet": (
        "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.13.1/font/bootstrap-icons.min.css"
    ),
    # The application's name. None takes the current site's name (the request
    # host without the sites framework). Used for the page title suffix and
    # the installed app's name.
    "site_name": None,
    # The installed app's short name, shown under its icon. None takes the
    # application's name.
    "short_name": None,
    # Falsey (the default) turns installing off: no page carries anything from
    # it. A dict turns it on, and its one key is "theme_color", which it must
    # have, used for the manifest's theme and background
    # colours, the theme-color meta tag as served and the padded images. The
    # bundled script then sets the tag to the header's colour in the applied
    # theme (assets/js/theme_color.js). Without it the colour comes from the
    # default theme when the package ships that theme, and is left out
    # otherwise. Turning it on also needs the root include, see
    # docs/installable-app.md.
    "pwa": False,
    # Falsey (the default) serves neither robots.txt nor sitemap.xml, since
    # many sites built on the package are private. True or a dict turns both on.
    # A dict's one key is "robots", a dict whose "allow" and "disallow" lists
    # are the paths robots.txt names. Turning it on also needs the root include
    # and django.contrib.sitemaps, see docs/developer/search-engines.md.
    "seo": False,
    # The model holding the settings administrators edit in the admin, one
    # record per site, as "app_label.ModelName": a subclass of
    # mvp.site_settings.SiteSettings. Templates then read the current site's
    # record as site_settings. None (the default) offers nothing. See
    # docs/developer/site-settings.md.
    "site_settings": None,
}


@functools.cache
def packaged_defaults():
    """Return the packaged defaults, as the literal above holds them.

    The first call is made before any project setting is merged in, so the
    answer never carries one. Treat the result as read-only.

    Returns:
        The default configuration.
    """
    return deepcopy(MVP_CONFIG)


packaged_defaults()


def _warn_on_removed_sidebar_footer_setting(config):
    """Pop a project's ``layout.sidebar.footer`` override and warn.

    Before the sidebar footer became a fixed composition (docs/adr/0023),
    ``layout.sidebar.footer`` was a list of Cotton component names rendered
    in a centered, wrapping flex row. Choosing what fills a template's
    footer is presentation, not a structural concern, so it belongs behind
    a template override rather than a Python-level setting — a project that
    wants a different footer now overrides
    ``templates/cotton/app/sidebar/footer.html`` directly. A project's own
    ``settings.MVP_CONFIG`` may still set the removed key; pop it so no
    template can read a value that no longer means anything, and warn so
    the project learns why its footer looks unchanged.
    """
    layout = config["layout"]
    sidebar = layout.get("sidebar") if isinstance(layout, dict) else None
    if isinstance(sidebar, dict) and "footer" in sidebar:
        sidebar.pop("footer")
        warnings.warn(
            "MVP_CONFIG['layout']['sidebar']['footer'] no longer has any "
            "effect: the sidebar footer is a fixed composition. Override "
            "templates/cotton/app/sidebar/footer.html in your project "
            "instead.",
            MVPDeprecationWarning,
            stacklevel=2,
        )


def _warn_on_removed_navbar_lists(config):
    """Pop a project's ``layout.navbar.desktop.end`` or ``mobile.end`` and warn.

    The navbar used to keep one widget list for narrow windows and one for
    wide ones. It now has a single list, ``layout.navbar.end``, drawn at
    every width. A project's own ``settings.MVP_CONFIG`` may still set the
    old keys. Pop them so no template can read a value that no longer means
    anything, and warn so the project learns why its widgets are missing.
    """
    layout = config["layout"]
    navbar = layout.get("navbar") if isinstance(layout, dict) else None
    if not isinstance(navbar, dict):
        return
    for width in ("desktop", "mobile"):
        if isinstance(navbar.get(width), dict) and "end" in navbar[width]:
            navbar[width].pop("end")
            warnings.warn(
                f"MVP_CONFIG['layout']['navbar']['{width}']['end'] no longer "
                "has any effect: the navbar has one widget list, drawn at "
                "every width. Set MVP_CONFIG['layout']['navbar']['end'] "
                "instead.",
                MVPDeprecationWarning,
                stacklevel=2,
            )


def warn_on_removed_page_title_setting(config):
    """Pop a project's ``page_title`` override and warn.

    Every page title is drawn in one layout now
    (docs/adr/0052-every-page-title-is-drawn-in-one-layout.md). Drop a project's
    page_title setting so no template reads it, and warn so the project learns
    why its titles look different.

    Args:
        config: The merged configuration, changed in place.
    """
    if config.pop("page_title", None) is not None:
        warnings.warn(
            "MVP_CONFIG['page_title']['layout'] no longer has any effect: "
            "every page title is drawn in one layout. Override "
            "templates/cotton/mvp/page/title/index.html in your project, or "
            "the page.title block of a page template, to draw it differently.",
            MVPDeprecationWarning,
            stacklevel=2,
        )


def reload():
    """Rebuild ``MVP_CONFIG`` from ``packaged_defaults()`` and ``settings.MVP_CONFIG``.

    The dict object stays the same, so every name bound to it sees the new
    values. Called once when this module is imported, and again whenever a test
    changes ``MVP_CONFIG`` with ``override_settings``. The new values go in key
    by key before stale keys come out, so a request being answered in another
    thread never finds a key missing. A setting that is not a mapping adds
    nothing: the start-up checks report it.
    """
    rebuilt = deepcopy(packaged_defaults())
    project = getattr(settings, "MVP_CONFIG", {})
    if isinstance(project, Mapping):
        merge(rebuilt, project)
    _warn_on_removed_sidebar_footer_setting(rebuilt)
    _warn_on_removed_navbar_lists(rebuilt)
    warn_on_removed_page_title_setting(rebuilt)
    MVP_CONFIG.update(rebuilt)
    for stale in MVP_CONFIG.keys() - rebuilt.keys():
        del MVP_CONFIG[stale]


def get_config():
    """Return the live configuration, the defaults with the settings merged in."""
    return MVP_CONFIG


@receiver(setting_changed)
def reload_on_setting_changed(*, setting, **kwargs):
    """Rebuild the configuration when ``MVP_CONFIG`` is overridden or restored.

    Args:
        setting: The name of the setting that changed.
        **kwargs: The rest of the signal's arguments, unused.
    """
    if setting == "MVP_CONFIG":
        reload()


reload()
