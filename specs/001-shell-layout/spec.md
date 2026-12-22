# FS-001: Configurable shell layout

**Serves**: G1 (A complete, responsive application shell that a project configures rather than builds), G7 (Customization that never dead-ends, from view configuration through component override to a project's own CSS)

Every page django-mvp draws sits in one application shell: a header, a left sidebar, the page, an
optional right sidebar and a footer. The shell is a single django-mvp-layout layout, `#mvp-app`,
arranged by the layout code in `MVP_CONFIG["layout"]["view"]`. A developer configures the
arrangement, both sidebars and the header's toolbar from settings, and replaces any one region for
a page by filling a template block. A user of the site opens and closes the sidebars, finds them as
they left them on the next page, and reaches the same controls on a phone and on a wide screen.

What the left sidebar's menu holds is the application menu, described in FS-006.

## User stories

### US-1 — A developer arranges and configures the shell for the whole project — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/840

The developer writes one layout code to decide where each region runs and which regions stay in
place while the page scrolls, and sets both sidebars' behaviour, breakpoint, collapse mode and
width, the sidebar's title and the header's toolbar lists, all in `MVP_CONFIG["layout"]`. A wrong
value is reported by Django's system checks before any page is served.

**Acceptance scenarios**

1. **Given** a project that sets nothing under `layout`, **When** a page is drawn, **Then** the
   shell is arranged by `lHh LpR lff`: a left sidebar running the full height of the window, the
   header and the page beside it and a footer below, with the header and both sidebars kept in place
   while the page scrolls.
2. **Given** another layout code in `layout.view`, **When** any page is drawn, **Then** the root
   `#mvp-app` carries that code as `data-mvpl-view` and the regions follow it. A lower-case `h`
   lets the header scroll away, and `--mvp-header-height` then reads `0px`.
3. **Given** a `layout.view` that is not a layout code, **When** the system checks run, **Then**
   error `mvp.E010` names the setting and gives django-mvp-layout's reason.
4. **Given** a `behavior`, `breakpoint` or `collapse` of either sidebar that django-mvp-layout does
   not accept, such as `breakpoint: "never"`, **When** the system checks run, **Then** error
   `mvp.E011` names the setting.
5. **Given** a sidebar with `behavior: "auto"`, **When** the window is narrower than its
   `breakpoint`, **Then** the sidebar is a drawer over the page, and at or above it the sidebar
   sits beside the page. **Given** `overlay`, **Then** it is a drawer at every width.
6. **Given** a sidebar beside the page with `collapse: "offcanvas"`, **When** it is closed,
   **Then** it slides fully away. **Given** `icons`, **Then** it closes to an icon rail whose items
   keep their names as `aria-label` and tooltip. **Given** `none`, **Then** it stays open beside the
   page, no toggle is drawn there and a remembered closed state is neither used nor overwritten.
7. **Given** `resizable: True` on a sidebar, **When** it sits beside the page, **Then** a visitor
   can drag its edge, and the chosen width is drawn by the server on the next page.
8. **Given** component names in `layout.navbar.end` and `layout.navbar.actions`, **When** a page
   is drawn, **Then** the `end` components are drawn in the header in order, then the `actions` as
   a row of square buttons. While the left sidebar is a drawer, the `actions` row is drawn under the
   sidebar's brand instead, never in both places.
9. **Given** `layout.sidebar.title`, **When** a page is drawn, **Then** that name is shown beside
   the site's icon. **Given** none, **Then** `MVP_CONFIG["site_name"]` is shown, else the current
   site's name.
10. **Given** `layout.sidebar.boost: True`, **When** the sidebar is drawn, **Then** it carries
    `hx-boost="true"` and `hx-ext="head-support"`, its links navigate with htmx, and the
    `<head>` of the page a link reaches is merged into the current one.

### US-2 — A developer changes the shell around one page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/840

The developer building one page fills a block of `mvp/base.html` to replace one region, gives the
page a right sidebar, a breadcrumb trail from a template, local navigation under the header, a
strip under the navbar, or another layout code.

**Acceptance scenarios**

1. **Given** a template that fills `app.secondary_sidebar`, **When** the page is drawn, **Then**
   the shell has a right sidebar holding that content, configured by `layout.secondary_sidebar`,
   and the header's button for it is shown. **Given** the block left empty, **Then** there is no
   right sidebar and no button for one.
2. **Given** a template that fills `app.sidebar.header`, `app.sidebar.body`, `app.sidebar.footer`
   or `app.navbar.start`, **When** the page is drawn, **Then** that content replaces the region and
   the neighbouring regions are unchanged. **Given** the block left empty, **Then** the component's
   own default is drawn.
3. **Given** a template that empties `app.header`, `app.sidebar` or `app.footer`, **When** the page
   is drawn, **Then** that area is not drawn at all.
4. **Given** a template that fills `app.breadcrumbs` with `<c-mvp.breadcrumbs.item>` steps,
   **When** the page is drawn, **Then** those steps replace the trail the view declared. **Given**
   it empty, **Then** the view's `page.breadcrumbs` is drawn, and a page with neither draws no
   breadcrumb landmark.
5. **Given** a view whose context holds `local_menu`, **When** the page is drawn, **Then** that menu
   is drawn as a row of local navigation in the header's tray. **Given** a template that fills
   `app.header.tray`, **Then** its content takes the row's place.
6. **Given** a template that sets `layout_view` around the shell (in its context, or with
   `{% with %}` in the `app` block), **When** that page is drawn, **Then** it is arranged by that
   code and every other page keeps the project's code.
7. **Given** `<c-mvp.page fill>` on a page, **When** it is drawn, **Then** the page fills the room
   the layout leaves it and the window itself does not scroll.

### US-3 — A user moves around the site in the shell — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/840

A visitor opens and closes the sidebars, on a phone and on a wide screen, and finds them in the
state they left them on the next page.

**Acceptance scenarios**

1. **Given** a wide screen and the left sidebar open, **When** the visitor presses the toggle in
   its brand row, **Then** it closes as its `collapse` says and the header shows a button to open
   it, with the brand mark beside it. Opening it again hides the header's button and brand.
2. **Given** a visitor who closed a sidebar, **When** they load another page, **Then** it is drawn
   closed from the first paint, without sliding. The left and right sidebars are remembered apart.
3. **Given** a phone, **When** the visitor presses the header's sidebar button, **Then** the
   sidebar opens as a drawer over the page, and the backdrop, Escape and its own toggle close it.
4. **Given** a signed-in visitor, **When** they look at the sidebar's footer, **Then** it holds the
   account button that opens their account menu. **Given** a visitor who is not signed in, **Then**
   it holds a log-in button.
5. **Given** a breadcrumb trail too wide for its box, **When** the page is drawn, **Then** the
   middle steps fold into a "…" menu, keeping the first step, the parent and the current page.
6. **Given** a browser that runs no script, **When** a page is drawn, **Then** the page and its
   links work, each sidebar is drawn as the server resolved it, and every breadcrumb step shows.

### US-4 — A developer puts a control under the site's name in the sidebar — **delivered**

Delivered in https://github.com/django-mvp/django-mvp/pull/916

Issue: https://github.com/django-mvp/django-mvp/issues/915

The developer names a Cotton component in `MVP_CONFIG["layout"]["sidebar"]["subtitle"]`, or fills
the sidebar header's `subtitle` slot, and a control such as a menu button naming the current
workspace is drawn under the site's name, without copying the header template.

**Acceptance scenarios**

1. **Given** the `subtitle` slot filled, **When** the sidebar is drawn, **Then** its content sits
   under the brand row, outside the link home, and the brand icon and the site's name stay inside
   that one link.
2. **Given** `layout.sidebar.subtitle` naming a component and the slot empty, **When** the sidebar
   is drawn, **Then** that component is drawn in the same place. **Given** both, **Then** the slot
   wins.
3. **Given** neither, **When** the sidebar is drawn, **Then** nothing extra is rendered.
4. **Given** `collapse: "icons"`, **When** the sidebar is a rail, **Then** the subtitle is hidden
   with the rail's other labels.

## Behaviour

### Settings (`MVP_CONFIG["layout"]`)

| Key | Default | Meaning |
|---|---|---|
| `view` | `"lHh LpR lff"` | Layout code: three groups of three letters (top, middle, bottom row; left, centre, right). `h` header, `l` left sidebar, `p` page, `r` right sidebar, `f` footer. Upper case keeps the area in place while the page scrolls. Parsed by django-mvp-layout's `LayoutView` |
| `sidebar.behavior` | `"auto"` | `auto`, `docked` or `overlay` |
| `sidebar.breakpoint` | `"lg"` | `sm`, `md`, `lg`, `xl`, `2xl`: from this width the sidebar sits beside the page |
| `sidebar.collapse` | `"offcanvas"` | `offcanvas`, `icons` (icon rail) or `none`. No effect under `overlay` |
| `sidebar.width` | `"16.25rem"` | Open width, a CSS length |
| `sidebar.resizable` | `False` | Drag handle while beside the page; the chosen width is kept in a cookie |
| `sidebar.title` | `None` | Name beside the brand icon; falls back to `site_name`, then the current site's name |
| `sidebar.subtitle` | `None` | Cotton component name drawn under the site's name, outside the link home. The sidebar header's `subtitle` slot is drawn instead when filled |
| `sidebar.boost` | `False` | Puts `hx-boost` and htmx's head-support extension on the sidebar |
| `secondary_sidebar.*` | `breakpoint "xl"`, `behavior "auto"`, `collapse "offcanvas"`, `width "18rem"`, `resizable False`, `label _("Page details")` | The right sidebar; `label` names it and its header button |
| `navbar.end` | `[]` | Cotton component names drawn at the header's end, at every width |
| `navbar.actions` | `["mvp.actions.theme-cycle", "mvp.actions.language-switcher-modal"]` | Component names drawn as square buttons after `end`; moved under the sidebar's brand while the sidebar is a drawer |
| `navbar.mobile.sidebar_toggle` | `True` | Whether the header draws its own sidebar toggle below the breakpoint. Under `overlay` it is always drawn |
| `navbar.class` | `"mvp-header-bg"` | Background classes on the header area; replace the default |

A component name in `navbar.end` and `navbar.actions` is written as it follows `c-` in a tag and
is drawn with `<c-component :is="...">`. Removed keys `layout.sidebar.footer`,
`layout.navbar.desktop.end` and `layout.navbar.mobile.end` are popped from the merged config with an
`MVPDeprecationWarning`.

System checks (`mvp/checks.py`, `check_layout`): `mvp.E010` for a refused `layout.view` (an empty
code passes and django-mvp-layout draws its default), `mvp.E011` for each refused `behavior`,
`breakpoint` or `collapse` of `sidebar` or `secondary_sidebar`, read against
`mvp_layout`'s `Sidebar.BEHAVIORS`, `Sidebar.BREAKPOINTS` and `Sidebar.COLLAPSES`.

### Structure of `mvp/base.html`

```
{% block announcement %}            outside the shell, scrolls away
<div class="contents" data-mvp-breakpoint data-mvp-collapse>
  <c-layout :view="layout_view" id="mvp-app">
    <c-layout.header class="mvp-header …">  <c-app.header> → <c-app.navbar>, tray, below
    <c-app.sidebar>                          left sidebar (django-mvp-layout, view="HbF")
    <c-layout.page> <c-app.main>             content, then messages
    <c-layout.sidebar side="right">          only when app.secondary_sidebar is filled
    <c-layout.footer> <c-app.footer>
  </c-layout>
  {% block app.dock %}                       empty
</div>
```

`layout_view` is `layout_view` from the context when set, else `layout.view`. The wrapper carries
`data-mvp-breakpoint` (the left sidebar's breakpoint, or `never` under `overlay`) and
`data-mvp-collapse`; the stylesheet keys `mvp-desktop-only`, `mvp-mobile-only` and `mvp-dock-only`
off them, so a project overriding `app` keeps the wrapper. A page variable named `breakpoint` or
`collapse` changes nothing.

### Template blocks

| Block | Replaces |
|---|---|
| `head`, `title`, `head.title`, `styles`, `extra_js` | Document head, title, stylesheet, scripts |
| `announcement` | Empty banner slot above the shell |
| `app` | The whole shell and its wrapper |
| `app.header` | The header area: navbar, tray, below strip. Emptied, no header area is drawn |
| `app.navbar` | The navbar row; the tray is kept |
| `app.navbar.start` | Sidebar toggle, brand mark and trail |
| `app.breadcrumbs` | The trail's steps; empty falls back to `page.breadcrumbs` |
| `app.navbar.center` | Empty; content sits mid-row |
| `app.navbar.end` | Empty; content is drawn before the configured `end` widgets |
| `app.header.tray` | Local navigation from `local_menu` (rendered with the `local` renderer), else nothing |
| `app.header.below` | Empty; a full-width strip under the navbar and tray |
| `app.sidebar` | The whole left sidebar (`<c-app.sidebar>`) |
| `app.sidebar.header`, `app.sidebar.body`, `app.sidebar.footer` | Brand row, menu, footer |
| `app.main`, `content` | The main area, the page content |
| `app.messages` | The message toasts (`<c-mvp.messages>`) |
| `app.secondary_sidebar` | Right sidebar content; empty draws no right sidebar |
| `app.footer` | The footer area. Emptied, no footer is drawn |
| `app.dock` | Empty. A project fills it with daisy-cotton's `<c-dock>` for a bottom bar on phones |

The `head` and `body` portals (`<c-portal name="head" />`, `<c-portal name="body" />`) sit outside
every block, so overriding one keeps them.

### Components

- `<c-app.sidebar>`: django-mvp-layout's left sidebar, `persist="mvp-sidebar"`. Props `menu`,
  `collapse`, `title`, `boost`, `bg` (`mvp-sidebar-bg`), `brand-url`; slots `header`, `body`,
  `footer`. The body draws the mounted app's back link and menu, else `AppMenu`, with the `sidebar`
  renderer (FS-006).
- `<c-app.sidebar.header>`: brand mark, the collapse toggle, and the actions row shown only while
  the sidebar is a drawer.
- `<c-app.sidebar.footer>`: a fixed composition of `<c-mvp.user.sidebar-menu>` and
  `<c-mvp.actions.login>` (docs/adr/0023). A project changes it by filling `app.sidebar.footer` or
  overriding `cotton/app/sidebar/footer.html`.
- `<c-app.header>`: slots `above`, default (the navbar), `tray`, `below`.
- `<c-app.navbar>`: slots `start`, `breadcrumbs`, `center`, `end`; draws the htmx loading spinner
  `#mvp-htmx-indicator`, the `end` and `actions` lists and the hidden right sidebar toggle.
- `<c-mvp.brand.mark>`: the brand icon and name, drawn in the sidebar header and in the header
  while the sidebar is closed. Override `cotton/mvp/brand/mark.html` to draw a logo instead.
- `<c-mvp.breadcrumbs>` and `<c-mvp.breadcrumbs.item>`: steps `{text, href, icon}`; a step without
  `href` is the current page. The trail measures its own box and folds (middle steps into "…", then
  the first step to its icon, then the parent cut short); under 36rem of header width it takes its
  own row.

### State and script

- Each sidebar's open or closed state is a cookie (`mvpl-mvp-sidebar` for the left,
  `mvpl-mvp-secondary-sidebar` for the right) that the server reads, so the page is drawn in that state. A value
  other than `open` or `closed` is ignored. First visit: open at or above the breakpoint, closed
  below it.
- A project follows the shell from its own CSS and script through django-mvp-layout's
  `data-mvpl-state` (`open`/`closed`) and `data-mvpl-mode` (`docked`/`overlay`) on each sidebar,
  and the `mvpl:change` event on `#mvp-app`. django-mvp keeps no store of its own.
- `--mvp-header-height` on `:root` is the measured header height while the header stays in place,
  `0px` when it scrolls away or the page has no `.mvp-header`, and `4rem` before the script runs.
- Below the breakpoint the drawer is sized for touch through `--mvp-sidebar-text` (`1rem`) and
  `--mvp-sidebar-target` (`2.75rem`) on the wrapper.
- Without script the sidebars cannot be toggled; they stay as the server drew them.
- A printed page carries the content alone.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- The shell is one django-mvp-layout layout, which owns stacking, sliding, state and its cookie;
  django-mvp keeps the menu, the rail's tooltips, the header height, the responsive classes, the
  brand mark and the toolbar lists. See docs/adr/0048-the-shell-is-a-layout-arranged-by-a-layout-code.md.
- Responsive visibility is decided by stylesheet rules keyed off `data-mvp-breakpoint`, never by
  script after first paint, so nothing flashes and it holds without JavaScript. See
  docs/adr/0021-responsive-visibility-is-resolved-by-the-browser.md.
- The system check reads values with django-mvp-layout's own parser and choices, never a copy, so
  a value the layout would refuse on every page is reported at startup.
- The sidebar footer is a fixed composition, changed by template override rather than a setting.
  See docs/adr/0023-the-sidebar-footer-is-a-fixed-composition.md.
- The theme and language controls sit in the header's actions, reachable whether the sidebar is
  open or not. The language control draws nothing on a project without translations, so the
  default costs such a project nothing.
- The right sidebar is a region of the shell; the page's side panel (FS-003) is part of the page.
  Both exist and a page may use either.
- No dock ships. The header draws its own sidebar toggle on a phone by default, and a project that
  wants a bottom bar fills `app.dock` with daisy-cotton's `<c-dock>`.

## Out of scope

- The contents of the sidebar's menu, local navigation menus and their renderers: FS-006.
- Themes and the header, sidebar and page colours: FS-002.
- The page inside the shell (title, side panel, width): FS-003.

## Code

- `mvp/templates/mvp/base.html`, `mvp/templates/base.html`
- `mvp/templates/cotton/app/` (`header.html`, `navbar.html`, `main.html`, `footer.html`, `sidebar/`)
- `mvp/templates/cotton/mvp/brand/mark.html`, `mvp/templates/cotton/mvp/breadcrumbs/`
- `mvp/config.py` (`layout`), `mvp/checks.py` (`layout_messages`, `check_layout`)
- `mvp/tailwind/base.css`, `assets/js/header_height.js`, `assets/js/breadcrumbs.js`, `assets/js/rail.js`
- Docs: `docs/layout.md`, `docs/configuration.md`
