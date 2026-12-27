# FS-006: Application menu

**Serves**: G1 (A complete, responsive application shell that a project configures rather than builds), G10 (A consistent UI around the third-party packages projects already rely on, without extending or replacing them)

The application menu is the navigation drawn in the shell's left sidebar. A developer declares it
in Python as a tree of django-flex-menus items appended to `AppMenu`, with labels, icons, badges
and visibility checks, and the shell renders that tree on every page through `SidebarRenderer`.
A user of the site sees the pages they may reach, grouped under headings or in sections that
open and close, nested as deep as the developer arranged them, with the page they are on marked
as current. A section can also be a page in its own right: its heading opens that page, and a
toggle in the same row shows or hides the pages under it. On the shell's icon rail, a section's
pages open in a fly-out beside its icon.

The sidebar that holds the menu (its header, footer, width, breakpoint and how it collapses) is
the shell's, described in FS-001. A mounted app's own menu replaces `AppMenu` on that app's
pages; how an app is mounted is FS-014, and this spec covers only the menu side of it.

## User stories

### US-1 — A developer builds the sidebar menu for their project — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/837

The developer appends `MenuItem`, `MenuGroup` and `MenuCollapse` objects to `AppMenu` in a
`menus.py` module of one of their apps. Each item names its destination by URL name or URL,
carries its label, icon and optional badge in `extra_context`, and may carry a `check` that
decides per request whether it is shown. They can render the same tree, or another menu they
declare, anywhere else with `{% render_menu %}`, and point the sidebar at a different menu.

**Acceptance scenarios**

1. **Given** a `menus.py` in an installed app that calls `AppMenu.extend([...])`, **When** any
   page is drawn, **Then** the sidebar lists those items in the order they were added, with no
   import wiring beyond the app being installed.
2. **Given** an item with `view_name="product-list"` and `extra_context={"label": "Products",
   "icon": "archive", "badge": "3"}`, **When** a page is drawn, **Then** the sidebar has a link to
   that URL showing the icon, the label and a small badge reading 3.
3. **Given** an item with no `label` in `extra_context`, **When** a page is drawn, **Then** the
   item's `name` is shown as its label.
4. **Given** a `MenuGroup` with a label and children, **When** a page is drawn, **Then** an
   uppercase heading that is not a link is drawn above its children, with a divider line above
   the heading. **Given** `"divider": False` in its `extra_context`, **Then** the heading is
   drawn without the line.
5. **Given** a `MenuCollapse` with a label, an icon and children, **When** a page is drawn,
   **Then** it renders as a `<details>`/`<summary>` section that opens and closes without
   JavaScript, closed unless it holds the current page.
6. **Given** an item whose `check` is a callable returning false for the request, **When** a
   page is drawn, **Then** the item and everything under it are left out.
7. **Given** a leaf item whose `view_name` does not reverse, **When** a page is drawn, **Then**
   the item is left out rather than raising, and with `FLEX_MENUS["log_url_failures"]` on the
   failure is logged to the `flex_menu.menu` logger.
8. **Given** a `MenuGroup` or `MenuCollapse` that has no children, or whose children are all
   hidden, **When** a page is drawn, **Then** the group is left out entirely.
9. **Given** a mounted app's `menu_item()` appended to `AppMenu`, **When** a page is drawn,
   **Then** the sidebar has an entry with the app's name and icon linking to its landing page,
   shown only to requests the app permits.
10. **Given** `<c-app.sidebar menu="AdminMenu" />` in a project template, **When** that page is
    drawn, **Then** the sidebar renders `AdminMenu` instead of `AppMenu`, with no back link.
11. **Given** `FLEX_MENUS["renderers"]` without a `"sidebar"` key, **When** a page is drawn,
    **Then** resolving the renderer raises `ValueError` listing the renderers that are
    registered.
12. **Given** a `MenuCollapse` with a `view_name` or `url` as well as children, **When** a page is
    drawn, **Then** its heading is a link to that page, and a toggle button inside the same row
    shows or hides its children. The toggle carries `aria-expanded`, `aria-controls` naming the
    list it opens, and an accessible name that says which section it opens.
13. **Given** a linked `MenuCollapse` whose children are all hidden, **When** a page is drawn,
    **Then** it is drawn as a plain link, with no toggle. **Given** one whose `view_name` does not
    reverse, **Then** it is left out with everything under it.
14. **Given** a `MenuCollapse` inside another `MenuCollapse`, or a `MenuGroup` inside a
    `MenuCollapse`, at any depth, **When** a page is drawn, **Then** each level is indented under
    the one above it, and each section opens and closes on its own.
15. **Given** a `MenuCollapse` without a link, **When** a page is drawn, **Then** it is drawn and
    behaves exactly as in scenario 5, whatever linked sections sit beside it.

### US-2 — A user moves around the site with the sidebar menu — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/837

The user sees the pages they are allowed to reach, grouped as the developer arranged them. The
entry for the page they are on is marked as current, and any section that contains it is open.
When the sidebar is collapsed to an icon rail, each entry still names itself.

**Acceptance scenarios**

1. **Given** a user on the page an item points at, **When** the page is drawn, **Then** that item
   is highlighted and its link carries `aria-current="page"`.
2. **Given** a user on a page that a child of a `MenuCollapse` points at, **When** the page is
   drawn, **Then** the collapse is open and marked as holding the current page, as is every
   ancestor above it.
3. **Given** a user on a page of a mounted app, **When** the page is drawn in a host whose menu
   has that app's `menu_item()` entry, **Then** the entry is current on every page of the app,
   not only its landing page.
4. **Given** a user who fails an item's `check`, such as an anonymous visitor and an item checked
   with `user_is_authenticated`, **When** a page is drawn, **Then** the item is not in the menu.
5. **Given** the sidebar collapsed to its icon rail, **When** the user points at a top-level
   item, **Then** its label shows as a tooltip, top-level labels and badges are hidden, and a
   collapsible section's contents keep their labels so its fly-out is readable.
6. **Given** a screen reader, **When** the user lists landmarks, **Then** the menu is a `<nav>`
   named by the menu's `label` ("Main navigation" for `AppMenu`), and every link and section
   summary has an accessible name.
7. **Given** a linked section, **When** the user presses its heading, **Then** the section's own
   page opens. **When** they press its toggle by mouse or touch, or with Enter or Space from the
   keyboard, **Then** the pages under it show or hide without leaving the page, and the toggle's
   `aria-expanded` follows.
8. **Given** a user on a linked section's own page, **When** the page is drawn, **Then** the
   section is open and its row is highlighted, link and toggle together, with the link carrying
   `aria-current="page"`. **Given** a user on a page under it, **Then** the section is open and
   its row is not highlighted.
9. **Given** a linked section, **When** the user points at its toggle, **Then** the row may show
   its hover colour. **When** they press the toggle, **Then** the row never takes the current
   page's colour: only pressing the link does that.
10. **Given** a user on a page several sections deep, **When** the page is drawn, **Then** every
    section above it is open, each level indented under its parent, so the current page is in
    view without opening anything.
11. **Given** the sidebar collapsed to its icon rail, **When** the user points at or tabs onto a
    section, linked or not, **Then** a fly-out beside the rail lists the pages under it with their
    labels, nested sections included. A linked section's icon opens its own page, and its toggle
    is not shown on the rail.
12. **Given** a fly-out showing on the rail, **When** the user moves the pointer from the section's
    icon onto the fly-out, crossing the sidebar's resize handle on the way, **Then** the fly-out
    stays open until the pointer has left both the icon and the fly-out. **Given** focus inside the
    fly-out, **Then** it stays open while focus is inside it.

## Behaviour

### Menus shipped in `mvp.menus`

| Name | What it is |
| --- | --- |
| `AppMenu` | `Menu("AppMenu")` with `extra_context={"label": _("Main navigation")}`. Ships empty. |
| `AccountCenterMenu` | The Account Center's own navigation (FS-013). Ships with entries for `account-center` and `account-preferences`. Extended the same way as `AppMenu`. |
| `MenuGroup` | `MenuItem` subclass: a labelled, non-clickable section heading with its children below it. Hidden when it has no URL and no visible children. |
| `MenuCollapse` | `MenuGroup` subclass that sets `extra_context["collapsible"] = True` on a fresh copy of the dict it was given. Given a `view_name` or `url`, it is also a link to its own page. |

`MenuItem` and `Menu` come from `flex_menu`. Every item takes `name`, `view_name`, `url` (string or
`callable(request, *args, **kwargs)`), `params`, `children`, `check` (bool or `callable(request,
**kwargs) -> bool`) and `extra_context`. An item may have a URL, children, or both
(django-flex-menus 0.4.7 and later). An item with a URL stays in the menu when all its children are
hidden, and an item whose URL does not reverse is left out with its children. A bare `MenuItem(...)`
with no `parent` attaches to flex-menus' global root, not to `AppMenu`; attach with
`AppMenu.append(item)` or `AppMenu.extend([...])`. `AppMenu.children` is a tuple.

flex-menus' app config autodiscovers a `menus` module in every installed app. An import error
in it propagates and stops startup.

### `extra_context` keys the sidebar reads

| Key | Leaf item | `MenuGroup` | `MenuCollapse` |
| --- | --- | --- | --- |
| `label` (defaults to `name`) | drawn | heading | summary text |
| `icon` (an easy-icons name) | drawn | not drawn | drawn |
| `badge` | small badge after the label | not drawn | not drawn |
| `divider` | — | `False` leaves out the line above the heading | — |

### Current item

flex-menus marks an item current when its `view_name` equals the request's resolved `view_name`. An
item with a literal or callable `url` is compared by path, ignoring the query string, fragment and a
trailing slash. A parent is current when any visible child is, all the way up. `SidebarRenderer`
adds `current` to each item's context, true only when the item's own page is the one being viewed,
which is what tells a linked section's own page from a page under it. `MountedApp.menu_item()`
builds an entry whose current state is "this request belongs to that app", so it stays current
across all of the app's pages. The processed tree is cached on the request per menu name.

### Rendering

`SidebarRenderer` (`mvp.renderers`) uses these templates, which a project may override:

| Depth / kind | Template | Draws |
| --- | --- | --- |
| Depth 0 | `menus/sidebar/container.html` | `<nav aria-label="{{ label }}">` around a `<c-menu>` |
| Leaf | `menus/sidebar/item.html` | `<c-menu.item>` with `href`, `active`, `icon`, the label in a `<span>`, and `<c-badge size="sm">` when `badge` is set |
| Parent, `collapsible` | `menus/sidebar/parent.html` | `<li><details>` (open when current) with an `<summary aria-label>` |
| Parent, `collapsible` with a link | `menus/sidebar/parent.html` | `<li>` holding one row with the link and a toggle `<button>`, then the child list, open when current; the row highlighted when `current` |
| Parent, group | `menus/sidebar/parent.html` | an empty `<li>` divider (unless `divider` is `False`) then `<c-menu.title>` |

`SidebarRenderer.get_context_data()` adds `in_group`, true when any ancestor is collapsible. A
label, badge or heading outside a collapsible group carries `mvpl-rail-hide`, which hides it in
the icon rail. Leaf items carry `is-drawer-close:tooltip` with `data-tip="{{ label }}"`, so the
rail shows the label on hover. Both kinds of collapsible section share one class, and the rail's
rules for fly-outs also match a bare `<details>` group, so a section a project draws itself keeps
its fly-out. The icon and label are drawn by one component, `<c-app.sidebar.label>`, for both.
`assets/js/nav_branch.js` toggles a linked section, and `assets/js/rail.js` places tooltips and
fly-outs beside their item. While a fly-out shows, the sidebar is drawn above its resize handle.

The project registers the renderer in settings:

```python
FLEX_MENUS = {
    "renderers": {"sidebar": "mvp.renderers.SidebarRenderer"},
    "log_url_failures": DEBUG,  # optional; defaults to settings.DEBUG
}
```

### Which menu the sidebar draws

`<c-app.sidebar>` (`cotton/app/sidebar/index.html`) fills its body in this order:

1. The `body` slot, when given, replaces the whole middle.
2. A non-empty `menu` attribute renders that menu by name.
3. Otherwise, when the context processor's `mounted_menu` is set (the page belongs to a
   mounted app, or the project has a main app), that menu is rendered, preceded by
   `<c-app.sidebar.back>` (a "Back to {site name}" link to `brand-url`) when `mounted_app` is
   set.
4. Otherwise `AppMenu`.

An unknown menu name passed to `{% render_menu %}` raises `TemplateSyntaxError`. Keyword
arguments given to `{% render_menu %}` reach each item's `check` and URL resolution, filtered to
the arguments a URL pattern captures.

### Mounted apps

`MountedApp.menu_item(name=None, **extra_context)` returns the host's entry for an app: linking
to `landing`, labelled with the app's `name` and `icon` (either replaceable through
`extra_context`, which may also add `badge`), checked with the app's `has_permission()`. The
package never writes into a host's menus. A mounted app's own `menu` is drawn in the sidebar on
its pages; a page served by no mount belongs to the first app whose menu marks it current. A
refused request draws no app menu and falls back to `AppMenu`.

### Diagnostics

`python manage.py render_menu` (from django-flex-menus) prints the registered tree, and
`--name AppMenu` prints one menu.

## Decisions

- The menu is declared in Python, not templates, so apps can each add their own entries and a
  check can hide an entry per request; the markup is entirely the renderer's templates, so a
  template override changes the look without touching any menu declaration.
- A collapsible section without a link is a `<details>` element, so it opens and closes with no
  JavaScript. A linked section needs a toggle that is not its link, which takes a few lines of
  script. Without JavaScript its link still works, and it is drawn open whenever it holds the
  current page.
- A linked section's toggle sits inside its highlighted row, not beside it, so link and toggle
  read as one entry. Pressing the toggle keeps the row in its hover colour: the current page's
  colour means "you are here", and pressing the toggle goes nowhere.
- The toggle draws the same disclosure caret as a `<details>` section, so linked and unlinked
  sections look alike.
- A rail fly-out stays open while the pointer travels to it, so a section's pages can be reached
  from the rail at all.
- A group with no visible children hides itself, so a section can be declared before its first
  page exists.

## Out of scope

- The sidebar itself: its header, footer, width, breakpoint, collapse modes and `hx-boost`
  (FS-001).
- A record's row of local navigation tabs, `LocalNavigationRenderer` (FS-001).
- The navigation picker (FS-017).
- Authorization: `check` hides an entry, it does not protect the page it links to.

## Code

- `mvp/menus.py`, `mvp/renderers.py` (`SidebarRenderer`)
- `mvp/templates/menus/sidebar/`, `mvp/templates/cotton/app/sidebar/index.html`,
  `mvp/templates/cotton/app/sidebar/back.html`, `mvp/templates/cotton/app/sidebar/label.html`
- `assets/js/nav_branch.js`, `assets/js/rail.js`, the menu and rail rules in `mvp/tailwind/base.css`
- `mvp/mounted.py` (`MountedApp.menu_item`, `MountedApp.shell`), `mvp/context_processors.py`
- Tests: `tests/test_menus.py`, `tests/test_renderers.py`, `tests/test_mounted.py`
- Docs: `docs/navigation.md`, `docs/mounted-apps.md`
