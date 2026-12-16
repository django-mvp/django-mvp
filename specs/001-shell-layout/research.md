# FS-001 research

Built from:

- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/050-shell-layout-code/research.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/029-layout-state-store/research.md

## The shell on a layout code

**Spec**: [spec.md](spec.md) · **Decisions**: [decisions.md](decisions.md)

This file answers every planning note by name, records what the prototype holds and where `main`
has moved since, and lists what already exists for each new piece. The plan is written from it.

### Assumptions checked

- **django-mvp-layout 0.3.0 is released and installed.** `pyproject.toml` requires
  `django-mvp-layout>=0.3.0,<0.4`, added by issue 750, which has merged. `mvp/base.html` already
  links `mvp_layout/layout.css` and `mvp_layout/layout.js`, and `mvp_layout` is in the demo's and the
  tests' `INSTALLED_APPS`.
- **The sidebar takes `behavior`, `width`, `breakpoint`, `collapse`, `persist` and `label`.** Read
  in 0.3.0's `cotton/layout/sidebar.html` and `Sidebar.settle`. `behavior` accepts `auto`,
  `docked` and `overlay`, `collapse` accepts `offcanvas`, `icons` and `none`, and `breakpoint`
  accepts `sm` to `2xl`, defaulting to `lg` on the left and `xl` on the right. Any other value
  raises `LayoutOptionError` when the sidebar is drawn, which is why the system check reads them.
- **The package's choices are public.** `mvp_layout.templatetags.mvp_layout.Sidebar` holds the
  tuples `COLLAPSES`, `BEHAVIORS`, `BREAKPOINTS` and `DEFAULT_BREAKPOINTS`, and `Sidebar.choose(name,
  value, choices, default)` raises `LayoutOptionError` with the message "X is not a sidebar
  {name}. Choose one of: …".
- **A sidebar with no content draws nothing.** 0.3.0's `cotton/layout/sidebar.html` renders the
  `aside` only when its slot is not empty. A page that leaves `app.secondary_sidebar` empty has no
  right sidebar.
- **The remembered state is read on the server.** `Sidebar.settle` reads the cookie
  `mvpl-<persist>`, accepts `open` or `closed` and ignores anything else, and forces `open` under
  `collapse: "none"`. On the prototype, the products page `/products/` drawn with
  `mvpl-mvp-sidebar=closed` returns the left sidebar with `data-mvpl-state="closed"`, and with
  `open` returns `open`.
- **The parser is public.** `mvp_layout.view.LayoutView.parse` reads a code and raises
  `LayoutViewError` on anything else, so the system check can call it.
- **The rail classes and the state attributes are documented.** `.mvpl-rail-hide` and
  `.mvpl-rail-only` are in 0.3.0's `layout.css`. `data-mvpl-state`, `data-mvpl-mode` and
  `data-mvpl-when` are listed in its `docs/developer/styling.md`, and the `mvpl:change` event in
  `docs/developer/scripting.md`.
- **The toggle hides itself when there is nothing to toggle.** `cotton/layout/toggle.html` passes
  `{{ attrs }}` through to its `<button>`, and `layout.js` sets `el.hidden = !canToggle(sb)` on
  every toggle when the layout mounts and on every change. A toggle drawn with `hidden` is shown by
  the script only where its sidebar exists.
- **`<c-mvp.page fill>` exists on `main`.** `cotton/mvp/page/index.html` takes `fill` and marks the
  page `mvp-page-fill`.
- **The language control is harmless on a project without translations.** Both
  `mvp.actions.language-switcher` and `mvp.actions.language-switcher-modal` draw nothing without
  `request.LANGUAGE_CODE` or a `set_language` URL.

### The prototype

Branch `prototype-layout`, issue https://github.com/django-mvp/django-mvp/issues/719. It branched
from `main` at `0c992871` on 2026-11-24.

#### What section 1 asks for

Section 1 of `PROTOTYPE.md`, "The shell on a layout code", replaces the daisyUI drawer with one
django-mvp-layout `<c-layout>` arranged by `MVP_CONFIG["layout"]["view"]`, default `lHh LpR lff`.
It asks for:

- a left sidebar with `HbF` stacking, so its brand row and footer stay put while the menu scrolls
- a right sidebar filled by `{% block app.secondary_sidebar %}` and opened from a header button
- a header that shows its menu button and brand only while the left sidebar is out of sight, and a
  sidebar brand row that carries the button that closes it
- the toolbar split in two lists: `navbar.end`, drawn at every width, and `navbar.actions`, drawn in
  the header beside a docked sidebar and in a row under the sidebar's brand while it is a drawer
- the brand mark as one component, `c-mvp.brand.mark`
- a sidebar footer that holds only the account button or the log-in button
- local navigation under the breadcrumbs, named by a view as `local_menu`
- the dock's sidebar item opening the layout's left sidebar

#### Decisions in it that touch the shell

From "Decisions" and "Decided on my own":

- The drawer is 20rem wide and the docked sidebar 16.25rem (`layout.sidebar.width`).
- The brand's name is always shown beside the icon. `layout.navbar.mobile.site_name` goes.
- Log in sits in the sidebar's footer, so the header draws no log-in button by default.
- The right sidebar remembers its state apart from the left one (`mvp-secondary-sidebar`).
- The header is sticky only through an upper-case `H` in the code. `layout.navbar.sticky` goes.

#### Faked or skipped items that touch the shell

- The layout store (`assets/js/layout.js`) and its demo page `/layout/store/` were left in place
  but unused. This feature removes them (FR-027).
- `mvp/layout.py` and the template tags that read it were left in place but unread. This feature
  removes them.
- The menu-driven dock's item was changed. The template-declared `c-mvp.dock.item` did not exist
  when the prototype branched.
- No system check was written. The prototype draws an error page for a bad code.
- The prototype's demo layout pages, theme pages and icon aliases belong to issue 752 and are not
  ported here.

#### Where `main` has moved since

| Change on `main` | What this feature does |
|---|---|
| Pull request 725: `c-mvp.dock.item`, a dock in a template, whose `toggle` names `mvp-app-toggle` | Keeps it and makes `toggle` open the layout's left sidebar (decision 21) |
| Pull request 725: `layout.navbar.mobile.site_name` | Removes it (FR-009) |
| Pull request 725: dock padding rules keyed to `.drawer-content` | Re-keys them to the new shell (decision 25) |
| Pull request 725: `MobileFooterNavRenderer` deprecated | Keeps the deprecation and edits its docstring |
| Pull request 732: the sheet's menu | Not touched. Issue 750 kept it |
| Pull request 748: `<c-portal name="head" />` and the layout's stylesheet and script links in `mvp/base.html` | Keeps them, outside the `app` block |
| Pull request 754 and issue 750: the box rows, the card, the dialog, the sheet | Not touched. The prototype's box and sheet hunks in `base.css` are already on `main` |

### Ported files

| File on `prototype-layout` | Lands in | Ported | What differs from the prototype |
|---|---|---|---|
| `mvp/templates/mvp/base.html`, the `app` block | Same path | Whole block | `app.main` sits inside `<c-layout.page>` (decision 20). The right toggle is drawn `hidden` (decision 17). `breakpoint` and `collapse` context variables are not read (decision 22) |
| `mvp/templates/cotton/app/header.html` | Same path | Whole | None |
| `mvp/templates/cotton/app/navbar.html` | Same path | Whole | The right toggle carries `hidden` (decision 17). `main`'s `mobile.site_name` hunk is removed, not kept |
| `mvp/templates/cotton/app/sidebar/index.html` | Same path | Whole | None |
| `mvp/templates/cotton/app/sidebar/header.html` | Same path | Whole | The brand name uses `mvpl-rail-hide` through the brand mark (decision 19) |
| `mvp/templates/cotton/app/sidebar/footer.html` | Same path | Whole | None |
| `mvp/templates/cotton/mvp/brand/mark.html` | Same path, new | Whole | `mvp-rail-hide` becomes `mvpl-rail-hide` (decision 19) |
| `mvp/templates/cotton/mvp/user/sidebar_menu.html` | Same path | Whole | `mvp-rail-hide` becomes `mvpl-rail-hide` (decision 19) |
| `mvp/templates/cotton/mvp/actions/login.html` | Same path | The `size` prop and `mvp-login` class | None |
| `mvp/templates/menus/dock/item.html` | Same path | Whole | The toggle branch calls `c-mvp.dock.item toggle` so the button is written once (decision 21) |
| `mvp/templates/menus/local/container.html` | Same path, new | Whole | None |
| `mvp/templates/menus/local/item.html` | Same path, new | Whole | None |
| `mvp/renderers.py`, `LocalNavigationRenderer` | Same path | The class | None |
| `mvp/config.py`, `layout.view`, `sidebar`, `secondary_sidebar`, `navbar` | Same path | Those keys | `navbar.actions` defaults to the theme and the language controls (FR-018). `navbar.end` defaults to empty. `sticky` and `mobile.site_name` are removed. `mobile.sidebar_toggle` stays (decision 5) |
| `mvp/tailwind/base.css`, the shell's part | Same path | The variants, the rail, the full-page rules, the toolbar and tray rules | The rail's label rules are not ported (decision 19). The box and sheet hunks are already on `main`. The dock padding rules are kept from `main` and re-keyed (decision 25) |
| `assets/js/rail.js` | Same path | The scroll target `${RAIL} > .mvpl-panel` | None |
| `demo/menus.py`, `ProductMenu` | Same path | The class | None |
| `demo/views.py`, `local_menu` on the product views | Same path | The three `extra_context` lines | The prototype's other view changes belong to issue 752 |
| `demo/settings.py`, `navbar` and `FLEX_MENUS` | Same path | `end`, `actions` and the `local` renderer | None |
| `assets/tailwind.css` | Not ported | | Its three demo `@source` lines belong to issue 752 |

#### Removed files (FR-027)

- `mvp/templates/cotton/app/index.html` (`c-app`)
- `mvp/templates/cotton/mvp/layout/sidebar/index.html` (`c-mvp.layout.sidebar`, the
  `mvp-app-toggle` checkbox, the `mvp-app-layout-config` payload and the pre-paint script)
- `mvp/layout.py` (`LayoutConfig`, `BREAKPOINT_WIDTHS`, `DISABLED_BREAKPOINTS`)
- `assets/js/layout.js` (the layout store) and its registration in `assets/js/index.js`
- `demo/templates/demo/layout_store.html`, `LayoutStoreDemoView` and the `layout/store/` URL
- the template tags `sidebar_has_breakpoint`, `sidebar_breakpoint_class` and
  `resolve_layout_config`, and `SIDEBAR_BREAKPOINTS`, in `mvp/templatetags/mvp.py`
- the `.drawer[data-mvp-breakpoint…]` rules for `mvp-sidebar-hidden-only` and
  `mvp-sidebar-toggle`, the `mvp-rail-hide` and `mvp-rail-only` rules, and the
  `@source inline("{sm,md,lg,xl,2xl}:drawer-open")` safelist line in `mvp/tailwind/base.css`

### Planning notes

#### 1. "This feature is specified from a prototype"

Adopted. `PROTOTYPE.md` was read in full. Section 1 and the shell entries under "Decisions" and
"Decided on my own" are summarised above.

#### 2. "The build starts once issue 750 has merged"

Adopted. Issue 750 has merged. `pyproject.toml` carries django-mvp-layout, `cotton/mvp/box/` holds
the heading and footer rows, and ADR 0047 records the card and the dialog. Nothing of it is redone.

#### 3. "The look is ported, never redrawn"

Adopted. Every file in the note's table, and every file named after it, is in the ported-files
table above, with each difference from the prototype and the decision that settles it.

#### 4. "`main` has moved since the prototype branched"

Adopted. The table "Where `main` has moved since" covers each change the note names. Pull request
732 is left to issue 750 as the note says.

#### 5. "The rail-aware variants `is-drawer-open` / `is-drawer-close`"

Adopted. The two `@custom-variant` lines are kept with their names and re-keyed:
`is-drawer-open` to `.mvpl-sidebar:not([data-mvpl-rail])` and `is-drawer-close` to
`[data-mvpl-rail]`, as the prototype has them.

#### 6. "Rail labels"

Adopted, with a change to the prototype. The prototype kept `mvp-sidebar--icons` rules that hide
`> span`, `.badge` and `.menu-title` and restore them inside a group's fly-out. The package's
`.mvpl-rail-hide` is `display: none !important` inside `@layer mvpl`, so no rule of django-mvp's
can restore a label it hides. The menu marks a label with `mvpl-rail-hide` only where it is not
inside a collapsible group, and django-mvp's own label rules go (decision 19).

#### 7. "Parsing the code"

Adopted. The check calls `LayoutView.parse` for the code and `Sidebar.choose` with the package's
tuples for each sidebar option. Nothing of the parser or the choices is copied (decision 18).

#### 8. "This feature removes"

Adopted. Every item is in "Removed files" above. `layout.navbar.sticky` is removed from
`mvp/config.py` with the other settings FR-009 names.

#### 9. "Where `data-mvp-breakpoint` sits"

Adopted as the prototype has it: on a `<div class="contents">` around `<c-layout>` in
`mvp/base.html`'s `app` block. The new shell's root is django-mvp-layout's generic `<c-layout>`,
and FR-027 removes `c-app`, the last django-mvp component that wrapped the whole shell. Adding a
component only to carry one attribute would bring back the wrapper this feature removes. The
attribute maps the sidebar's settings: `overlay` gives `never`, `auto` and `docked` give the
sidebar's breakpoint. A project that overrides the `app` block keeps the attribute only if it
keeps the wrapper, and the docs say so. That part of the layout state store's FR-017 (now part of FS-001) cannot
be met as written (decision 16).

#### 10. "The header's height"

Adopted with no change to `assets/js/header_height.js`. It reads `.mvp-header` and publishes the
height while its computed position is `sticky`. The prototype puts `mvp-header` on the layout's
`<header class="mvpl-header">`, which `layout.css` makes `position: sticky` exactly when the code
has an upper-case `H`. Under a lower-case `h` it is static and the script publishes zero, as
FR-005 asks. The package's own `--mvpl-header-h` is always the header's height, so it cannot
replace `--mvp-header-height`.

#### 11. "The right sidebar's button without script"

Adopted in a form the prototype does not have. The header is drawn before the
`app.secondary_sidebar` block, and a Django template cannot know a later block's content while it
draws an earlier one. The right toggle is drawn with `hidden`. The layout's script, which runs as
the layout mounts and before first paint, shows it only where a right sidebar exists. Without
script, no page draws a visible control for the right sidebar, and a page that has one shows the
sidebar in the state the server resolved (FR-024). FR-013 and FR-019 hold (decision 17).

#### 12. "The drawer's width"

Adopted in part. `--mvp-sidebar-width` goes. The drawer's width is the package's
`min(var(--mvpl-drawer-w, 20rem), 100% - 3.5rem)`, the same value as before, and the docked width
is `layout.sidebar.width`, `16.25rem`. Not adopted: "its touch sizing … go". `--mvp-sidebar-text`
and `--mvp-sidebar-target` are still read by the menu's 44px touch targets and stay.

#### 13. "The default toolbar"

The header uses `mvp.actions.language-switcher`, the dropdown, as the prototype's header does. It
sits in a row of square buttons beside the theme control, and the modal form is the sidebar
footer's, which no longer carries the language control. Both forms guard against a project without
translations in the same way (decision 23).

#### 14. "Tests that name the old shell"

Adopted. Every test and test template that names the old shell is listed below under "Tests that
name the old shell", each moved to the new shell or removed with what it tests.

#### 15. "The right sidebar on a demo page"

Adopted. No demo page gets a right sidebar. Its tests use the test template
`demo/templates/tests/secondary_sidebar.html`.

### What already exists

The order searched for each new piece: django-mvp itself, django-mvp-layout, flex_menu,
daisy-cotton, then new code.

| New piece | Search stopped at | Found |
|---|---|---|
| The shell's frame, areas and stacking | django-mvp-layout | `c-layout`, `c-layout.header`, `c-layout.footer`, `c-layout.page`, `c-layout.sidebar` |
| Sidebar toggles in header, brand row and dock | django-mvp-layout | `c-layout.toggle`, and `data-mvpl-toggle` with `data-mvpl-layout` for a control outside the layout |
| Showing the header's brand while the sidebar is closed | django-mvp-layout | `data-mvpl-when="left-closed"` |
| Remembering each sidebar's state | django-mvp-layout | `persist` and the `mvpl-<persist>` cookie, read by `Sidebar.settle` |
| Parsing the layout code | django-mvp-layout | `mvp_layout.view.LayoutView.parse` |
| The sidebar option values | django-mvp-layout | `Sidebar.choose`, `COLLAPSES`, `BEHAVIORS`, `BREAKPOINTS` |
| Hiding labels in the rail | django-mvp-layout | `.mvpl-rail-hide`, `.mvpl-rail-only` |
| The header's height | django-mvp | `assets/js/header_height.js`, unchanged |
| The system check's shape | django-mvp | the `*_messages` and `check_*` pairs in `mvp/checks.py`, registered in `mvp/apps.py` |
| Breakpoint widths for the page's side panel | django-mvp | `BREAKPOINT_WIDTHS` in `mvp/layout.py`, moved to `mvp/templatetags/mvp.py` |
| The brand mark | new code | `cotton/mvp/brand/mark.html`, ported from the prototype |
| Local navigation's renderer | flex_menu | `BaseRenderer`, `render_menu` with a registered renderer name. The renderer itself is new: `LocalNavigationRenderer` |
| Local navigation's tabs | daisy-cotton | daisyUI's `tabs tabs-border` classes, drawn by the ported templates |
| The account button | django-mvp | `cotton/mvp/user/sidebar_menu.html`, changed as the prototype has it |
| The dock's toggle button | django-mvp | `cotton/mvp/dock/item.html`, whose `toggle` becomes a flag |
| The theme and language controls in the header | django-mvp | `mvp.actions.theme-controller`, `mvp.actions.language-switcher` |
| The rail's tooltips and fly-outs | django-mvp | `assets/js/rail.js`, its scroll target changed |
| A flag for labels inside a group | django-mvp | `SidebarRenderer.get_context_data` in `mvp/renderers.py`, which gains it |

### Other questions settled

- **Which page-level variables `mvp/base.html` reads.** None it documents (FR-003). The
  `breakpoint` and `collapse` context variables that `main` reads go, and the changelog lists them
  (decision 22).
- **The region blocks and the layout's areas.** `app.header`, `app.sidebar` and `app.footer` hold
  their area inside the block, as the prototype has them, so a page that empties one has no such
  area. `app.main` sits inside `<c-layout.page>`, so the account pages, which fill `app.main` with
  `<c-app.main>`, and any project that does the same keep the page area (decision 20).
- **The brand's name.** `layout.sidebar.title` now falls back to `site_name`, then the current
  site's name, where `main` fell back to nothing. The changelog lists it.
- **The local renderer's registration.** `FLEX_MENUS["renderers"]["local"]`, like the package's
  other renderers. flex_menu's `get_renderer` names the missing setting when it is absent. The
  shell calls `{% render_menu local_menu renderer="local" pk=object.pk %}`.
- **The system check's ids.** `mvp.E001` to `mvp.E009` and `mvp.W001` to `mvp.W006` are in use.
  The code check is `mvp.E010` and the sidebar options check `mvp.E011`.
- **Built artifacts.** `mvp/static/css/django-mvp.css` and `mvp/static/js/django-mvp.js` are
  committed. Each task that changes `mvp/tailwind/base.css` or `assets/js/` rebuilds them with
  `invoke build-stylesheet` and `npm run build:js` (constitution Article XV).

### Tests that name the old shell

Browser tests follow the repo's pytest-playwright convention: a test that reaches the `page` or
`browser` fixture is marked `e2e` by `tests/conftest.py` and skips without a browser through
`requires_browser`.

#### Removed with what they test

- `tests/test_components/test_layout_store.py`
- `tests/test_components/test_sidebar_persisted_state.py`
- `tests/test_components/test_nested_drawers_e2e.py`
- `tests/test_layout.py`: `TestLayoutConfigBreakpoint` and `TestLayoutConfigAsDict`
- `tests/test_components/test_layout_config.py`: `TestBreakpointTags`, `TestTagsReadLayoutConfig`,
  `TestComponentOverrides`, `TestHeaderStickiness`, `TestLayoutConfigPayload`, and the cases of
  `TestShellRendersConfig` that read `breakpoint` or `never`. The `breakpoint_px` cases move to
  `tests/test_templatetags.py`
- `tests/test_components/test_app_header.py`: `TestTheSiteNameBesideTheIcon`, and its entry in
  `SLOW_TESTS`
- `tests/test_components/test_class_attribute_merge.py`: `test_layout_sidebar_merges_caller_class`
- `tests/test_renderers.py`: the `never` breakpoint case
- `tests/test_components/test_header_height_e2e.py`: the `sticky=False` case
- `tests/test_components/test_responsive_visibility.py`: the `never`, stored-state and no-script
  cases of the drawer
- `tests/test_components/test_sidebar_boost.py`: `TestBoostedNavigationClosesTheDrawer`
- `demo/templates/tests/app_breakpoint_bogus.html`, `app_breakpoint_never.html`,
  `app_breakpoint_override.html`, `drawer_in_page.html`, `drawer_around_shell.html` and
  `header_static_override.html`

#### Moved to the new shell

- `tests/settings.py`: the theme and language controls move from `navbar.end` to `navbar.actions`
- `tests/test_components/test_layout_config.py`: `TestNavbarWidgetNames`, `TestSidebarTitle`,
  `TestAnnouncementBlock`, `TestDrawerRendersLayoutAttributes` (the wrapper's attributes) and
  `TestSidebarHtmxBoost` (`aside.mvpl-sidebar`)
- `demo/templates/tests/sidebar_icons_override.html`, `sidebar_title_override.html` and
  `sidebar_boost_override.html`: rewritten for `layout_view` and the new sidebar
- `tests/test_layout.py`: `TestPrintingAPage` moves off `/layout/store/` to another shell page
- `tests/test_components/test_responsive_visibility.py`: the header toggle is
  `button[data-mvpl-toggle]`
- `tests/test_components/test_app_header.py`: `TestTheSidebarToggleOnMobile` and
  `TestTheHeaderLeadingEdge` (the brand mark)
- `tests/test_components/test_sidebar_footer.py`: the account and log-in buttons only.
  `TestSidebarFooterThemeControlIsCompact` moves to the header's actions
- `tests/test_templates.py`: `TestShellSidebarBlocks`, `TestShellNavbarBlocks`,
  `TestShellBreadcrumbsBlock` and `TestRegionSlotsIgnoreThePageContext`
- `tests/test_components/test_app_sidebar.py`: `TestSidebarUnderContextIsolation`
- `tests/test_components/test_dock_item.py`, and `tests/test_renderers.py`'s
  `TestMobileFooterNavRenderer` and `TestMobileDockSidebarToggle`
- `tests/test_components/test_sidebar_user_menu.py`: the rail case and the long user name
- `tests/test_components/test_app_sidebar_e2e.py`: the `icon_rail` fixture sets the cookie
  `mvpl-mvp-sidebar` in place of local storage
- `tests/test_components/test_surfaces_e2e.py`: `TestTheRail`
- `tests/test_components/test_header_height_e2e.py`: `PAGE` moves off `/layout/store/`
- `tests/test_full_page_fill_e2e.py`: `ORDINARY_PAGE` and its measurement of `.drawer-content`
- `tests/test_table_layout_e2e.py`: its docstring
- `tests/test_demo/test_full_page_footer.py`: moves off `/layout/store/`
- `tests/test_views/test_account.py`: drops the `never` parameter
- `tests/test_components/test_theme_cycle.py` and `test_theme_controller.py`: prose and messages
  that place the theme control in the sidebar footer
- `demo/templates/tests/responsive_visibility_regions.html` and `app_shell_override.html`

Tests whose selectors name `aside.mvp-sidebar` keep working: the class stays on the layout's
`aside`.

### Documentation, changelog and decisions record

- `docs/layout.md` is rewritten around the layout code: the code, both sidebars' settings, the
  toolbar lists, the right sidebar, local navigation, the brand mark, the header's height, full
  page, per-page codes, responsive visibility, and the template blocks. Its sections on reading
  the resolved layout in Python and on the layout store go.
- `docs/configuration.md`: `layout.view`, `layout.sidebar`, `layout.secondary_sidebar` and
  `layout.navbar`.
- `docs/components.md` (lines 31, 204 and 205), `docs/navigation.md` (the dock's toggle and the
  renderers), `docs/getting-started.md` (`FLEX_MENUS` renderers), `docs/styling.md` (the
  `is-drawer` variants), `docs/troubleshooting.md`, `docs/utility-classes.md`, `README.md` (line
  259) and `skills/django-mvp/SKILL.md` (lines 26 and 34) stop naming the old shell.
- `CHANGELOG.md`, under `## [Unreleased]`, lists each removed setting, component, template, tag,
  context variable and class as a "**Breaking:**" item with its replacement.
- A new ADR, 0048, "The shell is a django-mvp-layout layout arranged by a layout code". ADR 0022
  (the layout store) is marked superseded by it, ADR 0021 (responsive visibility) partly
  superseded, and ADR 0023 (the sidebar footer) amended: the theme and language controls move to
  the header.

### The demo

- `demo/settings.py`: `navbar.end` holds the search, `navbar.actions` the theme and language
  controls, `mobile.site_name` goes, and `FLEX_MENUS["renderers"]` gains
  `"local": "mvp.renderers.LocalNavigationRenderer"`.
- `demo/menus.py`: `ProductMenu` (Overview, Order lines, Edit), ported.
- `demo/views.py`: `local_menu = "ProductMenu"` on the product detail, update and order-lines
  views. `LayoutStoreDemoView` goes with its URL and template.
- `demo/templates/cotton/app/dock.html`: `toggle` no longer names `mvp-app-toggle`.
- `demo/templates/demo/layout/sidebar.html`: its code sample stops naming the checkbox.
- The demo's other layout pages are rewritten by issue 752.

## The layout state store and static responsive visibility

Three questions had to be answered before the plan could commit to an approach. Each is recorded
with what was checked, not what was assumed.

### Question 1 — When does a store's `init()` run, relative to the DOM walk?

**Why it matters.** The whole first-paint argument rests on the store reading the drawer checkbox
*before* any binding on that checkbox is evaluated. If the order were the other way round, the
binding would push the store's uninitialised value onto a checkbox the pre-paint script had
already set correctly, and the sidebar would animate on every load — issue #178, reintroduced.

**Checked**: `node_modules/alpinejs/dist/module.esm.js`, the version the bundle is built from
(3.16.1).

**Finding**: `Alpine.store(name, value)` calls `value.init()` synchronously at registration, the
moment the store is defined. `Alpine.start()` is a separate, later call, and the DOM walk that
evaluates directives happens inside it, after the `alpine:init` dispatch.

Registering the store in the bundle's entry module, before the existing `Alpine.start()` call,
therefore guarantees the ordering the plan needs. The bundle is deferred, so the document is fully
parsed by the time any of this runs and the checkbox is present to be read.

**Consequence for the plan**: the store reads the checkbox. It does not re-derive the state from
storage, and there is no third copy of the rule.

### Question 2 — Does the persist plugin work on a store?

**Why it matters.** The sidebar's remembered desktop state is currently held by the persist plugin
in local component state. Moving it to the store must not mean hand-rolling `localStorage` access,
which would be a second implementation of something already bundled.

**Checked**: the same file. `Alpine.store()` has two branches for interceptors — one for a value
that is itself an interceptor, and a call to `initInterceptors` for a plain object, which walks it
and initialises any interceptor found on a property.

**Finding**: both the whole-store and the single-property forms are supported. A store may hold a
persisted property alongside ordinary ones. Two details decide where the code goes:

- The property's key and initial value are needed when the store object is constructed, before
  `init()` runs. The bundle is deferred, so the document is parsed and the markup can be read at
  that point — the key and the resolved value can come from the drawer's own attributes rather
  than being written down a second time in script.
- `Alpine.$persist` is defined by the persist plugin, on the plugin call. The store must therefore
  be registered after `Alpine.plugin(persist)`, not merely before `Alpine.start()`.

**Consequence for the plan**: the remembered desktop state stays a persisted property, now on the
store, keyed and seeded from markup. The storage key does not change, so an upgrading project
keeps whatever its users had.

### Question 3 — Where can the stylesheet's rules find the configured breakpoint?

**Why it matters.** The rules have to be static, so the value they select on must be in the markup.
FR-017 adds that a project overriding the base template must not silently lose them.

**Checked**: the template chain from `mvp/base.html` down, and every call site of the three tags
being removed.

**Finding**: all four governed regions are descendants of the element the drawer component renders.
The header, the page content and the Account Center's layout all sit inside the drawer's content
pane, and the navbar's toggle and site icon sit inside the header. That element is rendered by a
component, and it already receives the resolved breakpoint, with per-page overrides applied.

It is also the element the existing drawer-state selectors key on, which is what lets one rule
express "hidden at this width only while the drawer is open" without a second attribute host.

**But the collapse mode does not reach it today.** `mvp/templates/mvp/base.html` resolves both
values and passes only the breakpoint to `<c-app>`; the collapse mode goes to the sidebar and the
header instead. `mvp/templates/cotton/app/index.html` declares no `collapse` variable and cannot
forward what it never received. The stylesheet rule for the sidebar's duplicated controls needs
both values on one element, so the value has to be threaded through two components that do not
currently carry it.

**Consequence for the plan**: the attributes go on the drawer element, and threading the collapse
mode through `<c-app>` is part of the work rather than something already in place. A project that
replaces `base.html` still renders `<c-app>`, and therefore still gets both attributes.

### What was not researched, and why

The visibility substitution's correctness is not a research question — it is a test question. The
current behaviour is fully determined by three small functions and their four call sites, all read
in full. Rather than reason about equivalence, the plan writes the tests against the current
package first and requires them to pass before anything is removed.
