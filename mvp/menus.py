"""The menus a project builds its navigation from.

Navigation is a tree of ``MenuItem`` objects held in three singletons this module
exports. A project imports them, appends its own items, and a renderer turns
the tree into markup. The renderers live in :mod:`mvp.renderers` and are
registered under ``FLEX_MENUS["renderers"]``.

- ``AppMenu`` — the sidebar tree. Ships empty.
- ``AccountCenterMenu`` — the Account Center's own navigation, drawn in the
  sidebar on its pages, under a "Back to" link (see :mod:`mvp.mounted`). Ships
  with the entries for its own landing page and its preferences page. An app that wants a page in the area
  appends to it the same way it extends ``AppMenu``::

      from flex_menu import MenuItem

      from mvp.menus import AccountCenterMenu

      AccountCenterMenu.append(
          MenuItem(
              name="notifications",
              view_name="yourapp:notifications",
              extra_context={"label": "Notifications", "icon": "bell"},
          )
      )

Each item carries its display data in ``extra_context``: ``label`` and ``icon``
are read by every renderer, ``badge`` by the sidebar templates. An item
resolves its URL from ``view_name`` or ``url``, and an item whose URL will not
resolve is dropped from the rendered menu, so a project adding an item is
responsible for the URL name existing.

Example, in your app's ``menus.py``::

    from flex_menu import MenuItem

    from mvp.menus import AppMenu, MenuCollapse, MenuGroup

    AppMenu.extend(
        [
            MenuItem(
                name="dashboard",
                view_name="yourapp:dashboard",
                extra_context={"label": "Dashboard", "icon": "speedometer"},
            ),
            MenuGroup(
                name="administration",
                extra_context={"label": "Administration"},
                children=[
                    MenuItem(name="users", view_name="admin:users"),
                    MenuItem(name="settings", view_name="admin:settings"),
                ],
            ),
            MenuCollapse(
                name="reports",
                extra_context={"label": "Reports", "icon": "chart-bar"},
                children=[
                    MenuItem(name="sales", view_name="reports:sales"),
                ],
            ),
        ]
    )

Import that module from your app config's ``ready()`` so the items are
registered before the first request.

An item marks itself active when the current URL or view name matches it, and
a parent expands when one of its children is active.
"""

from django.utils.translation import gettext_lazy as _
from flex_menu import Menu, MenuItem


class MenuGroup(MenuItem):
    """A labelled section header with items beneath it.

    Renders as non-clickable text followed by its children, which is how a
    long sidebar gets divided into named sections.

    Example::

        MenuGroup(
            name="user_management",
            extra_context={"label": "User management"},
            children=[
                MenuItem(name="users", view_name="users:list"),
                MenuItem(name="roles", view_name="roles:list"),
            ],
        )

    A group with no visible children is left out of the menu, so a section can
    be declared before its first page exists.
    """

    def process(self, request, **kwargs):
        """Also hide a URL-less group that has no visible children."""
        processed = super().process(request, **kwargs)
        # flex_menu hides a URL-less parent only once it has lost children to
        # their checks. One that never had any would otherwise fall through to
        # the leaf template and draw as a link to nowhere.
        if not processed.has_url and not processed.visible_children:
            processed.visible = False
        return processed


class MenuCollapse(MenuGroup):
    """A parent item that expands and collapses to reveal its children.

    Renders through the ``<details>``/``<summary>`` pair, so it needs no
    JavaScript. Setting ``collapsible`` is the whole difference from a
    ``MenuGroup``, and this class exists so a project never has to know that
    key's name. Like a group, it is left out while it has no visible children.

    Example::

        MenuCollapse(
            name="reports",
            extra_context={"label": "Reports", "icon": "chart-bar"},
            children=[
                MenuItem(name="sales", view_name="reports:sales"),
                MenuItem(name="inventory", view_name="reports:inventory"),
            ],
        )
    """

    def __init__(self, *args, view_name=None, url=None, **kwargs):
        # PROTOTYPE: flex_menu refuses an item with both a link and children,
        # so the link is set after its check. The real build lifts the rule in
        # django-flex-menus instead.
        super().__init__(*args, **kwargs)
        self.view_name = view_name
        self._url = url
        # A fresh dict rather than a write into the one that arrived: callers
        # reuse context literals across items, and the flag belongs to this
        # item alone.
        self.extra_context = {**self.extra_context, "collapsible": True}


#: The sidebar navigation tree. Empty until a project extends it.
AppMenu = Menu("AppMenu", children=[], extra_context={"label": _("Main navigation")})


#: The Account Center's own navigation, drawn in the sidebar on its pages by
#: the mounted-app mechanism. Ships with only the entries for its own landing page
#: and its preferences page (FS-013) — everything else belongs to whichever
#: app adds to it.
AccountCenterMenu = Menu(
    "AccountCenterMenu",
    children=[
        MenuItem(
            name="overview",
            view_name="account-center",
            extra_context={"label": _("Account Center"), "icon": "account_center"},
        ),
        MenuItem(
            name="preferences",
            view_name="account-preferences",
            extra_context={"label": _("Preferences"), "icon": "settings"},
        ),
    ],
    extra_context={"label": _("Account navigation")},
)
