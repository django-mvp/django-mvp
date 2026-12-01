"""Custom menu renderers for django-mvp navigation."""

from __future__ import annotations

import warnings
from typing import Any

from flex_menu.renderers import BaseRenderer

from mvp.config import MVP_CONFIG
from mvp.warnings import MENU_DRIVEN_DOCK, MVPDeprecationWarning


class MobileFooterNavRenderer(BaseRenderer):
    """Renderer for the mobile footer navigation bar (daisyUI dock).

    Deprecated: declare the dock in a template with ``c-dock`` and ``c-mvp.dock.item``.
    Rendering with it warns.

    Renders each registered MenuItem as a dock item (see c-dock.item):
    - items with a ``toggle`` in extra_context become a <button> that opens and
      closes the shell's left sidebar;
    - items with a URL become an <a href> navigation link;
    - items with neither render as an inert <button> placeholder.

    Config:
        FLEX_MENUS["renderers"]["dock"] = "mvp.renderers.MobileFooterNavRenderer"
    """

    templates = {
        0: {"default": "menus/dock/index.html"},
        "default": {
            "parent": "menus/dock/item.html",
            "leaf": "menus/dock/item.html",
        },
    }

    def render(self, item, **kwargs):
        """Render the dock, warning that the menu-driven dock is deprecated."""
        warnings.warn(MENU_DRIVEN_DOCK, MVPDeprecationWarning, stacklevel=2)
        return super().render(item, **kwargs)

    def get_context_data(self, item, **kwargs):
        """Add ``mvp_config`` so the dock template can pass ``layout.dock.class``.

        Menus render with ``render_to_string`` and no request, so the context
        processor that puts ``mvp_config`` in every page's context never runs.
        """
        return {**super().get_context_data(item, **kwargs), "mvp_config": MVP_CONFIG}


class SidebarRenderer(BaseRenderer):
    """Renderer for sidebar navigation.

    Generates semantic menu markup for use inside the sidebar drawer.
    Supports leaf items, section headers (MenuGroup) and collapsible groups
    (MenuCollapse) via the ``<details>/<summary>`` pattern.

    Templates:
    - Depth 0: ``menus/sidebar/container.html``
    - Leaf items: ``menus/sidebar/item.html``
    - Parent items: ``menus/sidebar/parent.html``

    Config:
        FLEX_MENUS["renderers"]["sidebar"] = "mvp.renderers.SidebarRenderer"
    """

    templates: dict[Any, Any] = {
        0: {"default": "menus/sidebar/container.html"},
        "default": {
            "parent": "menus/sidebar/parent.html",
            "leaf": "menus/sidebar/item.html",
        },
    }

    def get_context_data(self, item: Any, **kwargs: Any) -> dict[str, Any]:
        """Add ``in_group``, true when an ancestor is a collapsible group.

        The icon rail hides a label with ``mvpl-rail-hide``, but a group's
        fly-out needs the labels of what is inside it, so the templates leave
        the class off whenever ``in_group`` is true.

        Args:
            item: The menu item being drawn.
            **kwargs: Extra context for the template.

        Returns:
            The base context with ``in_group`` added.
        """
        context = super().get_context_data(item, **kwargs)
        ancestor = item.parent
        in_group = False
        while ancestor is not None and not in_group:
            in_group = bool(ancestor.extra_context.get("collapsible"))
            ancestor = ancestor.parent
        context["in_group"] = in_group
        return context


class LocalNavigationRenderer(BaseRenderer):
    """Renderer for a record's local navigation: one row of links under the header.

    A record with several pages of its own (an overview, its parts, its
    settings) lists them as a row of underlined tabs, the current page marked.
    The row never wraps: on a narrow screen it scrolls sideways, with no
    scrollbar drawn. Put it in ``{% block app.header.tray %}``, or give a view
    ``local_menu`` in its context and the shell puts it there.

    Templates:
    - Depth 0: ``menus/local/container.html``
    - Items: ``menus/local/item.html``

    Config:
        FLEX_MENUS["renderers"]["local"] = "mvp.renderers.LocalNavigationRenderer"
    """

    templates: dict[Any, Any] = {
        0: {"default": "menus/local/container.html"},
        "default": {
            "parent": "menus/local/item.html",
            "leaf": "menus/local/item.html",
        },
    }
