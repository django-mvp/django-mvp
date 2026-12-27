"""The menus a project builds its navigation from.

Navigation is a tree of ``MenuItem`` objects held in three singletons this module
exports. A project imports them, appends its own items, and a renderer turns
the tree into markup. The renderers live in :mod:`mvp.renderers` and are
registered under ``FLEX_MENUS["renderers"]``.

- ``AppMenu`` — the sidebar tree. Ships empty.
- ``AccountCenterMenu`` — the Account Center's own navigation, drawn in the
  sidebar on its pages, under a "Back to" link (see :mod:`mvp.mounted`). Ships
  with the entries for its own landing page and its preferences page. An app that
  wants a page in the area appends to it the same way it extends ``AppMenu``,
  naming the section the entry belongs in (see :class:`AccountMenu`)::

      from flex_menu import MenuItem

      from mvp.menus import AccountCenterMenu

      AccountCenterMenu.append(
          MenuItem(
              name="notifications",
              view_name="yourapp:notifications",
              extra_context={"label": "Notifications", "icon": "bell"},
          ),
          section="personal",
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

__all__ = ["AccountCenterMenu", "AccountMenu", "AppMenu", "MenuCollapse", "MenuGroup"]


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

    Give it a ``view_name`` or ``url`` and its heading is also a link to a page
    of its own, with a toggle button in the same row that shows or hides the
    children. Such a section stays in the menu as a plain link when every child
    is hidden, and is left out when its link does not reverse.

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

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # A fresh dict rather than a write into the one that arrived: callers
        # reuse context literals across items, and the flag belongs to this
        # item alone.
        self.extra_context = {**self.extra_context, "collapsible": True}


#: The sidebar navigation tree. Empty until a project extends it.
AppMenu = Menu("AppMenu", children=[], extra_context={"label": _("Main navigation")})


class AccountMenu(Menu):
    """The Account Center's menu, whose entries are kept in an order of sections.

    The landing page's entry comes first, alone. After it come the sections,
    which ship in this order:

    - ``personal`` — the person's profile and how the site behaves for them:
      profile, preferences, notifications. Drawn with no heading, straight
      under the landing page.
    - ``access`` — "Access": how the person gets into the account. Email
      addresses, password, connected accounts, two-factor authentication.
    - ``integrations`` — "Integrations": services and assistants that act for
      the person, and the tokens they use.
    - ``account`` — "Account": the person's data and the account itself,
      exporting it and deleting it. Always last.

    These are always there, so an app can rely on them. A project adds
    sections of its own with :meth:`add_section`, or simply by naming a new
    section when it adds an entry.

    An app names the section when it adds an entry, and the entry is placed at
    the end of that section whatever else is installed and whichever app loaded
    first::

        AccountCenterMenu.append(MenuItem(...), section="access")

    Each section but ``personal`` is drawn under its heading, so the entries
    two apps add to one section share it. ``append`` and ``extend`` without a
    section add to ``personal``. ``insert`` and ``insert_after`` without a
    section put the entry in the section of the entry it lands after.
    """

    #: The sections every Account Center starts with, in order, and their
    #: headings. ``None`` draws the section's entries with no heading.
    SECTIONS = (
        ("personal", None),
        ("access", _("Access")),
        ("integrations", _("Integrations")),
        ("account", _("Account")),
    )

    #: Where an entry added with ``append`` or ``extend`` and no section goes.
    DEFAULT_SECTION = "personal"

    #: The section kept last, ahead of which a new section goes by default.
    LAST_SECTION = "account"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._sections = [name for name, _label in self.SECTIONS]
        self._labels = dict(self.SECTIONS)
        # The entries the menu is built with are its head, ahead of every section.
        self._section_of = dict.fromkeys(self.children)

    @property
    def sections(self):
        """The names of the menu's sections, in the order they are drawn."""
        return tuple(self._sections)

    def add_section(self, name, label=None, *, before=None, after=None):
        """Add a section called ``name``, headed ``label``.

        The section goes in front of ``account``, which stays last, unless
        ``before`` or ``after`` names the section to put it next to. Adding a
        section that already exists changes nothing, so two apps can both
        declare the one they share.

        Args:
            name: The new section's name, which entries are added with.
            label: Its heading. Without one, ``name`` capitalised.
            before: The section to put it in front of.
            after: The section to put it behind.

        Raises:
            ValueError: If both ``before`` and ``after`` are given, or the one
                given is not a section of this menu.
        """
        if name in self._sections:
            return
        if before is not None and after is not None:
            raise ValueError("Give add_section either before or after, not both.")
        anchor = before if before is not None else after
        if anchor is not None and anchor not in self._sections:
            raise ValueError(
                f"{anchor!r} is not a section of {self.name}. "
                f"Its sections are: {', '.join(self._sections)}."
            )
        if anchor is None:
            anchor, before = self.LAST_SECTION, self.LAST_SECTION
        if anchor in self._sections:
            index = self._sections.index(anchor) + (0 if before is not None else 1)
            self._sections.insert(index, name)
        else:
            self._sections.append(name)
        self._labels[name] = label if label is not None else name.capitalize()
        self._place([], None)

    def append(self, child, section=None):
        """Add ``child`` at the end of ``section``, or of the default section."""
        self.extend([child], section)

    def extend(self, children, section=None):
        """Add ``children``, in order, at the end of ``section``, or the default."""
        section = self._known(section) or self.DEFAULT_SECTION
        super().extend(children)
        self._place(children, section)

    def insert(self, children, position, section=None):
        """Insert ``children`` at ``position``, then keep them in ``section``.

        Args:
            children: An entry, or a list of entries.
            position: The index to insert at, counted from the landing page.
            section: The section to keep them in. Without one they join the
                section of the entry before ``position``.
        """
        children = children if isinstance(children, list) else [children]
        before = self.children[:position]
        section = self._known(section) or self._section_after(before)
        super().insert(children, position)
        self._place(children, section)

    def insert_after(self, child, named, section=None):
        """Insert ``child`` after the entry ``named``, in that entry's section.

        Args:
            child: The entry to insert.
            named: The name of the entry to insert it after.
            section: The section to keep it in, instead of the named entry's.
        """
        section = self._known(section)
        super().insert_after(child, named)
        self._place([child], section or self._section_after([self.get(named)]))

    def process(self, request, **kwargs):
        """Process the menu, drawing each headed section's entries under it.

        The menu's own children stay flat, so ``get(name, maxlevel=1)`` finds
        an entry wherever it is drawn. Only the copy made for the request puts
        a headed section's visible entries into a group carrying its heading.
        """
        processed = super().process(request, **kwargs)
        if not processed.visible:
            return processed
        section_of = {
            child.name: section for child, section in self._section_of.items()
        }
        drawn, groups = [], {}
        for child in processed.visible_children:
            section = section_of.get(child.name, self.DEFAULT_SECTION)
            label = self._labels.get(section)
            if label is None:
                drawn.append(child)
                continue
            if section not in groups:
                groups[section] = self._heading(section, label, processed, request)
                drawn.append(groups[section])
            group = groups[section]
            child.parent = group
            group._processed_children.append(child)
            group.selected = group.selected or child.selected
        processed._processed_children = drawn
        return processed

    @staticmethod
    def _heading(section, label, parent, request):
        """Return a processed group that draws ``label`` above its entries."""
        group = MenuGroup(name=f"section-{section}", extra_context={"label": label})
        group.parent = parent
        group.request = request
        group.visible = True
        group.selected = False
        group._processed_children = []
        return group

    def _known(self, section):
        """Return ``section``, first adding it if the menu doesn't have it."""
        if section is not None:
            self.add_section(section)
        return section

    def _section_after(self, entries):
        """Return the section of the last of ``entries``, or the first section."""
        return (entries and self._section_of.get(entries[-1])) or self._sections[0]

    def _rank(self, child):
        """Return where ``child``'s section sorts: the menu's own entries first."""
        section = self._section_of.get(child, self.DEFAULT_SECTION)
        return -1 if section is None else self._sections.index(section)

    def _place(self, children, section):
        """Record ``section`` for ``children`` and sort every entry by section."""
        for child in children:
            self._section_of[child] = section
        # sorted() is stable: entries in one section keep the order they came in.
        self.children = sorted(self.children, key=self._rank)
        # Forget entries that have since been detached.
        self._section_of = {
            child: self._section_of.get(child, self.DEFAULT_SECTION)
            for child in self.children
        }


#: The Account Center's own navigation, drawn in the sidebar on its pages by
#: the mounted-app mechanism. Ships with the entry for its own landing page and,
#: in the ``personal`` section, its preferences page (FS-013). Everything else
#: belongs to whichever app adds to it.
AccountCenterMenu = AccountMenu(
    "AccountCenterMenu",
    children=[
        MenuItem(
            name="overview",
            view_name="account-center",
            extra_context={"label": _("Account Center"), "icon": "account_center"},
        ),
    ],
    extra_context={"label": _("Account navigation")},
)
AccountCenterMenu.append(
    MenuItem(
        name="preferences",
        view_name="account-preferences",
        extra_context={"label": _("Preferences"), "icon": "settings"},
    ),
    section="personal",
)
