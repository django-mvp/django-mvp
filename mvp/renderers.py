"""Custom menu renderers for django-mvp navigation."""

from __future__ import annotations

from typing import Any

from flex_menu.renderers import BaseRenderer

__all__ = ["LocalNavigationRenderer", "SidebarRenderer"]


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

        ``current`` is true only when the item's own page is the one being
        viewed, which is when a linked section's row is highlighted.

        Args:
            item: The menu item being drawn.
            **kwargs: Extra context for the template.

        Returns:
            The base context with ``in_group`` and ``current`` added.
        """
        context = super().get_context_data(item, **kwargs)
        ancestor = item.parent
        in_group = False
        while ancestor is not None and not in_group:
            in_group = bool(ancestor.extra_context.get("collapsible"))
            ancestor = ancestor.parent
        context["in_group"] = in_group
        # flex_menu marks a parent selected for any child's page, so a linked
        # section needs this to tell its own page from one under it.
        context["current"] = bool(item.selected) and not any(
            child.selected for child in item.visible_children
        )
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
