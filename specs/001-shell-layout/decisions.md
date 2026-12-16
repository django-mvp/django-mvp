# FS-001 decisions

Built from:

- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/050-shell-layout-code/decisions.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/029-layout-state-store/decisions.md

## The shell on a layout code

The reading of https://github.com/django-mvp/django-mvp/issues/751 was settled without a round of
questions, from the issue, `PROTOTYPE.md` on `prototype-layout` and the code on `main`. Each
assumption made in that reading is recorded here as a decision, with what was chosen and why it is
defensible.

### The reading

A developer arranges the whole application shell with one layout code from django-mvp-layout, and
draws one page with another. Both sidebars are configured from settings, a page gets a right
sidebar by filling one block, the header's toolbar is set in settings, and a view gives its record
local navigation under the breadcrumbs. A user's sidebars are drawn as they left them, and on a
phone the dock's Menu item opens the sidebar. The card, dialog and bottom sheet (issue 750) and the
demo pages (issue 752) are outside it. It serves G1 and G7.

### D1: Three stories

What a developer configures for the whole project, what a developer does on
   one page, and what a visitor does. The region blocks, the breadcrumbs block, local navigation
   and the right sidebar are all one thing a developer sets out to do (shape one page's shell), so
   they are scenarios of one story. The developer's stories and the visitor's are kept apart.

**ADR:** none, how the specification is divided, nothing in the code inherits it

### D2: A system check also reads the sidebars' options

The hand-over names a check on
   `layout.view`. django-mvp-layout raises `LayoutOptionError` when a sidebar is drawn with a value
   it refuses (read in `Sidebar.choose`, 0.3.0), so a project that kept `breakpoint: "never"` would
   fail on every page at render. The same check reads both sidebars' options against the package's
   own choices, never a copy of them. Cheap, and it turns the one break every upgrading project
   with `never` will meet into a message at startup.

**ADR:** none, a system check documented in docs/layout.md under the sidebars' settings

### D3: No warnings for removed settings

`main` warns about some removed keys
   (`_warn_on_removed_sidebar_footer_setting`). Sam ruled out aliases and deprecation shims for
   this change, so `layout.navbar.sticky` and `layout.navbar.mobile.site_name` are dropped silently
   and the changelog lists them. A refused value (`never`) is still reported by the check in
   decision 2, because it would otherwise break every page.

**ADR:** none, recorded in the changelog with each removed setting

### D4: `layout.navbar.mobile.site_name` goes

`main` added it in
   https://github.com/django-mvp/django-mvp/pull/725 after the prototype branched, off by default.
   Sam decided on 2026-11-27 that the name always shows beside the icon, and that a full logo comes
   from overriding the brand mark. The setting would switch off what he settled, so it is removed.

**ADR:** none, a removed setting listed in the changelog

### D5: `layout.navbar.mobile.sidebar_toggle` stays

The prototype keeps it and reads it, and a
   project with no dock still needs a way to open the sidebar on a phone.

**ADR:** none, an existing setting kept as it was

### D6: The default `layout.navbar.actions` holds the theme and the language controls

The prototype's
   package default has the theme control only, its demo adds the language. On `main` the sidebar's
   footer carries the language control, and Sam decided that footer holds only the account button
   and that theme and language are set from the header. With the theme control alone, a project
   with translations would lose its language control on upgrade. The language control draws
   nothing on a project without `LocaleMiddleware` or `set_language` (checked in
   `cotton/mvp/actions/language_switcher_modal.html`), so the default costs other projects nothing.

**ADR:** docs/adr/0048-the-shell-is-a-layout-arranged-by-a-layout-code.md

### D7: The right sidebar and the page's side panel both stay

The prototype left this for the
   rebuild. The side panel (FS-003) belongs to the page and sits inside it, with its own panel
   button and title. The right sidebar is a region of the shell beside the page. Replacing one with
   the other would rewrite a delivered feature that nobody asked to change.

**ADR:** none, both are documented in docs/layout.md and neither changes the other

### D8: The layout store is replaced by django-mvp-layout's published state

The prototype removes
   `assets/js/layout.js` and the `/layout/store/` page. What a project could do with the store
   (follow the sidebar's open state, whether it is a drawer) it now does with the state attributes
   and the `mvpl:change` event the layout package documents (`docs/developer/styling.md` and
   `docs/developer/scripting.md` in django-mvp-layout 0.3.0). A second store in django-mvp would
   mirror the package's own state, which is the duplication this rebuild removes.

**ADR:** docs/adr/0048-the-shell-is-a-layout-arranged-by-a-layout-code.md

### D9: Without script, sidebars stay as the server drew them

The layout state store's FR-008 (now part of FS-001)
   asked that the sidebar could be opened and closed with no JavaScript, which the drawer's
   checkbox allowed. django-mvp-layout's toggles are buttons driven by its script, and the package
   documents no fallback. The shell draws each sidebar from the remembered state on the server, so
   the page is readable and every link works. The loss is accepted with the rest of the break, and
   a fallback, if wanted, belongs in the layout package.

**ADR:** none, follows from the layout drawing each sidebar in the state the server resolved

### D10: Edge cases about existing behaviour were checked against the code

The cookie handling and
`collapse: "none"` in django-mvp-layout 0.3.0's `Sidebar.settle`, the breakpoint defaults in
`Sidebar.DEFAULT_BREAKPOINTS`, the dock's `toggle` in `cotton/mvp/dock/item.html` and
`docs/navigation.md` on `main`, the header height in `assets/js/header_height.js`, and the
language control in `language_switcher_modal.html`. Where the prototype and `main` differ, the
note is in `planning-notes.md`.

**ADR:** none, a reading of the existing code

### D11: The success criteria's screens are this feature's own

The products list, the full-height
page, the landing page, the account page and the install page are drawn by the shell and not
rebuilt by issue 752. The App layout, Page layout and Theme pages and the card and modal
examples are left to issue 752's own check.

**ADR:** none, local to how this feature is checked

### D12: `specs/001-app-components` is removed

What still holds on `main` moved here:
- User Story 4 (replace one region of the shell) → US-2 scenarios 4 to 7 and FR-021.
- User Story 5 (breadcrumbs from a template) → US-2 scenario 8.
- User Stories 6 and 7 (a trail that fits its box, a step's icon) → US-2 scenario 11, US-3
  scenarios 9 to 11 and 13, FR-026.
- User Stories 1 to 3 (attribute-driven configuration on Bootstrap breakpoints) describe the
  AdminLTE shell, which no longer exists. They are replaced by the layout code and the sidebar
  settings, and nothing of them moves.

**ADR:** none, a change to the specifications, not to the code

### D13: `specs/00x-layout-configuration` is removed

Its fixed sidebar, fixed header and fixed
footer are what an upper-case letter in the layout code does now (US-1 scenarios 2 and 3). Its
`fill` on `<c-app>` is `<c-mvp.page fill>` on `main` (US-2 scenario 10, FR-025). Its demo page
requirements describe a `/layout/` page that issue 752 rewrites, so they do not move.

**ADR:** none, a change to the specifications, not to the code

### D14: The layout state store's specification (now part of FS-001) keeps only its User Story 3

Moved here and removed from it:
- User Stories 1 and 2 (the layout store and the configuration on it) → replaced by
  django-mvp-layout's published state, US-2 scenario 12 and FR-022 (decision 8).
- User Story 4 (a sidebar that does not collapse) → US-1 scenarios 7 and 8 and FR-008, now
  django-mvp-layout's `collapse: "none"`.
- FR-008 (open and close without script) → replaced by FR-024 (decision 9).
User Story 3 (responsive visibility from the stylesheet, keyed to the shell's breakpoint
attribute, with the template tags removed) still holds and stays in that specification, edited so it reads as
the shell now is: `never` becomes the `overlay` behaviour, and its scenario about the icon rail
hiding the navbar's toggle moved here as US-3 scenario 1.

**ADR:** none, a change to the specifications, not to the code

### D15: The header's height script is unchanged

`assets/js/header_height.js` reads `.mvp-header`
and publishes its height while its computed position is `sticky`. The class sits on the
layout's `<header>`, which django-mvp-layout makes sticky exactly when the code's header letter
is an upper-case `H`, so the script already publishes zero under `h` (FR-005). The package's
`--mvpl-header-h` is the header's height under either letter, so it cannot stand in.

**ADR:** none, an unchanged script

### D16: `data-mvp-breakpoint` sits on a wrapper in the base template

The prototype's
`<div class="contents">` around `<c-layout>` in the `app` block carries `data-mvp-breakpoint`
and `data-mvp-collapse`. The shell's root is now django-mvp-layout's own `<c-layout>`, and
`c-app`, the last django-mvp component around the whole shell, is removed. A component made
only to carry one attribute would bring that wrapper back. `overlay` maps to `never`, `auto`
and `docked` to the sidebar's breakpoint. A project that overrides the `app` block keeps the
responsive classes only by keeping the wrapper, which the docs say. This leaves the clause of
the layout state store's FR-017 (now part of FS-001) that asks for the attribute to survive an override of the
base template unmet as written.

**ADR:** docs/adr/0048-the-shell-is-a-layout-arranged-by-a-layout-code.md

### D17: The right sidebar's button is drawn hidden

The header is drawn before the
`app.secondary_sidebar` block, and a template cannot see a later block's content. The button
is drawn with `hidden`, and django-mvp-layout's script, which hides or shows every toggle as
the layout mounts, shows it only where a right sidebar exists. Without script no page shows a
control for the right sidebar, which FR-013 asks for, and a page with one still shows the
sidebar in its server-resolved state.

**ADR:** none, documented in docs/layout.md as the right sidebar's button

### D18: The system check has two ids

`mvp.E010` for a layout code `LayoutView.parse` refuses, and
`mvp.E011` for each sidebar option `Sidebar.choose` refuses, read against the package's
`BEHAVIORS`, `BREAKPOINTS` and `COLLAPSES`. They follow the `*_messages` and `check_*` pairs
already in `mvp/checks.py`. Two ids let a project silence one kind without the other.

**ADR:** none, the two ids are documented in docs/layout.md

### D19: Rail labels use the package's classes only where a fly-out cannot need them

The package's
`.mvpl-rail-hide` is `display: none !important` inside its cascade layer, so no rule of
django-mvp's can show a label it hides, and a collapsible group's fly-out needs its labels.
`SidebarRenderer` passes an `in_group` flag, and the menu's templates put `mvpl-rail-hide` on
a label, a badge or a section title only outside a group. django-mvp's `mvp-rail-hide`,
`mvp-rail-only` and its rail label rules go, so one mechanism remains (FR-012).

**ADR:** none, documented with the rail classes in docs/layout.md and docs/utility-classes.md

### D20: `app.main` sits inside the page area, the other regions hold theirs

The prototype put
`<c-layout.page>` inside the `app.main` block, so the account pages, which fill `app.main`,
would lose the page area. Here the block sits inside it. `app.header`, `app.sidebar` and
`app.footer` keep their area inside the block, as the prototype has them, so a page that
empties one has no such area, which is what `table_view.html` relies on for the footer.

**ADR:** none, which blocks hold their area is documented in docs/layout.md

### D21: The dock's `toggle` becomes a flag

`c-mvp.dock.item` with any `toggle` value draws a
button with `data-mvpl-toggle="left"` and `data-mvpl-layout="mvp-app"`, since the dock sits
outside the layout. An existing `toggle="mvp-app-toggle"` keeps working. The menu-driven
dock's item calls `c-mvp.dock.item`, so the button is written once (FR-023).

**ADR:** none, local to the dock item component

### D22: A page reads no layout options from its context

The `breakpoint` and `collapse` context
variables `main` reads go with the drawer. An application keeps one layout across its pages
(FR-003), so nothing replaces them. The changelog lists both variables.

**ADR:** none, recorded in the changelog

### D23: The header's language control is the dropdown

`mvp.actions.language-switcher` sits beside
the theme control in a row of square buttons, as on the prototype's header. The modal form
belonged to the sidebar's footer, which no longer carries a language control. Both forms draw
nothing on a project without translations.

**ADR:** none, a default control choice in the settings

### D24: The drawer's width comes from the package, the touch sizes stay

`--mvp-sidebar-width`
goes. The drawer is the package's `min(var(--mvpl-drawer-w, 20rem), 100% - 3.5rem)`, the same
width as before, and the docked width is `layout.sidebar.width`. `--mvp-sidebar-text` and
`--mvp-sidebar-target` stay, since the menu's 44px touch targets still read them.

**ADR:** none, local to the stylesheet

### D25: The dock's padding rules are kept and re-keyed

Pull request 725 added rules that leave
room for the dock under the page. The prototype branched before them. They are kept, keyed to
the layout's page area in place of `.drawer-content`.

**ADR:** none, local to the stylesheet

### D26: The local renderer is registered like the others

`FLEX_MENUS["renderers"]["local"]` names
`mvp.renderers.LocalNavigationRenderer`, as the sidebar and dock renderers are named. flex_menu
reports a missing registration with the setting to add. The shell passes `pk=object.pk` so a
record's menu can build its links.

**ADR:** none, follows the existing renderer convention

### D27: The brand's name falls back to the site

`layout.sidebar.title` now falls back to
`site_name`, then the current site's name, where `main` drew no name without a title
(FR-016). The changelog lists the change.

**ADR:** none, a default documented with the setting

### D28: No demo page gets a right sidebar

Its tests use the test template
`demo/templates/tests/secondary_sidebar.html`, as planning note 15 asks.

**ADR:** none, local to the tests

### D29: Without script, the actions show once and the header keeps its button

The rule that hides
the sidebar's actions row reads `data-mvpl-mode`, which only the script sets, so without script
the actions are shown in the header alone (FR-018). The header's left button and brand stay in
sight with nothing to open, which FR-024 accepts: every page is usable through its links.

**ADR:** none, local to the stylesheet's rules without script

### D30: One new ADR, three status lines

ADR 0048 records the shell on django-mvp-layout. ADR 0022
(the layout store) is superseded by it, ADR 0021 (responsive visibility) is partly superseded,
since `never` becomes the `overlay` behaviour, and ADR 0023 (the sidebar's footer) is amended,
since the theme and language controls move to the header.

**ADR:** docs/adr/0048-the-shell-is-a-layout-arranged-by-a-layout-code.md

### D31: Every repair the drawer's removal forces lands with it

Removing the drawer breaks browser
tests and styles across the shell: the dock's toggle, the icon rail's fixture and scroll target,
the full-page measurement, the nested-drawers and stored-state tests, and the dock's padding.
They are all repaired in the same change as the removal, so the tree is green before the
page-level and visitor-level work starts. The dock's toggle (T020) moves into US-1 for this
reason, and the `navbar` settings change with the header templates that read them (T005).

**ADR:** none, how the work was ordered

### D32: The rail keeps each item's name as an attribute

Hiding a label with the layout's rail class
hides it from a screen reader too, so each top-level sidebar link carries `aria-label`, and a
group's `<summary>` carries one set on the element itself. The mounted app's back link hides its
label in the rail like every other item.

**ADR:** none, an accessibility rule documented in docs/layout.md

## The layout state store and static responsive visibility

The decisions below were first numbered D1 to D14 (with two entries numbered D14). They are
numbered D33 to D47 here so they follow the shell's decisions above, and their references to
each other are renumbered with them.

Rationale too long to carry inline in `spec.md`, plus every ambiguity resolved without
escalation. Each entry records what was unclear, what was chosen, and why the choice is
defensible on evidence already in this repository.

### D33 — Responsive visibility stays in the stylesheet

**Ambiguous because** issue #345 proposes the opposite: that regions be shown and hidden by
client-side expressions keyed off layout state, rather than by classes injected from template
tags.

**Chosen**: the tags go, but their rules become stylesheet rules. No region's visibility depends
on the client-side runtime.

**Why this is defensible on this repository's own evidence.** The shipped bundle is loaded with
`defer`, so nothing it registers exists until after the document has parsed. Expression-driven
visibility therefore applies after first paint, and both the wide and narrow copies of a region
are on screen until it does. This package has already paid for exactly that, in a different
place: `mvp/templates/cotton/layout/sidebar/index.html` carries a blocking inline script whose
whole purpose is to set the drawer's state before first paint, because resolving it after paint
turned a correction into a visible width animation (#178). Its comment says so. Reintroducing the
same ordering problem in the header, on every load and again on every boosted navigation, to
retire a template tag would be trading a maintenance cost for a user-visible one.

Three further properties the current approach has and an expression-driven one would not:
visibility survives JavaScript being unavailable, it costs no work on resize, and it is what every
other responsive decision in the library is expressed with, so the header would stop being special.

**What this does not settle.** The complaint underneath #345 is real and is acted on: the classes
are assembled at render time, which the stylesheet build cannot see, and the package compensates
with safelist entries and a test guarding them. That is the actual cost, and moving the rules into
the preset removes it without moving them into script.

**ADR:** `docs/adr/0021-responsive-visibility-is-resolved-by-the-browser.md` — graduated. The rule outlives this feature: it settles where any future responsive decision in the shell is expressed, and the reasoning is not obvious from the code it produces.

### D34 — The third tag joins the two named in the issue

**Ambiguous because** neither issue names `sidebar_navbar_toggle_class`, and the standing rule is
that scope comes from the issue rather than from what looks adjacent.

**Chosen**: it is in scope, on Sam's explicit ruling.

**Why**: it is the same mechanism — a class assembled at render time from the configured
breakpoint, covered by entries in the same safelist block, carrying the same "keep in sync"
comment. Removing two of three would leave the safelist, the comments and the render-time
construction standing, so the cost the feature exists to remove would survive it.

**ADR:** none — a scope ruling for this feature, made by Sam. ADR 0021 carries the rule the three tags were removed under.

### D35 — Removal without a deprecation period

**Ambiguous because** the three tags are reachable from any project template through
`{% load mvp %}`, which makes them public by access even though nothing advertises them.

**Chosen**: removed outright in this release, recorded as a breaking change.

**Why**: Article XVI states the package is pre-1.0 and that component and import APIs may change
between minor versions with a changelog entry. A search of `docs/`, `README.md` and the shipped
skill finds no mention of any of the three, so a deprecation cycle would be announcing the
withdrawal of something never announced in the first place. Sam ruled on this directly.

**ADR:** none — an application of Article XVI, which already states the policy. Recorded in the changelog as a breaking change.

### D36 — The attributes the stylesheet selects on go on a component-rendered element

**Ambiguous because** the obvious host for a document-wide attribute is `<body>`, which
`mvp/templates/mvp/base.html` renders.

**Chosen**: an element rendered by a component, containing all four governed regions. The spec
states the constraint rather than naming the element, because which one satisfies it is a
planning decision.

**Why `<body>` is the wrong host**: overriding the base template is a documented and expected
extension, and a project that does so writes its own `<body>`. The rules would then find no
attribute to select on and the header's trailing regions would never hide — a silent, width-
dependent failure of exactly the kind this feature is trying to reduce. Every one of the four
regions is already a descendant of the element the shell's drawer component renders, and that
component already resolves the breakpoint. The collapse mode is threaded through to it as part of
this work — see D39.

The same argument applies to the configuration payload the store reads, which is emitted from the
drawer component for the same reason and was corrected there after the design review.

**ADR:** `docs/adr/0021-responsive-visibility-is-resolved-by-the-browser.md` — the attribute host is part of the rule that ADR states, and the reason it is a component rather than the base template is recorded there.

### D37 — The store mirrors the drawer's control rather than owning it

**Ambiguous because** "one store holding layout state" reads as though the store should be the
single source of truth, and a mirror is a weaker claim.

**Chosen**: the drawer's existing checkbox stays authoritative for whether the sidebar is open.
The store tracks it in both directions, and the stylesheet keeps reacting to the checkbox
directly through the drawer-state variants.

**Why**: the same first-paint argument as D33, applied to the sidebar. The checkbox's state is
established during parse by a blocking script; a store's state is established when the deferred
bundle runs. Making the store authoritative would move the sidebar's resting position behind the
bundle and reinstate #178. It would also break the `is-drawer-open` / `is-drawer-close` variants,
which the sidebar, the drawer side panel and the icon rail all depend on and which cost nothing.

SC-002 still holds, because what it forbids is the same *fact* being written down twice, not a
reactive mirror of a fact with one owner. The duplication the feature removes is real and
separate: the sidebar's persisted default is currently spelled out once in the blocking script and
again in the persisted expression beside it.

**ADR:** `docs/adr/0022-the-layout-store-mirrors-state-it-does-not-own.md` — graduated. It constrains every future addition to the store, and a reader of the store alone would not see why it reads rather than owns.

### D38 — The store carries the layout settings only

**Ambiguous because** #346 says "app configuration", which could mean the whole merged
configuration dictionary.

**Chosen**: the `layout` subtree.

**Why**: the theme already reaches the client by its own mechanism, through the document attribute
the pre-paint script sets and the controls the bundle binds. The remaining top-level keys —
view names and table defaults — are read on the server to decide what to render, and nothing on
the page reacts to them. Publishing them would add public surface the package must then keep
stable, in exchange for no capability. If a later feature needs one, adding a key to a store that
already exists is cheap.

**ADR:** `docs/adr/0022-the-layout-store-mirrors-state-it-does-not-own.md` — what the store carries is a boundary on public surface, and that ADR states it.

### D39 — What the design review changed, and what it did not

The design was reviewed before any of it was built. Ten findings came back, six of them at high
severity, none critical and none about security. Every one was checked against the code before it
was acted on. All six were real, and all six cost an edit to the plan rather than a rework of a
branch, which is what reviewing a design before it exists is for.

**Corrections to a false premise.** The plan and `research.md` both stated that the drawer element
already receives the collapse mode. It does not: `mvp/templates/mvp/base.html` resolves it and
sends it to the sidebar and the header, and `mvp/templates/cotton/app/index.html` declares no such
variable. The stylesheet rule for the sidebar's duplicated controls needs the breakpoint and the
collapse mode on one element, so threading the value through is now part of the work.

**A behaviour the substitution would have changed.** Under the `never` setting, two of the three
replaced rules want their unconditional state and get it by no media query matching. The third does
not — the narrow-only region is *hidden* under `never`, so a project reads one set of header
actions instead of two stacked copies. Falling back to shown would have put the mobile copy on
screen at every width, in the one setting nobody exercises by accident. The preset now carries that
rule explicitly and the characterisation matrix covers the setting for all four regions.

**The proof method was not sound.** The characterisation tests were to be written against the
current package and stand unchanged afterwards, and this repository's habit is to assert class
strings in rendered HTML. The class strings are the mechanism being substituted, so such an
assertion either pins the old mechanism and has to be rewritten — at which point it is no longer a
regression test — or pins the new one and never said anything about the old. The tests now assert
computed visibility in a real browser, which is indifferent to how visibility is achieved. That is
a deliberate exception under Article XIV and the reason is recorded in the test module itself.

**Two sequencing faults.** The boosted-navigation task needed the viewport flag, which needed the
pixel width, which arrived only with a payload planned for a later story. And the three stories
shared a single committed bundle artifact, a store module, two test modules, a template and two
documentation pages — enough that stories built in parallel would collide by construction. The payload
moved into the foundational phase, where the plan's own through-line already put it, and the
stories are built one at a time.

**A requirement the plan did not actually satisfy.** FR-006 asks that the persisted open state be
defined in exactly one place. Moving the persisted expression onto the store would have carried the
duplication with it, because the default and the storage key are written once in the blocking
pre-paint script and again beside it. The blocking script is now the single definition: it resolves
the value before first paint and renders the key and the value into the markup, and the store reads
both from there.

**Two medium findings applied rather than carried.** The store must register after the persist
plugin is installed, not merely before Alpine starts, because the plugin is what defines the
persisted-property helper. And the configuration payload was planned for `mvp/base.html`, the
template D36 had just rejected as an attribute host for the same reason — a project overriding it
would get a store with no configuration. Both were one-line corrections that remove a real defect,
so neither was left as a watch item.

**What the review confirmed.** Both Alpine claims in `research.md` were checked independently
against the bundled library and hold, including the ordering the whole first-paint argument rests
on. The count of safelist entries being retired was three, not four.

**ADR:** none — the corrections refine how this feature is built and nothing downstream inherits
them. D33, D36 and D37 already carry the architectural decisions, and their verdicts are recorded in
their own sections at convergence.

### D40 — Two corrections at the foundational phase's acceptance

**The guardrail that flags changes to pre-existing tests fired on
`tests/test_components/test_layout_config.py`.** Triaged and cleared: the change is purely
additive. The diff removes no line, and every test that existed before the refactor still reads
exactly as it did. That is the point of those tests — they are the evidence that moving
normalisation into one class changed no behaviour, and a refactor that needed them edited would
have been the wrong refactor. The flag is file-level, not assertion-level, so an addition to a file
containing older tests raises it by construction.

**The new resolver was undocumented and used underscore-prefixed names.** Both were fixed at
acceptance rather than sent back, and both trace to the brief rather than to the work: the brief
did not list `docs/` among the files the story could write, so the documentation the protocol asks
for had nowhere to go, and it did not state the naming convention.

`docs/layout.md` now carries a section on reading the resolved layout in Python. `LayoutConfig`
sheds `_raw_breakpoint` and `_disabled`: this codebase does not mark names private with a leading
underscore, and dropping the second one also removed it, since `persistent` already expressed the
same fact and the two other properties now read it.

**ADR:** none — both are corrections to one story's handover, with nothing downstream inheriting
them.

### D41 — Five assertions rewritten when the state they pinned moved

**The situation.** Moving the sidebar's open state and the header's stuck state into the store
broke five tests that had nothing to do with either behaviour. Each asserted a literal fragment of
the expression that used to sit in the markup — `$persist`, `desktopOpen`, `{ open: false }`,
`$watch`, `stuck = window.scrollY > 0`, and a `localStorage` call with the storage key spelled out
inside it. The behaviours those fragments stood for are unchanged. The fragments are not.

**Chosen**: rewrite the five assertions to name what the markup now carries, keeping every test's
subject, docstring intent and name. None was deleted, weakened or skipped.

**Why this is not a test being bent to fit a regression.** The distinction that matters is whether
the behaviour survived, and whether something independent proves it did. Both hold here:

- The pre-paint script is still there, still runs before the drawer-side markup, and still resolves
  the remembered state before the first frame. It now reads the storage key from the checkbox
  instead of repeating it, which is what made the key single-definition in the first place — so the
  assertion that broke is the one the requirement asked us to break.
- `tests/test_components/test_sidebar_persisted_state.py` proves, in a browser, that no width
  transition plays on a restoring load, that the sidebar is already open on the first frame, and
  that the store agrees with the checkbox at that moment. That is issue #178's actual guarantee,
  tested at the level the defect lives at.
- `tests/test_components/test_layout_store.py` proves the remaining behaviours end to end: the
  store follows every control the shell ships, a boosted navigation leaves it correct at a wide
  viewport and closes it at a narrow one, the shell still works with JavaScript off, and a page
  with no shell gets a store reporting defaults rather than an exception.

Every one of those is a stronger statement than the string it replaces. A test that reads an
expression out of rendered HTML cannot tell whether the expression works.

**Why the builder did not do it.** The builder of a story may not modify a test it did not author, and it
was right to stop and report rather than edit its way to green. Triaging that report is the
job of whoever runs the feature, and this is the triage.

**Revisit if** a future change moves this state again. The rewritten assertions name markup the
store reads, so they will break again the same way — which is the point at which someone should ask
whether they earn their place at all, given the browser coverage now standing behind them.

**ADR:** none — a testing judgement scoped to this feature's own diff.

### D42 — The resolved configuration stays a nested `config` object

**The question.** T010 asked whether a project should read the resolved configuration
(`breakpoint`, `breakpoint_px`, `collapse`, `sticky`, `boost`, `persistent`) off `$store.layout`
as a nested `config` object — the shape it already has, carried over unchanged from T004 — or
whether it should be flattened onto the store or exposed through named accessors.

**Chosen: leave it nested, and keep it that way deliberately rather than by omission.**

**Why.** The store already draws a line the flattening options would blur. `sidebarOpen`,
`desktopOpen`, `isWide` and `headerStuck` are reactive: Alpine tracks them, they mutate over the
page's lifetime (a click, a resize, a scroll), and `isWide` in particular is *derived* state built
from `config.breakpoint_px` by the `matchMedia` listener rather than being config itself. `config`'s
six values are resolved once, server-side, at render time, and never change for the life of the
page. Flattening `config` onto the store would mix a page's fixed facts in with the properties
Alpine actually watches, and a reader skimming the store's own keys couldn't tell which was which
without opening the source. Nesting the resolved values under one name states the distinction the
store already relies on: `isWide` stands alone because it behaves like state, `config.breakpoint_px`
stays nested because it does not.

Named accessors were the other option and were rejected as an unneeded layer: `config` is already
`LayoutConfig.as_dict()` (`mvp/layout.py`), the same plain-data shape the server resolves and the
client parses — an accessor method would wrap a value already sitting on a plain object for no
reader benefit, and this codebase's simplicity standard asks for the plain read over the wrapper
when both cost the same.

**What this means for T011/T012.** Tests read `Alpine.store('layout').config.<key>`; the
documentation table below describes the same six keys under that same name. Nothing in `layout.js`
changed for this decision — T004 already built the shape T010 asks for, including the never-
persistent case (`breakpoint_px` is `null` off `LayoutConfig.breakpoint_px`, not a meaningless
width) and the `matchMedia`-driven `isWide` flag. T010's work was confirming that shape deliberately
and extending the demo/`layout/store/` page to accept `?breakpoint=` so a browser test can reach a
per-page override and the never case without a new template.

**Revisit if** the store grows a second nested settings group — at that point one exception reads
as an accident and the naming should be reconsidered as a set, not patched again in isolation.

**ADR:** none — a naming judgement scoped to this feature's own store shape, already partly settled
by D38.

### D43 — The browser tests wait for a condition, never for a duration

**The situation.** One test in `tests/test_components/test_layout_store.py` failed once and passed
on re-run, reported as a flake. It was not a flake. At mobile width an open drawer lays its overlay
across the header, so the navbar control the test clicked a second time is genuinely unreachable —
the click was racing the drawer's transition and winning most of the time. The module also carried
five fixed two-hundred-millisecond sleeps standing in for "the bundle has booted by now".

**Chosen**: the module waits for conditions.

- Closing the drawer goes through the overlay, which is the documented way out of an open mobile
  drawer and a plain label wired to the same checkbox. The test now exercises what a person can
  actually reach.
- The sleeps became one helper that blocks until the layout store is registered. The bundle is
  deferred and stores register during start, so a loaded page is not a booted one, and a fixed
  sleep is a flake waiting for a slower machine — of which continuous integration is one.
- The never-persistent case waits for the browser to confirm the resize landed before asserting the
  viewport flag stayed false. Asserting on a resize that has not happened yet proves nothing.

Run three times in a row after the change, twelve passed each time.

**Why this was not left for the code review.** An intermittent test that lands is worse than a missing
one: it trains everyone reading the pipeline to re-run rather than to look, and this repository
already has an open issue about browser tests failing under the parallel matrix. Hardening it costs
minutes now and is unbounded later.

**ADR:** none — test-hygiene inside this feature's own diff.

### D44 — A file outside the brief's list also asserted the removed class strings

**The situation.** T015's brief named `tests/test_views/test_account.py` and the tag-level tests in
`tests/test_components/test_layout_config.py` as needing restatement or deletion once
`navbar_wide_only_class`, `navbar_narrow_only_class` and `sidebar_navbar_toggle_class` were deleted.
A grep for the three names, run before deleting them, found two more casualties the brief's file list
did not mention: `TestNavbarToggle` in `test_layout_config.py` (issue #114's regression, asserting
`"lg:is-drawer-open:hidden"` etc. on the navbar toggle) and the whole of `TestTheBrandMarkAppearsOnce`
plus two tests in `TestTheActionsGiveWayToTheTrail` in `tests/test_components/test_app_header.py` —
a file the brief's scope list does not name at all.

**Chosen:** restate all of them on the same basis the brief already authorised for
`test_account.py`'s two lines: the *subject* (the region hides/shows correctly) is unchanged and
still real; the *mechanism* the assertion named (a class string) is what is being deleted, so the
assertion has to change or the test simply asserts something that no longer exists. `TestNavbarToggle`
was deleted rather than restated — see below — everything else was restated in place, keeping each
test's name and docstring intent.

**Why this is not scope creep.** The scope rule for a story prohibits touching files the story does not
require; it does not protect a file from a change the deletion the brief explicitly ordered
necessarily causes. Leaving `test_app_header.py` red at the end of this task would violate "the tree
is green between slices," and the story's own governing rule (D39, plan.md "How the substitution is
proved") already establishes the principle: a test asserting the replaced mechanism by name is
expected to change. This is that principle applied to two files the brief's author did not think to
grep for, not a new principle.

**Why `TestNavbarToggle` was deleted rather than restated.** Its two tests exist to prove one thing:
a per-page breakpoint/collapse override reaches the navbar toggle, not only the drawer and the rail
(issue #114). After T015 the toggle's own class is static (`mvp-sidebar-hidden-only`) regardless of any
override — restating the assertion to check for that class present would be true unconditionally
and would not distinguish an override from the default, so it would guard nothing. The same
regression is now provably covered two other ways: `TestDrawerRendersLayoutAttributes` (T014,
`tests/test_components/test_layout_config.py`) proves the override reaches the drawer element's own
`data-mvp-breakpoint`/`data-mvp-collapse` attributes, using the same fixture
(`tests/app_shell_override.html`) this test used; and
`tests/test_components/test_responsive_visibility.py::TestSidebarEchoRegion` proves, in a browser,
that computed visibility actually follows both attributes at every breakpoint and both collapse
modes. Keeping a third, now-vacuous test would be padding, not coverage.

**Revisit if** another pre-existing test surfaces later asserting one of these three class strings —
this diff's own grep covered `tests/` only; a project's own test suite (outside this repository)
built against the removed tags is the actual audience D35's breaking-change entry is for.

**ADR:** none — test-fallout triage scoped to this story's own required deletion.

### D45 — Every review finding was fixed, including the low ones

Ten findings came back from the code review: one high, four medium, five low. All ten were checked
against the code before being acted on, all ten held, and all ten were fixed. A finding left open
because of its severity still has to be read by whoever merges, and is cheaper to close now than to
carry.

**The high one was the feature repeating its own mistake.** D36 rejected the document body as the
host for the attributes the stylesheet selects on, because a project that writes its own
`base.html` would silently lose them. The Account Center's layout then ended up depending on
exactly that: it extends the unqualified `base.html`, which a project may own and which need not
render the shell at all, and it had given up the breakpoint resolution that used to make it
self-sufficient. Both copies of its navigation would have shown at once, at some widths, in a
configuration the getting-started page explicitly supports. The row now carries the attributes
itself. Inside the shell the nested host resolves the same value from the same context, so nothing
changes there.

**One finding was a genuine gap in CSS, not in the code's intent.** The five media blocks used
`max-width: N-1px` as the complement of `min-width: Npx`. Between those two values lies every
fractional viewport width that browser zoom and display scaling produce, and at those widths
neither query matched and the region kept its default. Tailwind emits `not all and (min-width: N)`
for its own `max-*` variants for this reason. Five token changes.

**Two were dead weight the substitution left behind.** The header component still declared and
forwarded a breakpoint and a collapse mode to a navbar that no longer reads either, and the shipped
skill documented both as live attributes — so a project setting one would have got silence. And the
store's default configuration described a state the server cannot produce: the `lg` breakpoint with
persistence off and no pixel width, where the documentation promises the package defaults.

**Two more were about the tests proving less than they claimed.** One characterisation test says
"unconditionally" but never closed the drawer, so a rule wrongly gated on the drawer being open
would have passed it. Another names the drawer state in its title and never opened the drawer. Both
now do what their names say.

The rest: two fixed sleeps that survived D43, a store read that ran before the store existed, a
storage key restated as a literal in the bundle, and one documentation caveat about these classes
setting `display: flex` and sitting outside Tailwind's utility layer.

**ADR:** none — corrections within this feature's own diff. The rule the high finding violated is
already recorded in `docs/adr/0021-responsive-visibility-is-resolved-by-the-browser.md`.

### D46 — T018: the store renamed to `mvp`, grouped by component, `config` dropped

**The question.** A request at merge review, not a design review finding: rename `Alpine.store("layout",
...)` to `Alpine.store("mvp", ...)`, and reshape it from four reactive properties plus one nested
`config` object into two component groups (`sidebar`, `header`) with `isWide` standing alone at the
top level.

**Chosen: both, exactly as requested, with no other behaviour change.**

**Why.** `layout` is a word a consuming project could plausibly register a store of its own under —
Alpine silently replaces the first registration with the second, so a naming collision would fail
quietly. `mvp` is the package's own namespace and nothing else has a reason to claim it. The store
is public surface from the moment this feature merges (D37, D38, ADR 0022); renaming it after release
would be a breaking change bought for nothing, so the maintainer asked for the correct name before
that happens rather than after.

The reshape is D42's own "Revisit if" clause firing: that decision kept `config` nested and named
`isWide` as the one exception standing outside it, on the reasoning that `config`'s six values
resolve once server-side while the rest are properties Alpine actively watches. Grouping by
component asks a different, better question — not "did this come from settings or from a click"
but "which part of the shell does this describe" — and it answers it more legibly: `sidebar.open`
and `sidebar.breakpoint` read as one subject instead of two properties in unrelated places that
happen to both be about the sidebar. `isWide` stays outside every group, exactly as D42 left it,
because grouping by component does not change what it describes: it reports the viewport, derived
from the sidebar's breakpoint but read by things that have nothing to do with the sidebar itself.
Moving it under `sidebar` would misdescribe it the same way flattening `config` onto the store
would have.

`LayoutConfig.as_dict()` (`mvp/layout.py`) now emits the same grouped, camelCase shape the store
groups its own state into — `sidebar` (minus `open`/`desktopOpen`, which have no settings-side
value) and `header` — so the server payload and the client store are one document instead of two
that have to be kept in agreement by hand. `MVP_CONFIG["layout"]["navbar"]["sticky"]` keeps its own
name: the store follows the component the setting controls, not the other way around.

**What this means going forward.** Every existing test asserting what the store *does* was updated
only at its access path — `$store.layout.sidebarOpen` to `$store.mvp.sidebar.open`,
`$store.layout.config.breakpoint_px` to `$store.mvp.sidebar.breakpointPx`, and so on throughout
`tests/test_layout.py`, `tests/test_components/test_layout_config.py`,
`tests/test_components/test_layout_store.py` and `tests/test_components/test_sidebar_persisted_state.py`.
No assertion about behaviour changed. `docs/adr/0022-the-layout-store-mirrors-state-it-does-not-own.md`
discusses the store's obligations in the abstract, naming no key or property, so it needed no edit —
this decision, D38 and D42 are where the shape lived and is recorded.

**Revisit if** a future addition to the store needs a settings/state split within one component
group — at that point `config` returns, but scoped to the one group that needs it rather than the
whole store, since D42's original reasoning about the read-once/reactive distinction still holds
inside a group even though it no longer holds across the whole store.

**ADR:** none — the store's shape is a naming and grouping judgement scoped to this feature's own
public surface, same as D42 before it.

### D47 — The visibility classes take the project's own vocabulary

**Chosen**, on the maintainer's instruction: `mvp-desktop-only`, `mvp-mobile-only` and
`mvp-sidebar-hidden-only`, replacing `mvp-wide-only`, `mvp-narrow-only` and `mvp-sidebar-echo`.

**Desktop and mobile are the right words here, not a loose analogy.** They are how this project
talks about its own layout: mobile is where the sidebar is an off-canvas overlay, desktop is where
it sits in the page's flow. The configured breakpoint is the line between those two states and
nothing else, so naming the classes after viewport width was the vaguer choice, not the safer one.
Both documentation pages now say what the two words mean before using them.

**`mvp-sidebar-echo` was a bad name and the explanation around it was worse.** "Echo" carried the
whole idea and carried it only for someone who already knew it, and the prose beside it said the
class hides an element "wherever the sidebar header is already showing the same thing" without ever
saying what that thing is. It is two controls: the sidebar's header draws the brand icon and a
toggle button, and the navbar draws its own copy of each, so that a page still has them when the
sidebar is not on screen to provide them. The class stands those copies down whenever the original
is visible.

`mvp-sidebar-hidden-only` states that as a condition a reader can check — shown only while the
sidebar is not on screen — and matches the `-only` suffix the other two use. The documentation now
names the two duplicated controls outright rather than gesturing at them.

**ADR:** none — a naming decision inside this feature's own diff. The rule the classes implement is
recorded in `docs/adr/0021-responsive-visibility-is-resolved-by-the-browser.md`.

## Where the code differs

- **The layout store no longer exists** (research "When does a store's `init()` run" and "Does
  the persist plugin work on a store", D37, D38, D41, D42, D43, D46). There is no Alpine store on
  `main`: `assets/js/layout.js` and its registration in `assets/js/index.js` are gone, and so are
  `mvp/layout.py` (`LayoutConfig`, `LayoutConfig.as_dict()`), the drawer's checkbox and its
  pre-paint script, with the tests that proved them (`tests/test_components/test_layout_store.py`,
  `tests/test_components/test_sidebar_persisted_state.py`). Each sidebar's remembered state is now
  django-mvp-layout's `mvpl-<persist>` cookie, read on the server by `Sidebar.settle`, and a
  project follows it through the layout package's state attributes and `mvpl:change` event.
  Why: the shell was rebuilt on django-mvp-layout, and a second store would mirror the package's
  own state (D8, D14, D30; ADR 0022 is superseded by ADR 0048).
- **The responsive attributes sit on a wrapper in the base template, not on a component**
  (research "Where can the stylesheet's rules find the configured breakpoint?", D36, D45).
  `data-mvp-breakpoint` and `data-mvp-collapse` are on the `<div class="contents">` around
  `<c-layout>` in the `app` block of `mvp/templates/mvp/base.html`; the drawer component and
  `c-app` are removed. A project that overrides the `app` block keeps them only by keeping that
  wrapper. Why: D16.
- **The Account Center draws no responsive row of its own** (D45). `mvp/templates/mvp/account/base.html`
  fills `app.main` with the page alone and carries no `data-mvp-breakpoint` or
  `data-mvp-collapse`; the Account Center's navigation is the shell's sidebar, swapped to
  `AccountCenterMenu`. The row and its attributes were removed when a django-mvp app became
  mountable inside another (pull request 408, now FS-014).
- **No dock ships** (research "Where `main` has moved since", the ported `menus/dock/item.html`,
  planning note 4, D5, D21, D25, D31). `c-mvp.dock.item`, `cotton/mvp/dock/`, the `menus/dock/`
  templates, `MobileFooterNavRenderer`, the demo's `cotton/app/dock.html` and the dock's styles
  are gone. `{% block app.dock %}` stays in `mvp/templates/mvp/base.html`, empty, for a project's
  own dock (`docs/navigation.md`, "Adding a dock", fills it with daisy-cotton's `<c-dock>`), and
  `layout.navbar.mobile.sidebar_toggle` in `MVP_CONFIG` (`mvp/config.py`) now defaults to `True`,
  so the header's toggle is the way to open the sidebar on a phone. Why: pull request 839
  (issue 835) removed the mobile dock as a breaking change.
- **The header's default actions are the theme cycle and the language dialog** (research "The
  default toolbar" and planning note 13, D6, D23). `MVP_CONFIG["layout"]["navbar"]["actions"]` in
  `mvp/config.py` defaults to `mvp.actions.theme-cycle` and `mvp.actions.language-switcher-modal`,
  not `mvp.actions.theme-controller` and the `mvp.actions.language-switcher` dropdown. Why: pull
  request 813 made a single theme button (light, dark, automatic) and a globe button that opens a
  language dialog the default.
- **django-mvp-layout 0.4 is required** (research "Assumptions checked"). `pyproject.toml`
  requires `django-mvp-layout>=0.4.0,<0.5`, where the research read 0.3.0. Pull request 790 raised
  it; 0.4.0 only adds an opt-in `resizable` attribute for sidebars, which django-mvp does not use,
  so the findings read in 0.3.0 still hold.
