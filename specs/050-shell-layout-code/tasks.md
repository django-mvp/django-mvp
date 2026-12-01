# Tasks — 050 Arrange the application shell with a layout code

**Branch**: `050-shell-layout-code` · **Plan**: [plan.md](plan.md) · **Research**: [research.md](research.md) ·
**Spec**: [spec.md](spec.md) · **Decisions**: [decisions.md](decisions.md)

Every task follows Article I's test-first cycle: write or rewrite the failing test, make it pass,
leave the tree green and commit. A task that breaks an existing test updates or removes that test
in the same task, as research.md's "Tests that name the old shell" lists. A task that changes
`mvp/tailwind/base.css` or a template's classes rebuilds the stylesheet with
`invoke build-stylesheet`, and a task that changes `assets/js/` rebuilds the bundle with
`invoke build-js`. Documentation for a public name lands in the task that introduces it.

"Ported whole" means the prototype branch's file is copied as it stands, less the hunks the task
names as dropped, each with the decision that drops it.

No foundational phase is needed: US-1 builds the shell the other two stories work in.

## Checklist

- [ ] T001 [US1] Settings: the layout code, both sidebars' options, the two toolbar lists
- [ ] T002 [US1] System check on the code and the sidebar options (`mvp.E010`, `mvp.E011`)
- [ ] T003 [US1] `mvp/base.html` on `c-layout`, the left sidebar, the old shell removed
- [ ] T004 [US1] Remove `mvp/layout.py` and the drawer's template tags
- [ ] T005 [US1] The header: toggles, brand mark, `navbar.end` and `navbar.actions`
- [ ] T006 [US1] The sidebar's brand row and actions row
- [ ] T007 [US1] The layout store and its demo page removed
- [ ] T008 [US1] The shell's styles ported, the drawer's rules removed
- [ ] T009 [US1] Docs, changelog and ADRs for the shell and its settings
- [ ] T010 [US2] `layout_view` per page
- [ ] T011 [US2] The right sidebar and its header button
- [ ] T012 [US2] Local navigation
- [ ] T013 [US2] Region blocks and the layout's areas
- [ ] T014 [US2] Full page, the dock's room, and the layout's state attributes
- [ ] T015 [US2] Breadcrumbs in the header's box
- [ ] T016 [US3] Each sidebar remembered from the first paint
- [ ] T017 [US3] The sidebar's footer: account button or log in
- [ ] T018 [US3] Rail labels by the layout's rail classes
- [ ] T019 [US3] The header's toggle and brand give way to the open sidebar
- [ ] T020 [US1] Dock items open the left sidebar
- [ ] T021 [US3] Without script, and responsive visibility

## Order

T001 → T002 → T003 → T004 → T005 → T006 → T007 → T008 → T009 → T020 → T010 → T011 → T012 → T013
→ T014 → T015 → T016 → T017 → T018 → T019 → T021.

## Dispatch groups

| Story | Group | Tasks | Concern |
|---|---|---|---|
| US-1 | Group 1 | T001–T002 | The settings and the system check that reads them |
| US-1 | Group 2 | T003–T009, T020 | The old shell replaced by the layout, with every test and style that named it |
| US-2 | Group 1 | T010–T015 | One page's part of the shell |
| US-3 | Group 1 | T016–T019, T021 | A user moving around the shell |

US-1 Group 2 is one dispatch because removing the drawer breaks tests and styles across the shell,
and the tree is green only once all of them are repaired. Every repair the drawer's removal forces
is in this group, so US-2 and US-3 start from a green tree.

---

## Phase 1 — User Story 1: A developer arranges and configures the shell from settings (P1)

Delivers FR-001, FR-002, FR-004, FR-005, FR-006, FR-007, FR-008, FR-009, FR-016, FR-017, FR-018,
FR-023, FR-027, FR-028, and SC-001, SC-002, SC-006, SC-007.

### Group 1

#### T001 — Settings: the layout code, both sidebars' options, the two toolbar lists

**Files**: `mvp/config.py`, `tests/test_config.py`, `tests/settings.py`, `demo/settings.py`

**Ported from the prototype**: the `layout` keys of `mvp/config.py`. Dropped hunk: the prototype's
`navbar.actions` default of the theme control alone becomes the theme and language controls
(FR-018, decision 23).

Only the additive keys land here, so every template that still reads the `navbar` settings keeps
working until T005 changes it. Tests first in `tests/test_config.py`: the defaults are `view`
`lHh LpR lff`, `sidebar.behavior` `auto`, `sidebar.width` `16.25rem`, and the `secondary_sidebar`
block (`xl`, `auto`, `offcanvas`, `18rem`, `Page details`). The `navbar` defaults, and the
`navbar` hunks of `tests/settings.py` and `demo/settings.py`, are changed in T005.

#### T002 — System check on the code and the sidebar options

**Files**: `mvp/checks.py`, `mvp/apps.py`, `tests/test_checks.py`

Tests first in `tests/test_checks.py`, a class per message pair as the module does:
`layout_messages` returns nothing for the defaults and for each code the package accepts, an
`mvp.E010` naming `MVP_CONFIG["layout"]["view"]` for a code `LayoutView.parse` refuses, and an
`mvp.E011` naming the setting's path for each refused `behavior`, `breakpoint` (including `never`)
or `collapse` of either sidebar. One test runs `call_command("check")` with a bad code set by
`monkeypatch.setitem(MVP_CONFIG["layout"], "view", …)`, as `tests/test_checks.py` already sets
configuration (`override_settings` does not reach the merged configuration the check reads), and
expects `SystemCheckError`. Then `check_layout`, registered in `ready()`,
calling `LayoutView.parse` and `Sidebar.choose` with the package's tuples, no copy of either
(FR-004, SC-002).

### Group 2

#### T003 — `mvp/base.html` on `c-layout`, the left sidebar, the old shell removed

**Files**: `mvp/templates/mvp/base.html`, `mvp/templates/cotton/app/sidebar/index.html`,
`mvp/templates/cotton/app/index.html` (removed), `mvp/templates/cotton/mvp/layout/sidebar/index.html`
(removed), `tests/test_components/test_layout_config.py`, `tests/test_templates.py`,
`tests/test_components/test_app_sidebar.py`, `tests/test_components/test_class_attribute_merge.py`,
`tests/test_components/test_sidebar_boost.py`, `tests/test_views/test_account.py`,
`demo/templates/tests/` (the drawer test templates listed in research.md)

**Ported whole**: the `app` block of `mvp/base.html` and `cotton/app/sidebar/index.html`. Dropped
hunks in `base.html`:
- `app.main` moves inside `<c-layout.page>` (decision 20)
- the right toggle is drawn `hidden` (decision 17), finished in T011
- `breakpoint` and `collapse` are not read from the context (decision 22)

Tests first, from rendered HTML: the shell is one `.mvpl` root with `id="mvp-app"` and the
configured code as its view (FR-001), the default code draws the left sidebar full height with
`H`, `L` and `R` upper case (FR-002), the left `aside.mvpl-sidebar.mvp-sidebar` carries each
`layout.sidebar` option (`collapse`, `breakpoint`, `behavior`, `width`, FR-006), the wrapper
carries `data-mvp-breakpoint` (`never` under `overlay`, the breakpoint otherwise) and
`data-mvp-collapse` (decision 16), and under `collapse: "none"` the sidebar is drawn open with a
`mvpl-mvp-sidebar=closed` cookie (FR-008). No page draws `<c-app>`, a `.drawer` or
`mvp-app-layout-config` (FR-027). The `mvp-app-toggle` checkbox's last users go in T005, T006
and T020. Rewrite `TestDrawerRendersLayoutAttributes`,
`TestSidebarHtmxBoost`, `TestShellSidebarBlocks`, `TestRegionSlotsIgnoreThePageContext`,
`TestSidebarUnderContextIsolation` and the override test templates. Remove the rest research.md
lists for this change, including `test_layout_sidebar_merges_caller_class`,
`TestBoostedNavigationClosesTheDrawer` and the `never` parameter in `test_account.py`.

The browser tests the drawer's removal breaks are repaired in this group, not in a later story:
- remove `tests/test_components/test_nested_drawers_e2e.py` and
  `tests/test_components/test_sidebar_persisted_state.py`, and the drawer, stored-state and
  `never` cases of `tests/test_components/test_responsive_visibility.py`
- move the `icon_rail` fixture from local storage to the `mvpl-mvp-sidebar` cookie, port
  `assets/js/rail.js`'s scroll target from the prototype, and point `TestTheRail`'s setup at the new
  sidebar (`invoke build-js`)
- the full-page and dock repairs are in T008, the dock's toggle in T020

#### T004 — Remove `mvp/layout.py` and the drawer's template tags

**Files**: `mvp/layout.py` (removed), `mvp/templatetags/mvp.py`, `tests/test_layout.py`,
`tests/test_templatetags.py`, `tests/test_components/test_layout_config.py`

Tests first: the `breakpoint_px` cases move to `tests/test_templatetags.py`, reading
`BREAKPOINT_WIDTHS` from `mvp/templatetags/mvp.py`. Remove `TestLayoutConfigBreakpoint`,
`TestLayoutConfigAsDict`, `TestBreakpointTags` and `TestTagsReadLayoutConfig`. Then remove
`mvp/layout.py`, `SIDEBAR_BREAKPOINTS`, `sidebar_has_breakpoint`, `sidebar_breakpoint_class` and
`resolve_layout_config`, and move `BREAKPOINT_WIDTHS` beside `breakpoint_px`. T003 has already
removed the drawer templates that called the tags (FR-027).

#### T005 — The header: toggles, brand mark, `navbar.end` and `navbar.actions`

**Files**: `mvp/templates/cotton/app/header.html`, `mvp/templates/cotton/app/navbar.html`,
`mvp/templates/cotton/mvp/brand/mark.html` (new), `mvp/config.py`, `tests/test_config.py`,
`tests/settings.py`, `demo/settings.py`, `tests/test_components/test_app_header.py`,
`tests/test_components/test_layout_config.py`, `tests/test_templates.py`,
`tests/test_components/test_theme_controller.py`, `tests/test_components/test_theme_cycle.py`

**Ported whole**: `header.html`, `navbar.html`, `brand/mark.html`. Dropped hunks:
- `navbar.html`'s right toggle carries `hidden` (decision 17)
- `brand/mark.html`'s name uses `mvpl-rail-hide` in place of `mvp-rail-hide` (decision 19)
- `main`'s `mobile.site_name` hunk in `navbar.html` is removed, not kept (FR-009)

The `navbar` settings change here, with the templates that read them. Tests first in
`tests/test_config.py`: `navbar.end` defaults to empty and `navbar.actions` to the theme and
language controls (the prototype's theme-only default is a dropped hunk, decision 23).
`navbar.sticky` and `navbar.mobile.site_name` are absent from the defaults,
`navbar.mobile.sidebar_toggle` stays (decision 5), and neither removed setting has an alias
(FR-009). `tests/settings.py` moves the theme and language controls from `navbar.end` to
`navbar.actions`. `demo/settings.py`: `end` `["mvp.actions.search"]`, `actions` the theme and
language controls, `mobile.site_name` removed.

Then tests first on the markup: the header holds `button[data-mvpl-toggle="left"][data-mvpl-when="closed"]` and the
brand link with `data-mvpl-when="left-closed"`. The brand mark draws the icon and
`layout.sidebar.title`, else `site_name`, else the site's name, and a project template at
`cotton/mvp/brand/mark.html` replaces it (FR-016). `navbar.end` components are drawn in
`.navbar-end` and the default draws no log-in button (FR-017). `navbar.actions` components are
drawn in `.mvp-header-actions` (FR-018). The header is not sticky by its own classes, and
`TestHeaderStickiness` and `TestTheSiteNameBesideTheIcon` (with its `SLOW_TESTS` entry) are
removed. Rewrite `TestNavbarWidgetNames`, `TestShellNavbarBlocks`, `TestTheSidebarToggleOnMobile`,
`TestTheHeaderLeadingEdge`, and the theme tests' prose that puts the theme control in the
sidebar's footer.

#### T006 — The sidebar's brand row and actions row

**Files**: `mvp/templates/cotton/app/sidebar/header.html`, `tests/test_components/test_app_sidebar.py`,
`tests/test_components/test_layout_config.py`

**Ported whole**: `sidebar/header.html`. No hunk dropped.

Tests first: the sidebar's header is a `.mvpl-header.mvp-sidebar-header` holding the brand mark and
`button.mvp-sidebar-toggle[data-mvpl-toggle="left"]`, then `.mvp-sidebar-actions` drawing the same
`navbar.actions` components as the header (FR-018) A project's override of `cotton/mvp/brand/mark.html` is drawn in the
header and in this row (FR-016). Rewrite `TestSidebarTitle` for the brand mark.

#### T007 — The layout store and its demo page removed

**Files**: `assets/js/layout.js` (removed), `assets/js/index.js`, `mvp/static/js/django-mvp.js`
(rebuilt), `demo/templates/demo/layout_store.html` (removed), `demo/views.py`, `demo/urls.py`,
`tests/test_components/test_layout_store.py` (removed), `tests/test_layout.py`,
`tests/test_demo/test_full_page_footer.py`, `tests/test_components/test_header_height_e2e.py`,
`tests/test_frontend_runtime.py`

Tests first: `/layout/store/` returns 404, and the bundle no longer registers a layout store
(`tests/test_frontend_runtime.py`, a test on the built file). Move `TestPrintingAPage`,
`test_full_page_footer.py` and `test_header_height_e2e.py`'s `PAGE` to another shell page, and
remove `test_header_height_e2e.py`'s `sticky=False` case: the lower-case `h` case replaces it, and
the remaining cases assert `--mvp-header-height` is the header's height under `H` and `0px` under
`h` (FR-005). Then remove the store, its import and registration in `index.js` (the persist plugin
stays), `LayoutStoreDemoView`, the URL and the template, and `invoke build-js` (FR-027).

#### T008 — The shell's styles ported, the drawer's rules removed

**Files**: `mvp/tailwind/base.css`, `mvp/static/css/django-mvp.css` (rebuilt),
`tests/test_components/test_responsive_safelist.py`, `tests/test_components/test_surfaces.py`,
`tests/test_full_page_fill_e2e.py`, `tests/test_table_layout_e2e.py`

**Ported**: the shell's hunks of the prototype's `base.css` (plan.md lists them). Dropped hunks:
- the rail's `> span`, `.badge` and `.menu-title` hide and restore rules (decision 19, done in T018)
- the box and sheet hunks, already on `main`

The prototype's page-fill hunk is ported here, and `main`'s dock padding rules are kept and
re-keyed to the new shell (decision 25), because both break when the drawer goes.

Tests first: the stylesheet source no longer holds the `drawer-open` safelist line or a
`.drawer[data-mvp-breakpoint` selector, and the `is-drawer-open` and `is-drawer-close` variants are
keyed to `.mvpl-sidebar` (assertions on `mvp/tailwind/base.css`, the way
`test_responsive_safelist.py` reads it). Then port, remove `--mvp-sidebar-width` (keeping
`--mvp-sidebar-text` and `--mvp-sidebar-target`, decision 24), and `invoke build-stylesheet`
(FR-022, FR-027, SC-006). `test_full_page_fill_e2e.py`'s `ORDINARY_PAGE` measures the layout's
page area in place of `.drawer-content`, and a `<c-mvp.page fill>` page fills it with the dock
shown and hidden (FR-025).

#### T009 — Docs, changelog and ADRs for the shell and its settings

**Files**: `docs/layout.md`, `docs/configuration.md`, `docs/components.md`, `docs/styling.md`,
`docs/troubleshooting.md`, `docs/utility-classes.md`, `README.md`, `CONTEXT.md`,
`skills/django-mvp/SKILL.md`, `CHANGELOG.md`, `docs/adr/0048-the-shell-is-a-layout-arranged-by-a-layout-code.md`
(new), `docs/adr/0021-*.md`, `docs/adr/0022-*.md`, `docs/adr/0023-*.md`,
`demo/templates/demo/layout/sidebar.html`

No test: documentation. `docs/layout.md` describes the layout code and its letters, both sidebars'
settings, the toolbar lists, the brand mark and its override, the wrapper and its attributes, and
the header's height, and drops the sections on `LayoutConfig` and the store.
`docs/configuration.md` lists `layout.view`, `layout.sidebar`, `layout.secondary_sidebar` and
`layout.navbar`. `CONTEXT.md` replaces `c-app` and the layout store with the layout and its code.
`CHANGELOG.md` lists, each as "**Breaking:**" with its replacement: `layout.navbar.sticky`,
`layout.navbar.mobile.site_name`, the `never` breakpoint, `c-app`, `c-mvp.layout.sidebar`, the
`mvp-app-toggle` checkbox, `mvp/layout.py` and `LayoutConfig`, the three template tags, the layout
store and its local storage key, the `breakpoint` and `collapse` context variables,
`--mvp-sidebar-width`, `mvp-rail-hide` and `mvp-rail-only`, and the brand title's new fallback.
ADR 0048 as plan.md describes, and the status lines of ADRs 0021, 0022 and 0023 (decision 30). The
demo's sidebar page stops naming the checkbox in its code sample (FR-028, SC-007).

#### T020 — Dock items open the left sidebar

**Files**: `mvp/templates/cotton/mvp/dock/item.html`, `mvp/templates/menus/dock/item.html`,
`mvp/menus.py`, `mvp/renderers.py` (docstring), `demo/templates/cotton/app/dock.html`,
`tests/test_components/test_dock_item.py`, `tests/test_renderers.py`, `tests/test_menus.py`,
`docs/navigation.md`

**Ported whole**: `menus/dock/item.html`. Dropped hunk: its toggle branch's inline `<button>` is
replaced by a call to `c-mvp.dock.item toggle` so the button is written once (decision 21).

Tests first: `<c-mvp.dock.item toggle>` and `toggle="mvp-app-toggle"` both draw
`button[data-mvpl-toggle="left"][data-mvpl-layout="mvp-app"]` with its label. The menu-driven
dock's sidebar item draws the same. `TestMobileDockSidebarToggle` opens the left sidebar from the
dock below the breakpoint (FR-023). No template in `mvp/` or `demo/` names `mvp-app-toggle` any
more (FR-027). Then the templates, `"toggle": True` in `mvp/menus.py`, the
docstring, the demo's dock and `docs/navigation.md`.

---

## Phase 2 — User Story 2: A developer shapes one page's part of the shell (P1)

Delivers FR-003, FR-013, FR-019, FR-020, FR-021, FR-022, FR-025, FR-026, and SC-003.

### Group 1

#### T010 — `layout_view` per page

**Files**: `mvp/templates/mvp/base.html`, `demo/templates/tests/layout_view_override.html` (new),
`demo/templates/tests/sidebar_icons_override.html`, `tests/test_templates.py`, `docs/layout.md`

Tests first: a page whose context sets `layout_view` is drawn by that code while every other page
keeps the project's (FR-003, SC-001). A page that sets the old `breakpoint` or `collapse` context
variables is drawn by the settings (decision 22). Document `layout_view` and its `{% with %}` form.

#### T011 — The right sidebar and its header button

**Files**: `mvp/templates/mvp/base.html`, `mvp/templates/cotton/app/navbar.html`,
`demo/templates/tests/secondary_sidebar.html` (new), `tests/test_templates.py`,
`tests/test_components/test_app_header.py`, `docs/layout.md`

Tests first, on the new test template and an ordinary page:
- a page that fills `app.secondary_sidebar` draws `aside.mvpl-sidebar.mvp-secondary-sidebar` on the
  right with each `layout.secondary_sidebar` option and `persist="mvp-secondary-sidebar"` (FR-007,
  FR-013)
- the header draws `button[data-mvpl-toggle="right"]` labelled by `secondary_sidebar.label`, drawn
  `hidden` for the layout's script to show (FR-019, decision 17)
- a page that leaves the block empty draws no right `aside`, and its right toggle stays `hidden`
  (FR-013)
- the page's side panel (`c-mvp.page.side`) draws as before (FR-013)
Document the right sidebar.

#### T012 — Local navigation

**Files**: `mvp/renderers.py`, `mvp/templates/menus/local/container.html` (new),
`mvp/templates/menus/local/item.html` (new), `mvp/templates/mvp/base.html`, `demo/menus.py`,
`demo/views.py`, `demo/settings.py`, `tests/settings.py`, `tests/test_renderers.py`,
`tests/test_demo/` (a test module for the product pages' local navigation),
`docs/navigation.md`, `docs/getting-started.md`, `docs/layout.md`

**Ported whole**: `LocalNavigationRenderer`, `container.html`, `item.html`, `ProductMenu`, and the
three `extra_context` lines in `demo/views.py`. No hunk dropped. The prototype's other changes to
`demo/views.py` and `demo/menus.py` belong to issue 752 and are not ported.

Tests first: a view whose context names `local_menu` draws `nav.mvp-local-nav` in the header's tray
with a `tabs` row, one link per entry and `aria-current="page"` and `tab-active` on the current one
(FR-020). A page without `local_menu` draws no tray. The renderer is registered as
`FLEX_MENUS["renderers"]["local"]` in both settings files. The demo's product detail page draws
Overview, Order lines and Edit. Document the renderer and its registration.

#### T013 — Region blocks and the layout's areas

**Files**: `mvp/templates/mvp/base.html`, `mvp/templates/mvp/account/base.html`,
`tests/test_templates.py`, `tests/test_views/test_account.py`, `docs/layout.md`

Tests first, one per block FR-021 names: filling it replaces its region outright. Emptying
`app.header`, `app.sidebar` or `app.footer` draws no such area, and filling `app.main` keeps the
page area (decision 20). The account pages draw inside `.mvpl-page`. Rewrite
`TestShellBreadcrumbsBlock` and the remaining block tests for the new markers. Document which
blocks hold their area.

#### T014 — Full page and the layout's state attributes

**Files**: `tests/test_templates.py`, `docs/layout.md`, `docs/styling.md`

The page-fill and dock styles land in T008. Tests first: a `<c-mvp.page fill>` page draws
`mvp-page-fill` inside `.mvpl-page` (FR-025), and rendered HTML asserts the left sidebar's panel
carries `HbF` (FR-022). The docs name `data-mvpl-state`, `data-mvpl-mode` and `mvpl:change` as the
way a project's markup follows the shell, and describe `<c-mvp.page fill>` in the new shell.

#### T015 — Breadcrumbs in the header's box

**Files**: `mvp/templates/cotton/app/navbar.html`, `tests/test_components/test_app_header.py`,
the breadcrumb browser tests that name `.drawer-content`

Tests first: the header's breadcrumbs sit in a box that shrinks with the header (`min-w-0`), every
step is drawn in the HTML, and the existing folding browser tests run in the new header (FR-026).
No new script: the trail's folding is `main`'s.

---

## Phase 3 — User Story 3: A user moves around the site in the shell (P1)

Delivers FR-010, FR-011, FR-012, FR-014, FR-015, FR-024, and SC-004, SC-005.

### Group 1

#### T016 — Each sidebar remembered from the first paint

**Files**: `tests/test_components/test_app_sidebar.py`

Tests first: with `mvpl-mvp-sidebar=closed` the left sidebar is drawn `data-mvpl-state="closed"`,
with `mvpl-mvp-secondary-sidebar=closed` only the right one is, and with neither both are drawn by
their defaults (FR-010, SC-004). The same holds for a boosted request (`HX-Request` header), so the
swapped body agrees with the screen. No
production change is expected: the `persist` names come from T003 and T011.

#### T017 — The sidebar's footer: account button or log in

**Files**: `mvp/templates/cotton/app/sidebar/footer.html`,
`mvp/templates/cotton/mvp/user/sidebar_menu.html`, `mvp/templates/cotton/mvp/actions/login.html`,
`tests/test_components/test_sidebar_footer.py`, `tests/test_components/test_sidebar_user_menu.py`,
`tests/test_components/test_app_header.py`

**Ported whole**: `sidebar/footer.html` and `user/sidebar_menu.html`, and `login.html`'s `size`
prop and `mvp-login` class. Dropped hunk: `sidebar_menu.html`'s `mvp-rail-hide` becomes
`mvpl-rail-hide` (decision 19).

Tests first: a signed-in visitor's footer holds only the account button, labelled "Account menu",
with avatar, name and email. A visitor's holds only the log-in button at size `md`. Neither holds
the theme or language control (FR-014). Move `TestSidebarFooterThemeControlIsCompact` to the
header's actions and the long user name case to the account button.

#### T018 — Rail labels by the layout's rail classes

**Files**: `mvp/renderers.py`, `mvp/templates/menus/sidebar/item.html`,
`mvp/templates/menus/sidebar/parent.html`, `mvp/templates/cotton/mvp/user/display/compact.html`,
`mvp/templates/cotton/app/sidebar/back.html`, `mvp/tailwind/base.css`,
`mvp/static/css/django-mvp.css` (rebuilt), `tests/test_renderers.py`,
`tests/test_components/test_sidebar_user_menu.py`, `tests/test_components/test_surfaces_e2e.py`,
`tests/test_components/test_app_sidebar_e2e.py`, `docs/layout.md`, `docs/utility-classes.md`

`rail.js`'s scroll target and the rail's test fixture moved in T003.

Tests first: in a sidebar with `collapse: "icons"`, each top-level item's label, badge and section
title carry `mvpl-rail-hide`, no label inside a collapsible group does, and the mounted app's back
link (`cotton/app/sidebar/back.html`) carries it on its label. The accessible name is asserted as an
attribute, not as label text: each top-level link carries `aria-label="{{ label }}"`, which
`menus/sidebar/item.html` passes to daisy-cotton's `menu.item`, and a group's `<summary>` carries
`aria-label` set directly on the element in `menus/sidebar/parent.html`, since daisy-cotton's
submenu takes no such prop. Each keeps its tooltip text (FR-012). No template in `mvp/` uses `mvp-rail-hide` or
`mvp-rail-only`. `TestTheRail` and the rail cases of `test_app_sidebar_e2e.py` show the rail's
tooltip and a group's fly-out with its labels. Then the
`in_group` flag in `SidebarRenderer.get_context_data`, the classes and names in the templates, the
label rules removed from `base.css`, and `invoke build-stylesheet`. Document the rail
classes in place of django-mvp's.

#### T019 — The header's toggle and brand give way to the open sidebar

**Files**: `tests/test_components/test_app_header.py`, `tests/test_components/test_app_sidebar.py`

Tests first, from rendered HTML: the header's left toggle carries `data-mvpl-when="closed"` and its
brand `data-mvpl-when="left-closed"`, the sidebar's brand row carries the only toggle that closes
it (FR-015), and the sidebar's panel holds its header, body and footer as the `HbF` areas with
`.mvpl-body` the only scrolling part (FR-011). No production change is expected: the markup comes
from T003, T005 and T006. The prototype's screens at 390 and 1280 pixels are compared side by side at
the browser pass (SC-005).

#### T021 — Without script, and responsive visibility

**Files**: `mvp/tailwind/base.css`, `mvp/static/css/django-mvp.css` (rebuilt),
`tests/test_components/test_responsive_visibility.py`,
`demo/templates/tests/responsive_visibility_regions.html`,
`demo/templates/tests/app_shell_override.html`, `tests/test_templates.py`

Tests first: every page is drawn with each sidebar's `data-mvpl-state` as the server resolved it,
every menu entry is a link, and the actions are drawn in both rows with the sidebar's row hidden
while no `data-mvpl-mode` is set (FR-024, FR-018). `mvp-desktop-only`, `mvp-mobile-only` and
`mvp-dock-only` stay keyed to the wrapper's `data-mvp-breakpoint`, and the header's toggle is found
as `button[data-mvpl-toggle]` (its drawer, stored-state and `never` cases went in T003). Rewrite the
override template so it keeps the wrapper (decision 16).

---

## Requirement trace

| FR | Tasks |
|---|---|
| FR-001 | T003 |
| FR-002 | T003 |
| FR-003 | T010 |
| FR-004 | T002 |
| FR-005 | T007 |
| FR-006 | T001, T003 |
| FR-007 | T001, T011 |
| FR-008 | T003 |
| FR-009 | T001, T005, T009 |
| FR-010 | T016 |
| FR-011 | T019 |
| FR-012 | T018 |
| FR-013 | T011 |
| FR-014 | T017 |
| FR-015 | T019 |
| FR-016 | T005 |
| FR-017 | T001, T005 |
| FR-018 | T001, T005, T006, T021 |
| FR-019 | T011 |
| FR-020 | T012 |
| FR-021 | T013 |
| FR-022 | T008, T014 |
| FR-023 | T020 |
| FR-024 | T021 |
| FR-025 | T008, T014 |
| FR-026 | T015 |
| FR-027 | T003, T004, T007, T008, T020 |
| FR-028 | T009, T010, T011, T012, T013, T014, T018, T020 |
