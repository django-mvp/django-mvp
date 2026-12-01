# Decisions: Arrange the application shell with a layout code

The reading of https://github.com/django-mvp/django-mvp/issues/751 was settled without a round of
questions, from the issue, `PROTOTYPE.md` on `prototype-layout` and the code on `main`. Each
assumption made in that reading is recorded here as a decision, with what was chosen and why it is
defensible.

## The reading

A developer arranges the whole application shell with one layout code from django-mvp-layout, and
draws one page with another. Both sidebars are configured from settings, a page gets a right
sidebar by filling one block, the header's toolbar is set in settings, and a view gives its record
local navigation under the breadcrumbs. A user's sidebars are drawn as they left them, and on a
phone the dock's Menu item opens the sidebar. The card, dialog and bottom sheet (issue 750) and the
demo pages (issue 752) are outside it. It serves G1 and G7.

## D1: Three stories

What a developer configures for the whole project, what a developer does on
   one page, and what a visitor does. The region blocks, the breadcrumbs block, local navigation
   and the right sidebar are all one thing a developer sets out to do (shape one page's shell), so
   they are scenarios of one story. The developer's stories and the visitor's are kept apart.

**ADR:** none, how the specification is divided, nothing in the code inherits it

## D2: A system check also reads the sidebars' options

The hand-over names a check on
   `layout.view`. django-mvp-layout raises `LayoutOptionError` when a sidebar is drawn with a value
   it refuses (read in `Sidebar.choose`, 0.3.0), so a project that kept `breakpoint: "never"` would
   fail on every page at render. The same check reads both sidebars' options against the package's
   own choices, never a copy of them. Cheap, and it turns the one break every upgrading project
   with `never` will meet into a message at startup.

**ADR:** none, a system check documented in docs/layout.md under the sidebars' settings

## D3: No warnings for removed settings

`main` warns about some removed keys
   (`_warn_on_removed_sidebar_footer_setting`). Sam ruled out aliases and deprecation shims for
   this change, so `layout.navbar.sticky` and `layout.navbar.mobile.site_name` are dropped silently
   and the changelog lists them. A refused value (`never`) is still reported by the check in
   decision 2, because it would otherwise break every page.

**ADR:** none, recorded in the changelog with each removed setting

## D4: `layout.navbar.mobile.site_name` goes

`main` added it in
   https://github.com/django-mvp/django-mvp/pull/725 after the prototype branched, off by default.
   Sam decided on 2026-11-27 that the name always shows beside the icon, and that a full logo comes
   from overriding the brand mark. The setting would switch off what he settled, so it is removed.

**ADR:** none, a removed setting listed in the changelog

## D5: `layout.navbar.mobile.sidebar_toggle` stays

The prototype keeps it and reads it, and a
   project with no dock still needs a way to open the sidebar on a phone.

**ADR:** none, an existing setting kept as it was

## D6: The default `layout.navbar.actions` holds the theme and the language controls

The prototype's
   package default has the theme control only, its demo adds the language. On `main` the sidebar's
   footer carries the language control, and Sam decided that footer holds only the account button
   and that theme and language are set from the header. With the theme control alone, a project
   with translations would lose its language control on upgrade. The language control draws
   nothing on a project without `LocaleMiddleware` or `set_language` (checked in
   `cotton/mvp/actions/language_switcher_modal.html`), so the default costs other projects nothing.

**ADR:** docs/adr/0048-the-shell-is-a-layout-arranged-by-a-layout-code.md

## D7: The right sidebar and the page's side panel both stay

The prototype left this for the
   rebuild. The side panel (specs/042) belongs to the page and sits inside it, with its own panel
   button and title. The right sidebar is a region of the shell beside the page. Replacing one with
   the other would rewrite a delivered feature that nobody asked to change.

**ADR:** none, both are documented in docs/layout.md and neither changes the other

## D8: The layout store is replaced by django-mvp-layout's published state

The prototype removes
   `assets/js/layout.js` and the `/layout/store/` page. What a project could do with the store
   (follow the sidebar's open state, whether it is a drawer) it now does with the state attributes
   and the `mvpl:change` event the layout package documents (`docs/developer/styling.md` and
   `docs/developer/scripting.md` in django-mvp-layout 0.3.0). A second store in django-mvp would
   mirror the package's own state, which is the duplication this rebuild removes.

**ADR:** docs/adr/0048-the-shell-is-a-layout-arranged-by-a-layout-code.md

## D9: Without script, sidebars stay as the server drew them

`specs/029-layout-state-store`
   FR-008 asked that the sidebar could be opened and closed with no JavaScript, which the drawer's
   checkbox allowed. django-mvp-layout's toggles are buttons driven by its script, and the package
   documents no fallback. The shell draws each sidebar from the remembered state on the server, so
   the page is readable and every link works. The loss is accepted with the rest of the break, and
   a fallback, if wanted, belongs in the layout package.

**ADR:** none, follows from the layout drawing each sidebar in the state the server resolved

## D10: Edge cases about existing behaviour were checked against the code

The cookie handling and
`collapse: "none"` in django-mvp-layout 0.3.0's `Sidebar.settle`, the breakpoint defaults in
`Sidebar.DEFAULT_BREAKPOINTS`, the dock's `toggle` in `cotton/mvp/dock/item.html` and
`docs/navigation.md` on `main`, the header height in `assets/js/header_height.js`, and the
language control in `language_switcher_modal.html`. Where the prototype and `main` differ, the
note is in `planning-notes.md`.

**ADR:** none, a reading of the existing code

## D11: The success criteria's screens are this feature's own

The products list, the full-height
page, the landing page, the account page and the install page are drawn by the shell and not
rebuilt by issue 752. The App layout, Page layout and Theme pages and the card and modal
examples are left to issue 752's own check.

**ADR:** none, local to how this feature is checked

## D12: `specs/001-app-components` is removed

What still holds on `main` moved here:
- User Story 4 (replace one region of the shell) → US-2 scenarios 4 to 7 and FR-021.
- User Story 5 (breadcrumbs from a template) → US-2 scenario 8.
- User Stories 6 and 7 (a trail that fits its box, a step's icon) → US-2 scenario 11, US-3
  scenarios 9 to 11 and 13, FR-026.
- User Stories 1 to 3 (attribute-driven configuration on Bootstrap breakpoints) describe the
  AdminLTE shell, which no longer exists. They are replaced by the layout code and the sidebar
  settings, and nothing of them moves.

**ADR:** none, a change to the specifications, not to the code

## D13: `specs/00x-layout-configuration` is removed

Its fixed sidebar, fixed header and fixed
footer are what an upper-case letter in the layout code does now (US-1 scenarios 2 and 3). Its
`fill` on `<c-app>` is `<c-mvp.page fill>` on `main` (US-2 scenario 10, FR-025). Its demo page
requirements describe a `/layout/` page that issue 752 rewrites, so they do not move.

**ADR:** none, a change to the specifications, not to the code

## D14: `specs/029-layout-state-store` keeps only its User Story 3

Moved here and removed from it:
- User Stories 1 and 2 (the layout store and the configuration on it) → replaced by
  django-mvp-layout's published state, US-2 scenario 12 and FR-022 (decision 8).
- User Story 4 (a sidebar that does not collapse) → US-1 scenarios 7 and 8 and FR-008, now
  django-mvp-layout's `collapse: "none"`.
- FR-008 (open and close without script) → replaced by FR-024 (decision 9).
User Story 3 (responsive visibility from the stylesheet, keyed to the shell's breakpoint
attribute, with the template tags removed) still holds and stays in 029, edited so it reads as
the shell now is: `never` becomes the `overlay` behaviour, and its scenario about the icon rail
hiding the navbar's toggle moved here as US-3 scenario 1.

**ADR:** none, a change to the specifications, not to the code

## D15: The header's height script is unchanged

`assets/js/header_height.js` reads `.mvp-header`
and publishes its height while its computed position is `sticky`. The class sits on the
layout's `<header>`, which django-mvp-layout makes sticky exactly when the code's header letter
is an upper-case `H`, so the script already publishes zero under `h` (FR-005). The package's
`--mvpl-header-h` is the header's height under either letter, so it cannot stand in.

**ADR:** none, an unchanged script

## D16: `data-mvp-breakpoint` sits on a wrapper in the base template

The prototype's
`<div class="contents">` around `<c-layout>` in the `app` block carries `data-mvp-breakpoint`
and `data-mvp-collapse`. The shell's root is now django-mvp-layout's own `<c-layout>`, and
`c-app`, the last django-mvp component around the whole shell, is removed. A component made
only to carry one attribute would bring that wrapper back. `overlay` maps to `never`, `auto`
and `docked` to the sidebar's breakpoint. A project that overrides the `app` block keeps the
responsive classes only by keeping the wrapper, which the docs say. This leaves the clause of
`specs/029-layout-state-store` FR-017 that asks for the attribute to survive an override of the
base template unmet as written.

**ADR:** docs/adr/0048-the-shell-is-a-layout-arranged-by-a-layout-code.md

## D17: The right sidebar's button is drawn hidden

The header is drawn before the
`app.secondary_sidebar` block, and a template cannot see a later block's content. The button
is drawn with `hidden`, and django-mvp-layout's script, which hides or shows every toggle as
the layout mounts, shows it only where a right sidebar exists. Without script no page shows a
control for the right sidebar, which FR-013 asks for, and a page with one still shows the
sidebar in its server-resolved state.

**ADR:** none, documented in docs/layout.md as the right sidebar's button

## D18: The system check has two ids

`mvp.E010` for a layout code `LayoutView.parse` refuses, and
`mvp.E011` for each sidebar option `Sidebar.choose` refuses, read against the package's
`BEHAVIORS`, `BREAKPOINTS` and `COLLAPSES`. They follow the `*_messages` and `check_*` pairs
already in `mvp/checks.py`. Two ids let a project silence one kind without the other.

**ADR:** none, the two ids are documented in docs/layout.md

## D19: Rail labels use the package's classes only where a fly-out cannot need them

The package's
`.mvpl-rail-hide` is `display: none !important` inside its cascade layer, so no rule of
django-mvp's can show a label it hides, and a collapsible group's fly-out needs its labels.
`SidebarRenderer` passes an `in_group` flag, and the menu's templates put `mvpl-rail-hide` on
a label, a badge or a section title only outside a group. django-mvp's `mvp-rail-hide`,
`mvp-rail-only` and its rail label rules go, so one mechanism remains (FR-012).

**ADR:** none, documented with the rail classes in docs/layout.md and docs/utility-classes.md

## D20: `app.main` sits inside the page area, the other regions hold theirs

The prototype put
`<c-layout.page>` inside the `app.main` block, so the account pages, which fill `app.main`,
would lose the page area. Here the block sits inside it. `app.header`, `app.sidebar` and
`app.footer` keep their area inside the block, as the prototype has them, so a page that
empties one has no such area, which is what `table_view.html` relies on for the footer.

**ADR:** none, which blocks hold their area is documented in docs/layout.md

## D21: The dock's `toggle` becomes a flag

`c-mvp.dock.item` with any `toggle` value draws a
button with `data-mvpl-toggle="left"` and `data-mvpl-layout="mvp-app"`, since the dock sits
outside the layout. An existing `toggle="mvp-app-toggle"` keeps working. The menu-driven
dock's item calls `c-mvp.dock.item`, so the button is written once (FR-023).

**ADR:** none, local to the dock item component

## D22: Only `layout_view` is read from a page's context

The `breakpoint` and `collapse` context
variables `main` reads go with the drawer. FR-003 asks only for the code, and a page that
wants another sidebar arrangement sets a code. The changelog lists both variables.

**ADR:** none, documented in docs/layout.md and recorded in the changelog

## D23: The header's language control is the dropdown

`mvp.actions.language-switcher` sits beside
the theme control in a row of square buttons, as on the prototype's header. The modal form
belonged to the sidebar's footer, which no longer carries a language control. Both forms draw
nothing on a project without translations.

**ADR:** none, a default control choice in the settings

## D24: The drawer's width comes from the package, the touch sizes stay

`--mvp-sidebar-width`
goes. The drawer is the package's `min(var(--mvpl-drawer-w, 20rem), 100% - 3.5rem)`, the same
width as before, and the docked width is `layout.sidebar.width`. `--mvp-sidebar-text` and
`--mvp-sidebar-target` stay, since the menu's 44px touch targets still read them.

**ADR:** none, local to the stylesheet

## D25: The dock's padding rules are kept and re-keyed

Pull request 725 added rules that leave
room for the dock under the page. The prototype branched before them. They are kept, keyed to
the layout's page area in place of `.drawer-content`.

**ADR:** none, local to the stylesheet

## D26: The local renderer is registered like the others

`FLEX_MENUS["renderers"]["local"]` names
`mvp.renderers.LocalNavigationRenderer`, as the sidebar and dock renderers are named. flex_menu
reports a missing registration with the setting to add. The shell passes `pk=object.pk` so a
record's menu can build its links.

**ADR:** none, follows the existing renderer convention

## D27: The brand's name falls back to the site

`layout.sidebar.title` now falls back to
`site_name`, then the current site's name, where `main` drew no name without a title
(FR-016). The changelog lists the change.

**ADR:** none, a default documented with the setting

## D28: No demo page gets a right sidebar

Its tests use the test template
`demo/templates/tests/secondary_sidebar.html`, as planning note 15 asks.

**ADR:** none, local to the tests

## D29: Without script, the actions show once and the header keeps its button

The rule that hides
the sidebar's actions row reads `data-mvpl-mode`, which only the script sets, so without script
the actions are shown in the header alone (FR-018). The header's left button and brand stay in
sight with nothing to open, which FR-024 accepts: every page is usable through its links.

**ADR:** none, local to the stylesheet's rules without script

## D30: One new ADR, three status lines

ADR 0048 records the shell on django-mvp-layout. ADR 0022
(the layout store) is superseded by it, ADR 0021 (responsive visibility) is partly superseded,
since `never` becomes the `overlay` behaviour, and ADR 0023 (the sidebar's footer) is amended,
since the theme and language controls move to the header.

**ADR:** docs/adr/0048-the-shell-is-a-layout-arranged-by-a-layout-code.md

## D31: Every repair the drawer's removal forces lands with it

Removing the drawer breaks browser
tests and styles across the shell: the dock's toggle, the icon rail's fixture and scroll target,
the full-page measurement, the nested-drawers and stored-state tests, and the dock's padding.
They are all repaired in the same dispatch as the removal, so the tree is green before the
page-level and visitor-level work starts. The dock's toggle (T020) moves into US-1 for this
reason, and the `navbar` settings change with the header templates that read them (T005).

**ADR:** none, how the work was ordered

## D32: The rail keeps each item's name as an attribute

Hiding a label with the layout's rail class
hides it from a screen reader too, so each top-level sidebar link carries `aria-label`, and a
group's `<summary>` carries one set on the element itself. The mounted app's back link hides its
label in the rail like every other item.

**ADR:** none, an accessibility rule documented in docs/layout.md
