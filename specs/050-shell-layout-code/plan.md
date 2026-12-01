# Implementation Plan: Arrange the application shell with a layout code

**Branch**: `050-shell-layout-code` · **Spec**: [spec.md](spec.md) · **Research**: [research.md](research.md) ·
**Decisions**: [decisions.md](decisions.md)

## Summary

`mvp/base.html` draws the shell as one django-mvp-layout `<c-layout>`, arranged by
`MVP_CONFIG["layout"]["view"]` (default `lHh LpR lff`) or a page's `layout_view`. The left sidebar
is a `c-layout.sidebar` with `HbF` stacking, the right sidebar is filled by
`{% block app.secondary_sidebar %}`, and the header carries the layout's toggles, the brand mark
and two toolbar lists. A system check reads the code with the package's parser and the sidebar
options against the package's choices. The drawer shell, `mvp/layout.py`, the layout store and the
drawer's stylesheet rules are removed.

The look is ported from the prototype branch `prototype-layout`, file by file, as listed in
research.md under "Ported files". Nothing the prototype draws is redrawn.

## Technical context

- Python 3.12+, Django 5.2 and later, django-cotton, daisyUI 5 on Tailwind v4.
- django-mvp-layout 0.3.0 (`mvp_layout`), already a dependency (`>=0.3.0,<0.4`). Its stylesheet
  and script are already linked from `mvp/base.html`.
- flex_menu 0.4.6 for the menus and the new local navigation renderer.
- Committed artifacts: `invoke build-stylesheet` after any change to `mvp/tailwind/base.css` or to
  a template's classes, and `invoke build-js` after any change to `assets/js/`.
- Tests: `uv run pytest -m "not e2e and not slow"` for the fast suite. Browser tests are
  pytest-playwright modules named `*_e2e.py`, marked `e2e` by `tests/conftest.py`.

## Constitution check

| Article | Applies | How |
|---|---|---|
| I Testing | yes | Each task is test-first. Markup consumers depend on is asserted, styling is not |
| II Simplicity | yes | The package's components, parser and state are used as they are. No wrapper component, no resolver |
| III Anti-abstraction | yes | The check calls `LayoutView.parse` and `Sidebar.choose` directly |
| VI Documentation | yes | Each public name is documented in the task that introduces it. `docs/layout.md` is rewritten |
| VII Dependencies | yes | No new dependency |
| VIII i18n | yes | Every new label (`Open sidebar`, `Toggle sidebar`, `Page details`, `Account menu`) is translatable |
| X Cohesion | yes | The check lives in `mvp/checks.py`, `BREAKPOINT_WIDTHS` beside its only reader in `mvp/templatetags/mvp.py` |
| XI Components | yes | `c-app` and `c-mvp.layout.sidebar` are removed. `c-mvp.brand.mark` is new. `c-mvp.dock.item`'s `toggle` becomes a flag |
| XII Configuration-driven layout | yes | `layout_view` in the page's context, then `MVP_CONFIG`, then the package default |
| XIII Markup is a contract | yes | The toggles, the state attributes, the brand, the local navigation and the wrapper's attributes are asserted |
| XIV Browser tests are the exception | yes | Only django-mvp's own script behaviour gets browser tests. See "Testing approach" |
| XV Artifacts | yes | The stylesheet and the bundle are rebuilt in each task that changes their inputs |
| XVI Compatibility | yes | Breaking removals are listed in `CHANGELOG.md` with what replaces each |

## Testing approach

- **Rendered markup.** The shell's structure is asserted from the Django test client's HTML with
  the existing helpers: the `c-layout` root and its `data-mvpl-view`, each area's presence or
  absence, each sidebar's options as rendered attributes, the toggles and their `data-mvpl-when`,
  the wrapper's `data-mvp-breakpoint` and `data-mvp-collapse`, the brand mark, both toolbar lists,
  the right toggle's `hidden`, local navigation's `aria-current`, the dock's
  `data-mvpl-toggle="left" data-mvpl-layout="mvp-app"`, and `mvpl-rail-hide` on exactly the labels
  outside a group.
- **System checks.** `layout_messages` is tested as a pure function on values, as
  `tests/test_checks.py` does for the other checks, and `call_command("check")` raises
  `SystemCheckError` for a bad setting.
- **Server-drawn state.** The remembered state is asserted from HTML drawn with the cookie set on
  the test client (`mvpl-mvp-sidebar`, `mvpl-mvp-secondary-sidebar`), since the package reads it on
  the server.
- **No tests of django-mvp-layout's own behaviour.** Its parser, its sliding, its toggles' hiding,
  its persistence writes, its focus handling and its event are the package's, tested there. This
  feature asserts only that django-mvp's markup hands the package the right inputs.
- **Browser behaviour (US-3).** The repo's convention is pytest-playwright `*_e2e.py` modules, and
  they are kept only for django-mvp's own script and for layout that no rendered assertion can see:
  - `tests/test_components/test_surfaces_e2e.py` `TestTheRail` and
    `tests/test_components/test_app_sidebar_e2e.py`: `assets/js/rail.js` tooltips and fly-outs on
    the layout's rail, with the rail set by the `mvpl-mvp-sidebar` cookie
  - `tests/test_components/test_header_height_e2e.py`: `assets/js/header_height.js` under `H` and `h`
  - `tests/test_full_page_fill_e2e.py`: `<c-mvp.page fill>` in the layout's page area
  - `tests/test_renderers.py` `TestMobileDockSidebarToggle`: the dock, drawn outside the layout,
    opens the layout's left sidebar. `c-mvp.dock.item`'s button is the same markup, asserted from
    rendered HTML in `tests/test_components/test_dock_item.py`
  - the existing breadcrumb folding and boosted-swap browser tests, re-pointed at the new shell
  Everything else in US-3 (FR-010, FR-011, FR-014, FR-015, FR-024) is asserted from rendered
  markup, and the side-by-side comparison with the prototype (SC-005) is done at the browser pass,
  outside the suite.

## Files, by story

### US-1: the shell from settings

**`mvp/config.py`.** Port the prototype's `layout` keys:
- `"view": "lHh LpR lff"`
- `sidebar`: add `"behavior": "auto"` and `"width": "16.25rem"`, keep `breakpoint`, `collapse`,
  `title` (None) and `boost`, and drop `never` from the breakpoint comment
- `secondary_sidebar`: `breakpoint` `xl`, `behavior` `auto`, `collapse` `offcanvas`, `width`
  `18rem`, `label` `"Page details"` (translatable)
- `navbar`: `end` `[]`, `actions` `["mvp.actions.theme-controller", "mvp.actions.language-switcher"]`
- remove `navbar.sticky` and `navbar.mobile.site_name`. `navbar.mobile.sidebar_toggle` stays, read
  by the header's left toggle (decision 5)
The existing removed-setting warnings stay as they are. No alias is added (FR-009).

**`mvp/checks.py`, `mvp/apps.py`.** Add `layout_messages(layout)` and `check_layout`, registered in
`ready()`:
- `mvp.E010`: `LayoutView.parse(layout["view"])` raised `LayoutViewError`. The message names
  `MVP_CONFIG["layout"]["view"]` and carries the package's reason.
- `mvp.E011`: one error per refused `behavior`, `breakpoint` or `collapse` of `layout.sidebar` or
  `layout.secondary_sidebar`, found by `Sidebar.choose` against `BEHAVIORS`, `BREAKPOINTS` and
  `COLLAPSES`. The message names the setting's path and lists the package's choices. A
  `breakpoint` of `never` is refused like any other value.

**`mvp/layout.py`.** Removed. `BREAKPOINT_WIDTHS` moves into `mvp/templatetags/mvp.py`, where
`breakpoint_px` reads it for `cotton/mvp/page/side/index.html`. `SIDEBAR_BREAKPOINTS`,
`sidebar_has_breakpoint`, `sidebar_breakpoint_class` and `resolve_layout_config` are removed.
Nothing else imports them (checked with `grep -rn "mvp.layout\|LayoutConfig" mvp demo`).

**`mvp/templates/mvp/base.html`.** The prototype's `app` block, ported whole, with three
differences (research.md, "Ported files"):
- `{% firstof layout_view mvp_config.layout.view as layout_view %}`, and no `breakpoint` or
  `collapse` from the context
- `{% block app.main %}` sits inside `<c-layout.page>`
- the header's right toggle is drawn `hidden`
The wrapper `<div class="contents" data-mvp-breakpoint data-mvp-collapse>` is kept as the prototype
has it. `flex_menu` joins the `{% load %}` line. The head portal and the layout's links from pull
request 748 stay outside the block.

**`mvp/templates/cotton/app/header.html`, `navbar.html`.** Ported whole. `navbar.html` loses
`main`'s `mobile.site_name` hunk and draws:
- the left `c-layout.toggle when="closed"` and the brand link with `data-mvpl-when="left-closed"`
- `navbar.end` in `navbar-end`
- `navbar.actions` in `div.mvp-actions.mvp-header-actions`
- the right `c-layout.toggle` with `hidden`

**`mvp/templates/cotton/app/sidebar/index.html`, `header.html`, `footer.html`.** Ported whole. The
sidebar is `c-layout.sidebar side="left" view="HbF" persist="mvp-sidebar" label="Main navigation"`
and keeps the `mvp-sidebar` and `mvp-sidebar--icons` classes, `hx-boost` and `attrs`. The header
holds the brand row with the close toggle and the actions row. The footer holds the account
button or the log-in button.

**`mvp/templates/cotton/mvp/brand/mark.html`.** New, ported, with `mvpl-rail-hide` on the name.

**`mvp/templates/cotton/mvp/actions/login.html`.** The `size` prop (default `sm`) and the
`mvp-login` class.

**Removed:** `cotton/app/index.html`, `cotton/mvp/layout/sidebar/index.html`, `assets/js/layout.js`
and its import and registration in `assets/js/index.js` (the persist plugin stays for the table
toolbar), `demo/templates/demo/layout_store.html`, `LayoutStoreDemoView`, the `layout/store/` URL.

**`mvp/tailwind/base.css`.** The shell's part of the prototype's hunks (research.md lists them):
the re-keyed `is-drawer-*` variants, `.mvp-brand-name` in the heading font list, the rail's panel
rules, the action visibility and sizing rules, `.mvp-login`, the tray and the header's container
spacing, the panel's scrollbar gutter, `.mvp-secondary-sidebar > .mvpl-panel` padding, the print
rule, and the coarse-pointer breadcrumbs padding. Removed: the `.drawer[data-mvp-breakpoint…]`
toggle rules, `--mvp-sidebar-width`, and the `drawer-open` safelist line. Then
`invoke build-stylesheet`.

**Docs and records.** `docs/layout.md` rewritten for the code, both sidebars' settings, the
toolbar lists and the brand mark. `docs/configuration.md`, `docs/components.md`, `docs/styling.md`,
`docs/troubleshooting.md`, `docs/utility-classes.md`, `README.md` and
`skills/django-mvp/SKILL.md` stop naming the drawer. `CHANGELOG.md` gains the breaking entries.
`docs/adr/0048-the-shell-is-a-layout-arranged-by-a-layout-code.md` is new, and ADRs 0021, 0022 and
0023 get their status lines.

**Demo.** `demo/settings.py`: `end`, `actions`, no `mobile.site_name`. `demo/templates/demo/layout/sidebar.html`:
the code sample stops naming the checkbox.

### US-2: one page's part of the shell

**`layout_view`.** Read by `mvp/base.html` (above). Tested with a view that sets it and with the
test template `demo/templates/tests/layout_view_override.html`.

**The right sidebar.** `{% block app.secondary_sidebar %}` inside
`c-layout.sidebar side="right" persist="mvp-secondary-sidebar" class="mvp-secondary-sidebar"`,
reading `layout.secondary_sidebar`. Tested with the new test template
`demo/templates/tests/secondary_sidebar.html`.

**Local navigation.**
- `mvp/renderers.py`: `LocalNavigationRenderer(BaseRenderer)`, ported.
- `mvp/templates/menus/local/container.html`, `item.html`: new, ported.
- `mvp/templates/cotton/app/header.html`: the tray, ported in US-1, draws
  `{% render_menu local_menu renderer="local" pk=object.pk %}` from `mvp/base.html`.
- `demo/settings.py`: `FLEX_MENUS["renderers"]["local"]`. `tests/settings.py` the same.
- `demo/menus.py`: `ProductMenu`. `demo/views.py`: `local_menu` on the three product views.
- `docs/navigation.md` and `docs/getting-started.md`: the renderer and its registration.

**Region blocks.** `mvp/templates/mvp/account/base.html` keeps its `app.main` override, which now
sits in the page area. `table_view.html` and `demo/full_page_map.html` keep emptying `app.footer`,
which now removes the footer area.

**Full page and the dock's room.** `mvp/tailwind/base.css`: the prototype's page-fill rules keyed
`[data-mvp-breakpoint]:has(.mvp-page-fill) > .mvpl > .mvpl-grid…`, and `main`'s dock padding rules
re-keyed from `.drawer-content` to the layout's page area. Then `invoke build-stylesheet`.

**Docs.** `docs/layout.md`: `layout_view`, the right sidebar, local navigation, the region blocks
and which hold their area, the layout's state attributes and `mvpl:change`, full page.

### US-3: a user in the shell

**Remembered state.** No new code: the two `persist` names drawn in US-1 and US-2. Tested from
HTML drawn with each cookie. `tests/test_components/test_sidebar_persisted_state.py` and
`test_layout_store.py` are removed.

**Rail labels (FR-012).**
- `mvp/renderers.py`: `SidebarRenderer.get_context_data` adds `in_group`, true when any ancestor
  is a collapsible group.
- `mvp/templates/menus/sidebar/item.html`, `parent.html`: `mvpl-rail-hide` on the label, the badge
  and the section title where `in_group` is false. `item.html` passes `aria-label="{{ label }}"` to
  daisy-cotton's `menu.item`, and `parent.html` sets `aria-label` directly on the group's
  `<summary>`, since the submenu takes no such prop, so every item keeps its name in the rail. Each
  keeps its tooltip.
- `mvp/templates/cotton/app/sidebar/back.html`: `mvpl-rail-hide` on the mounted app's back label.
- `mvp/templates/cotton/mvp/user/sidebar_menu.html` (ported whole) and
  `cotton/mvp/user/display/compact.html`: `mvpl-rail-hide` in place of `mvp-rail-hide`.
- `mvp/tailwind/base.css`: the `mvp-rail-hide`, `mvp-rail-only` and `mvp-sidebar--icons` label
  rules go, with their fly-out and dropdown restore rules.
- `assets/js/rail.js`: the scroll target `${RAIL} > .mvpl-panel`, ported in US-1 with the drawer's
  removal (it breaks the rail's browser tests). Then `invoke build-stylesheet`.

**The dock (FR-023).**
- `mvp/templates/cotton/mvp/dock/item.html`: `toggle` becomes a flag. Any value draws
  `<button type="button" data-mvpl-toggle="left" data-mvpl-layout="mvp-app" aria-expanded="false">`
  with the icon and label.
- `mvp/templates/menus/dock/item.html`: ported, its toggle branch calling `c-mvp.dock.item toggle`.
- `mvp/menus.py`: the sidebar item's `"toggle": True`.
- `mvp/renderers.py`: `MobileFooterNavRenderer`'s docstring.
- `demo/templates/cotton/app/dock.html`: `toggle`, no checkbox id.
- `docs/navigation.md`: the dock's toggle.

**Without script (FR-024) and responsive visibility.** `mvp/tailwind/base.css`: `mvp-desktop-only`,
`mvp-mobile-only` and `mvp-dock-only` stay keyed to the wrapper's `data-mvp-breakpoint`. Tests
assert each sidebar's server-resolved `data-mvpl-state`, that the actions are drawn in both rows
with the sidebar's row hidden until the script sets `data-mvpl-mode`, and that every menu entry is
a link.

## Risks

- **A project override of the `app` block** loses the wrapper and its `data-mvp-breakpoint`, and
  with it the responsive classes. The docs say to keep the wrapper (decision 16).
- **Rail labels inside a group** must stay visible in the fly-out. The `in_group` flag is the only
  thing standing between the package's layered `!important` and an empty fly-out, so it is tested
  on a nested menu.
- **The test suite's size.** About thirty test modules name the old shell. Each task updates the
  ones its change breaks so the tree stays green.

## ADR

`docs/adr/0048-the-shell-is-a-layout-arranged-by-a-layout-code.md`: why the shell moved to
django-mvp-layout, what the package now owns (stacking, sliding, state, persistence), what
django-mvp keeps (the menu, the rail's tooltips, the header's height, responsive visibility), and
why `data-mvp-breakpoint` sits on a wrapper in the base template.
