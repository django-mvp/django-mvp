# Navigation

django-mvp renders two menus from Python definitions, using
[django-flex-menus](https://github.com/SamuelJennings/django-flex-menus):

- **`AppMenu`** — the sidebar navigation. Both menus are in `mvp.menus`; [Public API](reference/public-api.md) lists what else a project can rely on.
- **`AccountCenterMenu`** — the [Account Center](account-center.md)'s own navigation,
  drawn in the sidebar on its pages. Ships with the entries for its landing page and the
  preferences page; extend it the same way as `AppMenu`, naming the section the entry belongs
  in. See [Where the entry appears](account-center.md#where-the-entry-appears).

A package that runs inside another django-mvp project brings a menu of its own too, drawn in
the sidebar on that package's pages. See [Mounted apps](mounted-apps.md).

Each is a tree of nodes built at import time and turned into markup by a renderer
registered under `FLEX_MENUS["renderers"]` in settings.

## Menu classes

```python
from flex_menu import MenuItem
from mvp.menus import AppMenu, MenuCollapse, MenuGroup
```

| Class | From | What it is |
| --- | --- | --- |
| `MenuItem` | `flex_menu` | One node: a link, a container of children, or both (django-flex-menus 0.4.7 and later). |
| `MenuGroup` | `mvp.menus` | `MenuItem` subclass. A non-clickable section heading with its children listed below it. |
| `MenuCollapse` | `mvp.menus` | `MenuGroup` subclass. An expandable section. Sets `extra_context["collapsible"] = True` for you. Given a `view_name` or `url`, its heading is also a link to a page of its own. |
| `AppMenu` | `mvp.menus` | The sidebar menu instance. Ships empty. |
| `AccountCenterMenu` | `mvp.menus` | The Account Center's own navigation. Ships with the entries for its landing page and the preferences page, and keeps every entry in an order of sections, which a project can add to. |

`MenuItem`, `MenuGroup` and `MenuCollapse` share one constructor:

```python
MenuItem(
    name,               # str, required. Unique id, and the fallback label.
    view_name="",       # str. Django URL name, resolved with reverse().
    url="",             # str, or callable(request, *args, **kwargs) -> str.
    params=None,        # dict. Query params appended to a *static* url= string only.
    parent=None,        # MenuItem. Omitted attaches to flex-menus' global root.
    children=None,      # list[MenuItem]. May be given along with view_name/url.
    check=True,         # bool, or callable(request, **kwargs) -> bool.
    extra_context=None, # dict. Keys handed to the renderer templates.
)
```

`AppMenu` and `AccountCenterMenu` are `Menu` instances —
`Menu(name, children=None, check=True, extra_context=None)`. A `Menu` always attaches
itself to the global root and never carries a URL.

`view_name`, `url`, `params`, `check`, `children` and `parent` are constructor
arguments; `label`, `icon` and `badge` are `extra_context` keys instead. Passing
`label="Home"` as a constructor argument does not fail loudly — it lands on the node
as a plain attribute and nothing renders it, so keep display data inside
`extra_context`. `params` is appended to a static `url=` string only; it is ignored
for `view_name` and for callable URLs.

## Defining the sidebar menu

Create `menus.py` in your app and extend `AppMenu`:

```python
# myapp/menus.py
from flex_menu import MenuItem

from mvp.menus import AppMenu, MenuCollapse, MenuGroup

AppMenu.extend([
    # Single item
    MenuItem(
        name="dashboard",
        view_name="dashboard",           # resolved with reverse()
        extra_context={"label": "Dashboard", "icon": "home"},
    ),

    # Section with a header
    MenuGroup(
        name="admin_section",
        extra_context={"label": "Administration"},
        children=[
            MenuItem(name="users", view_name="user-list",
                     extra_context={"label": "Users", "icon": "people"}),
            MenuItem(name="settings", view_name="settings",
                     extra_context={"label": "Settings", "icon": "settings",
                                    "badge": "3"}),
        ],
    ),

    # Collapsible group (<details> element)
    MenuCollapse(
        name="reports",
        extra_context={"label": "Reports", "icon": "table"},
        children=[
            MenuItem(name="sales", view_name="report-sales",
                     extra_context={"label": "Sales"}),
        ],
    ),
])
```

Then make sure the module is imported at startup. flex-menus' own app config already
calls Django's `autodiscover_modules("menus")`, so a `menus.py` in any installed app is
picked up with no wiring from you. If you would rather be explicit — or your app
doesn't follow the autodiscovery convention — import it yourself:

```python
# myapp/apps.py
class MyappConfig(AppConfig):
    name = "myapp"

    def ready(self):
        from . import menus  # noqa: F401
```

Either way, an import error in `menus.py` is not swallowed: it propagates and startup
fails with a traceback, rather than leaving a silently empty menu.

### Item options (`extra_context`)

| Key | Effect |
| --- | --- |
| `label` | display text |
| `icon` | [easy-icons](getting-started.md#configure-icons) icon name |
| `badge` | badge text next to the label |
| `divider` | `MenuGroup` only. `False` leaves out the divider line drawn above the group's heading. |

`view_name` (a `MenuItem` constructor argument, not `extra_context`) is resolved with
`reverse()`; pass `url` instead for external or hard-coded links. `label` defaults to
the item's `name` when absent, so an item with no `label` shows its identifier.

These three keys aren't read the same way everywhere. An item with a URL draws all
three. A `MenuCollapse` draws its `label` and `icon`, and a `MenuGroup` heading draws its
`label` alone. Neither draws a `badge`.

A `MenuGroup` draws a divider line above its heading, which sets it apart from the items
before it. Where the headings alone set the groups apart, pass `"divider": False` and the
heading is drawn without the line:

```python
MenuGroup(
    name="reports",
    extra_context={"label": "Reports", "divider": False},
    children=[
        MenuItem(name="sales", view_name="reports:sales",
                 extra_context={"label": "Sales"}),
    ],
)
```

## Active state

Active-state detection is automatic, and it follows django-flex-menus' `match_url` (0.4.7).
How an item is compared depends on how it was built:

- **An item with a `view_name`** is active when the view name the request resolved to equals
  it. The path is never compared, so the item's arguments do not matter.
- **An item with a literal `url`, or a callable**, has no view to compare, so its path is
  compared with `request.path`. The query string, the fragment and a trailing slash are
  ignored on both sides, so a `url` with `?tab=2` matches the page at its path.
- An item matches nothing when the request has no resolved view and the item has no `url`.

In the [icon-rail collapse mode](layout.md#sidebar-collapse-mode) each item's label also
becomes its hover tooltip regardless of active state.

Consequences worth designing around:

- A detail page does not highlight its list item. `products-list` and `products-detail` are
  different view names, so browsing to a product leaves "Products" unhighlighted. Give the
  list item the detail view's name as a second item, or accept the parent's highlight.
- Two items for one view that differ only in their `params` or URL arguments both light up,
  because those are never compared: "Drafts" and "Live" items on `product-list`, each with a
  `?status=` parameter, are both active on either page. Use a `url` for each when only one
  should be active, since a `url` item compares its path.
- A parent becomes active when any of its visible descendants is active. This
  propagates all the way up the chain, and it is what makes a `MenuCollapse` render
  open on the page its child points at.

## Visibility — `check`

`check` takes either a plain boolean or a callable `check(request, **kwargs) -> bool`.
It is evaluated at render time, once per request per menu (the processed tree is
cached on the request object), and it receives the `request` plus any keyword
arguments passed to `{% render_menu %}`. An item that fails the check is dropped,
along with its subtree.

```python
# myapp/menus.py
from flex_menu.checks import user_is_authenticated

AppMenu.extend([
    MenuItem(name="dashboard", view_name="dashboard", check=user_is_authenticated,
             extra_context={"label": "Dashboard", "icon": "home"}),
    MenuItem(name="audit", view_name="audit", check=lambda request, **kw: request.user.is_staff,
             extra_context={"label": "Audit log", "icon": "list-view"}),
])
```

`flex_menu.checks` also ships `user_is_superuser`, `user_is_anonymous`,
`user_is_active`, `user_in_any_group(*groups)`, `user_has_any_permission(*perms)`,
`debug_mode_only`, `combine_checks(*checks, operator="and")` and
`negate_check(check)`, among others.

## Nesting

`MenuGroup` and `MenuCollapse` both take `children`, and they nest inside each other
freely:

```python
# myapp/menus.py
AppMenu.extend([
    MenuGroup(name="admin", extra_context={"label": "Administration"}, children=[
        MenuItem(name="users", view_name="user-list",
                 extra_context={"label": "Users", "icon": "people"}),
        MenuCollapse(name="reports", extra_context={"label": "Reports", "icon": "table"},
                     children=[
            MenuItem(name="sales", view_name="report-sales",
                     extra_context={"label": "Sales"}),
        ]),
    ]),
])
```

A `MenuGroup` or `MenuCollapse` with no visible children is left out of the menu, whether it
was declared empty or every child is hidden by its `check`. You can declare a section before
its first page exists, and it appears once a page is added to it. A `MenuCollapse` with a link
is the exception: it stays, drawn as a plain link with no toggle.

A `MenuCollapse` can nest inside another `MenuCollapse` to any depth. Each level is indented
under the one above it, opens and closes on its own, and is open on arrival when the current
page is under it.

## Sections that link to a page

Give a `MenuCollapse` a `view_name` or `url` and its heading becomes a link to a page of its
own. A toggle button in the same row shows or hides the pages under it, so the link and the
toggle read as one entry:

```python
# myapp/menus.py
AppMenu.extend([
    MenuCollapse(
        name="reports",
        view_name="report-index",
        extra_context={"label": "Reports", "icon": "table"},
        children=[
            MenuItem(name="sales", view_name="report-sales",
                     extra_context={"label": "Sales"}),
            MenuCollapse(
                name="exports",
                view_name="report-exports",
                extra_context={"label": "Exports"},
                children=[
                    MenuItem(name="csv", view_name="report-csv",
                             extra_context={"label": "CSV"}),
                ],
            ),
        ],
    ),
])
```

- The toggle carries `aria-expanded` and `aria-controls`, and is named for the section it
  opens. Press it with the mouse, a finger, or Enter or Space.
- On the section's own page the section is open and its row is highlighted, link and toggle
  together. On a page under it the section is open and the row is not highlighted. Pressing
  the toggle never turns the row the colour of the current page.
- A linked section whose children are all hidden is drawn as a plain link with no toggle. One
  whose `view_name` does not reverse is left out with everything under it.
- Without JavaScript the link still works, and the section is drawn open whenever it holds the
  current page. A `MenuCollapse` with no link is a `<details>` element and needs no script.
- On the [icon rail](layout.md#sidebar-collapse-mode) a linked section's icon opens its own page
  and its toggle is hidden. Pointing at or tabbing onto the section, linked or not, opens a
  fly-out beside the rail with the pages under it, nested sections included. The fly-out stays
  open while the pointer moves onto it.

Use `AppMenu.extend([...])` or `AppMenu.append(item)` to attach items. `AppMenu.children`
is a tuple, so `AppMenu.children.extend([...])` raises `AttributeError`. Assigning
`AppMenu.children = [...]` replaces the whole list, and `AppMenu.pop("name")` detaches
one child.

## Adding a dock

The shell draws no dock. It leaves `{% block app.dock %}` empty, below the page, for a
project that wants a bottom navigation bar on small screens. Extend `mvp/base.html` and fill
the block with daisy-cotton's `<c-dock>` and `<c-dock.item>`, inside a `mvp-dock-only`
wrapper that hides the dock from the sidebar breakpoint up:

```html
{# templates/base.html #}
{% extends "mvp/base.html" %}
{% load i18n %}
{% block app.dock %}
  <div class="mvp-dock-only">
    <c-dock aria-label="{% translate "Main" %}">
      <c-dock.item label="{% translate "Home" %}"
                   icon="home"
                   href="{% url "home" %}"
                   :active="request.resolver_match.view_name == 'home'" />
      <c-dock.item label="{% translate "Datasets" %}"
                   icon="database"
                   href="{% url "dataset-list" %}" />
      <button type="button"
              data-mvpl-toggle="left"
              data-mvpl-layout="mvp-app"
              aria-label="{% translate "Menu" %}">
        <c-icon name="menu" aria-hidden="true" only />
        <span class="dock-label">{% translate "Menu" %}</span>
      </button>
    </c-dock>
  </div>
{% endblock app.dock %}
```

The wrapper's `mvp-dock-only` class hides the dock from the sidebar breakpoint up, whatever
`layout.sidebar.breakpoint` is. See [Responsive visibility classes](layout.md#responsive-visibility).

The header draws its own sidebar toggle below the breakpoint by default. A dock that carries
a toggle of its own, like the button above, makes the header's a second one: set
`MVP_CONFIG["layout"]["navbar"]["mobile"]["sidebar_toggle"] = False` to leave it out. See
[The navbar toggle on mobile](layout.md#the-navbar-toggle-on-mobile).

daisyUI's dock is fixed to the bottom of the viewport, so it covers the last inch of the
page. Give the page bottom room as tall as the dock, for example with padding on the
`main` region below the breakpoint, so the footer scrolls clear of it.

## Rendering menus elsewhere

Any registered menu can be rendered with a flex-menus renderer:

```html
{% load flex_menu %}
{% render_menu "AppMenu" renderer="sidebar" %}
```

An unknown menu name raises `TemplateSyntaxError`.

Renderers shipped by django-mvp (`mvp.renderers`): `SidebarRenderer` and
`LocalNavigationRenderer`. Register them (plus any of your own) in settings — the app
shell expects the `"sidebar"` key, and a page that
sets `local_menu` also needs `"local"` (see [Local navigation](#local-navigation)):

```python
FLEX_MENUS = {
    "renderers": {
        "sidebar": "mvp.renderers.SidebarRenderer",
        "local": "mvp.renderers.LocalNavigationRenderer",
    },
    # Optional. When true, a menu item whose view_name cannot be reversed logs a
    # warning to the "flex_menu.menu" logger. Defaults to settings.DEBUG.
    "log_url_failures": DEBUG,
}
```

If a key you asked for is missing, resolving that renderer raises `ValueError` listing
the renderers you did register. An unstyled or blank region is a different problem
(see common mistakes, below).

The sidebar renderer maps menu nodes onto daisy-cotton's `<c-menu>`, `<c-menu.item>`,
`<c-menu.title>` and `<c-menu.submenu>`. A
custom renderer or template override changes the markup without touching your Python
menu definitions. The sidebar writes each label in a `<span>` so the icon rail can hide
it. A template of your own that draws sidebar rows does the same, as
[Rows you add to the sidebar](components.md#rows-you-add-to-the-sidebar) shows.
Inside a renderer template of your own, `{% render_item child renderer=renderer %}`
renders one child, and `{% process_menu %}` returns the processed tree without
rendering it.

For fully hand-built menus, use the [`c-menu` components](components.md#navigation)
directly. To point the sidebar at a different menu, pass its name to the shell
component instead: `<c-app.sidebar menu="AdminMenu" />`.

## Local navigation

A record with several pages of its own, such as an overview, its parts and its settings, can
list them as one row of tabs under the header. Declare the row as a menu, the way the sidebar's
is declared:

```python
from flex_menu import Menu, MenuItem

ProductMenu = Menu(
    "ProductMenu",
    extra_context={"label": "Product"},
    children=[
        MenuItem(
            name="product-overview",
            view_name="product-detail",
            extra_context={"label": "Overview", "icon": "eye"},
        ),
        MenuItem(
            name="product-edit",
            view_name="product-update",
            extra_context={"label": "Edit", "icon": "edit"},
        ),
    ],
)
```

Then name the menu in the view's context. The shell draws it in the header's tray, passing the
object's `pk` to each item's URL:

```python
class ProductDetailView(MVPDetailView):
    model = Product
    extra_context = {"local_menu": "ProductMenu"}
```

`LocalNavigationRenderer` draws a `nav.mvp-local-nav` labelled by the menu's `label`, holding a
`tabs` row with one link per entry. The current page's link carries `aria-current="page"` and
`tab-active`. The row never wraps: on a narrow screen it scrolls sideways with no scrollbar. A
page without `local_menu` draws no tray. The renderer is registered under the `"local"` key:

```python
FLEX_MENUS = {
    "renderers": {
        "local": "mvp.renderers.LocalNavigationRenderer",
    },
}
```

To place the row yourself, fill `{% block app.header.tray %}` with
`{% render_menu "ProductMenu" renderer="local" pk=object.pk %}`. The row's templates are
`menus/local/container.html` and `menus/local/item.html`.

## A menu's accessible name

The sidebar renderer's container draws the `c-menu` inside a `<nav>` element, a landmark a
screen reader announces by name. That name comes from the menu's own
`extra_context["label"]`, so a project rendering a second menu through the sidebar
renderer gives it one, the same way `AppMenu` and `AccountCenterMenu` already do:

```python
# myapp/menus.py
from flex_menu import Menu
from django.utils.translation import gettext_lazy as _

AdminMenu = Menu("AdminMenu", extra_context={"label": _("Administration")})
```

Two landmarks with the same name — or no name at all — leave a screen reader user
unable to tell them apart. A `label` passed directly to `{% render_menu %}` overrides
the menu's own, for the one call that needs it.

## Common mistakes

- **Item never appears.** The module was never imported (app missing from
  `INSTALLED_APPS`, or the `extend()` call sits inside a function nothing calls), or
  the item was constructed without a `parent` and never attached — a bare
  `MenuItem(...)` defaults to flex-menus' global root, not to `AppMenu`. Run
  `python manage.py render_menu` to print the whole registered tree, or
  `--name AppMenu` for one menu.
- **Sidebar renders but is empty.** Every item was filtered out. A leaf whose
  `view_name` will not reverse is hidden, a leaf whose `check` returns false is
  hidden, and a container with no visible children hides itself. Set
  `FLEX_MENUS["log_url_failures"] = True` to see the reversal failures.
- **`view_name` does not resolve.** The name is wrong, unnamespaced (`"user-list"`
  where the app defines `"users:list"`), or the pattern needs arguments. Pass those
  arguments as keyword arguments to `{% render_menu %}` — they are filtered down to
  the ones the pattern captures.
- **A linked section shows no toggle.** Every one of its children is hidden, so it is drawn as a
  plain link. Check each child's `check`.
