# Roadmap — django-mvp

This document was designed against [GOALS.md](../GOALS.md). See also [CONTEXT.md](../CONTEXT.md) for domain terminology and [CONSTITUTION.md](../CONSTITUTION.md) for project standards.

Items R1 to R8 are delivered and are carried here to keep the build sequence whole. Work finished since then is recorded in `specs/`, where each feature has a specification with its delivered stories; the section "Shipped outside the roadmap" lists it.

## Versioning

| Version | What it means |
|---|---|
| `0.x` | Building toward the Essential goals. Import paths and component APIs may still change between minors. |
| **`1.0.0`** | **All Essential goals delivered.** The first release safe to depend on: the public surface is recorded and a deprecation policy is in force. |
| `1.x` | Advancing the Expected goals, at whatever granularity the work takes. Additive features and fixes only. |
| **`2.0.0`** | The next major. Breaking changes wait for it. |

Aspirational goals may be developed against v2 or v1 as required.

Two rules govern the mapping. A goal is not one minor: some goals take several minors to reach, and one minor can move two goals at once. Once 1.0 ships, a breaking change never goes out as a 1.x release, it waits for the next major.

## Essential goals: v1.0.0

Everything needed to reach a release that is safe to depend on.

**How an item's status reads.** The second line of every item is an italic line whose first segment is its status, and it is one of these five forms:

| First segment | Meaning |
|---|---|
| `delivered in <issues>` | Every issue the item was split into is closed as completed. |
| `verified against <specifications>` | The item was delivered and has been checked against the written specification named. |
| `resolve`, `feature` or `multi-feature` | Open, with the size of the work as estimated. |
| `served by R<n>` | Delivered by another item. |
| `rejected` | Decided against; the item stays so the answer is found beside the question. |

A test (`tests/test_docs/test_roadmap.py`) fails on any other form, so the status can be read mechanically.

The 1.0.0 gate is a claim that the Essential goals are delivered. R1 to R6, R16 and R17 were first recorded as delivered from a read-only audit of the code. `specs/` now holds a written specification for each, with its stories delivered, and each of those items is verified against it below.

### R1 — A configurable application shell

*verified against [specs/001-shell-layout](../specs/001-shell-layout), [specs/003-page-layout](../specs/003-page-layout) · advances G1, G5*

Sidebar, navbar, content area and footer render around every page, with the collapse behaviour, breakpoint and navbar widgets chosen from project settings rather than assembled by hand.

The shell is one layout arranged by a layout code from the project's settings ([ADR 0048](adr/0048-the-shell-is-a-layout-arranged-by-a-layout-code.md)), so a project's own markup reacts to the sidebar's position and the configured breakpoint through the layout package that draws it, and responsive visibility comes from the stylesheet rather than from classes assembled at render time.

Serves G1 and G5.

### R2 — A component library on a modern design system

*verified against [specs/002-front-end-themes-branding](../specs/002-front-end-themes-branding) · advances G2, G5*

A library of reusable page and content components with small attribute APIs, built on DaisyUI 5 and Tailwind CSS v4 after the move off the earlier Bootstrap-era look.

Serves G2 and G5.

### R3 — Navigation declared in Python

*verified against [specs/006-application-menu](../specs/006-application-menu) · advances G1, G3*

Sidebar navigation is declared in Python, with active states, icons and badges resolved for the developer instead of hand-written per template.

Serves G1 and G3.

### R4 — List, create, update and delete pages from a model

*verified against [specs/004-form-pages](../specs/004-form-pages), [specs/005-list-pages](../specs/005-list-pages), [specs/011-delete-page](../specs/011-delete-page) · advances G3*

A model reaches a working set of pages through view configuration: list pages with search, whitelisted ordering and pagination, form pages for create and update, and a delete flow that shows what else would be removed and can require typed confirmation.

Serves G3.

### R5 — Styled error pages

*verified against [specs/022-error-pages](../specs/022-error-pages) · advances G1, G5*

The 400, 403, 404 and 500 responses render in a centred layout of their own, with no sidebar or header, instead of falling back to Django's unstyled defaults. The 500 page renders without the project's context processors, so it still appears while the database is down.

Serves G1 and G5.

### R6 — Installation without front-end build tooling

*verified against [specs/002-front-end-themes-branding](../specs/002-front-end-themes-branding) · advances G6*

A prebuilt stylesheet ships inside the package, so a project installs and runs with no Node toolchain. Projects that add their own utility classes can generate a build entry point that scans both their templates and the package's.

Serves G6.

### R7 — The object detail page

*verified against [specs/008-detail-page](../specs/008-detail-page) · advances G3, G2*

The detail page is the last stop on the model-to-pages path. A project that configures a list, a create form and a delete flow gets the read view too: a packaged page that carries the object's title and the header every other page has, with links onward to the edit and delete flows. Each link is drawn according to the `show_<action>_action` flags on the view, and the page's body is left to the project, because the body of a detail page is layout, and layout is where an application's design lives.

A field-rendering API on the view is out of scope and is recorded as such in `docs/adr/0001-detail-views-do-not-take-a-field-list.md`. A project that wants a different set of actions sets the flags on its own view.

Serves G3, and G2 for the components the page needs.

### R8 — Formsets that render and work

*delivered in [#162](https://github.com/django-mvp/django-mvp/issues/162), [#194](https://github.com/django-mvp/django-mvp/issues/194) · advances G4*

Formsets are the example the package's own scope statement uses: Django ships the backend machinery and leaves you with nothing to render or drive it with.

Delivered. `<c-mvp.form.formset>` and `<c-mvp.form.formset.row>` render any Django formset with the packaged look, an `inlines` attribute on `MVPCreateView`/`MVPUpdateView` puts a parent record and its related rows on one page, and [Formsets](formsets.md) walks the path from two models to a rendered page. G4 now has an instance to point at.

**Deliverables:**

- A form page that renders a formset with the same look and error handling as a single form.
- Support for a parent object edited alongside its related rows, which is the common case this gap blocks.
- Adding and removing rows in the browser without a page reload and without a build step.
- Validation errors surfaced per row and at the formset level, not collapsed into one message.
- Documentation showing the whole path from a model to a working page.

Serves G4. Formsets rendered outside the packaged form components stay out of scope.

### R9 — Components honour the attributes passed to them

*delivered in [#485](https://github.com/django-mvp/django-mvp/issues/485) · advances G7, G2*

A component hardcodes an attribute and also spreads the attributes it was given, so the browser silently drops the duplicate and the passed value disappears. A class passed to a text or breadcrumb component does nothing.

The status above covers the reported occurrences, the part the issue tracked; the library-wide sweep and the check described below are not tracked by an issue and remain to be done. The reported cases are fixed and closed ([#121](https://github.com/django-mvp/django-mvp/issues/121) and its peers), with `tests/test_components/test_class_attribute_merge.py` covering each component that audit named. What remains is the part those reports asked for and did not get. The audit was report-driven, so it reached the components someone happened to notice, and the test enumerates that same list rather than sweeping the library. A component added tomorrow can carry the defect and nothing fails.

This blocks G7 at its second step: when the packaged look is not right, passing your own classes is supposed to be the next move, and today a component nobody has audited fails at it without an error.

**Deliverables:**

- The defect fixed wherever it occurs, found by a sweep of the library rather than report by report. The reported occurrences are fixed and the sweep has not run.
- Every component declaring the attributes it consumes, so nothing is emitted twice.
- A check that fails when a component reintroduces either shape — parameterised over every component template, not over a fixed list.

Serves G7 and G2. Widening any component's attribute API beyond what it already claims stays out of scope.

A component picking an attribute up from the page around it is not part of this item. That is settled at the call site rather than with defaults: the packaged templates pass the view's values explicitly and put `only` on calls that need nothing else, so django-cotton's context isolation can be switched on ([#485](https://github.com/django-mvp/django-mvp/issues/485), ADR 0032).

Related and open in the other direction: [#263](https://github.com/django-mvp/django-mvp/issues/263) and [#362](https://github.com/django-mvp/django-mvp/issues/362) report components declaring attributes their templates never read. Same surface, same sweep.

### R10 — Classes built at render time reach the stylesheet

*feature · advances G6, G5*

Components that assemble a class name from an attribute at render time produce classes the stylesheet build never sees, so the markup is correct and the styling is absent. It is silent by construction: nothing fails, the page just renders wrong, which makes it the sharpest threat to the no-build-tooling promise. The fault has now been reported and fixed twice in isolation, and the second instance arrived after the first was closed.

The detection method exists. `tests/test_components/test_responsive_safelist.py` parses the same `@source inline()` declarations Tailwind reads, brace expansion included, so a class missing from the safelist fails the test the same way it would be missing from the shipped CSS. What it lacks is reach: it names two components across five breakpoints, which satisfies the third deliverable below and neither of the first two. [#349](https://github.com/django-mvp/django-mvp/issues/349) removed one further source of the fault by moving responsive visibility into the stylesheet.

**Deliverables:**

- Every class the library can build at render time made reachable by the stylesheet build, found by enumerating the components that assemble a class rather than waiting for a report.
- A check that fails when a component can produce a class the build would not generate, applied to every such component.
- The check proven against a real case before it becomes a gate. Done, against [#137](https://github.com/django-mvp/django-mvp/issues/137).

Serves G6 and G5. Classes a consuming project builds in its own templates stay out of scope, since those are covered by the generated build entry point.

### R11 — A shipped theme that meets contrast requirements

*rejected · see [ADR 0017](adr/0017-colour-contrast-in-a-theme-is-the-projects-concern.md)*

This item asked for a theme the package ships and applies, built to WCAG AA, because the error colour on a stock theme fails against the page background and that lands on form validation. It was built and then withdrawn: the themes are gone from the distribution ([ADR 0016](adr/0016-branded-themes-belong-to-the-demo-site.md)) and the decision is not to build them again.

A theme is the first thing a project replaces, and the documentation tells them to. A compliant palette therefore serves only projects that change nothing, and no one else. The package holds itself to the standard in what it emits whatever theme is applied — semantic markup, focus order, labels and accessible names, keyboard reachability — and leaves colour values to the project. `docs/theming.md` says so where someone choosing a theme reads it.

Kept here rather than deleted, so that the next reader who finds the contrast problem finds the answer with it.

### R12 — Optional dependencies behave the way they are documented

*resolve · advances G3, G7, G10*

The package is deliberate about optional dependencies. `mvp.views.htmx` raises an `ImproperlyConfigured` that names `pip install 'django-mvp[htmx]'` when django-htmx is missing, the `htmx` extra is declared in `pyproject.toml`, and a test covers the message. django-crispy-forms and django-mvp-forms are declared runtime dependencies rather than an implicit requirement of the packaged form rendering, so neither the form page nor the list page carries an undeclared dependency. And `docs/views.md` states plainly that there is no per-view renderer setting, which was the right resolution of a setting that had been documented but never existed.

What is open is the check. Each optional import is guarded where it is used, but nothing confirms that every optional dependency is either declared or guarded, so a new unguarded import would not be caught.

**Deliverables:**

- A check covering every optional dependency, so an import that is neither declared nor guarded fails the build.

Serves G3, G7 and G10.

### R13 — The component library covers what a data-centric application needs

*served by R29 · advances G2*

The gaps are concentrated in the pieces a data-centric page is built from. Nothing the package ships covers:

- statistic tiles, list rows and timelines, for presenting records
- tabs and step indicators, for splitting a page or a process
- progress, loading and skeleton states, for anything that takes time
- keyboard keys and inline links, the latter separately requested

Comparable libraries in this space ship seventy or more components and treat this set as the baseline. G2 asks for coverage of what a data-centric web application needs, and the gap is concentrated exactly there.

[daisy-cotton](https://github.com/django-mvp/daisy-cotton) already ships every one of these, along with the full form control set, so this item is delivered by R29 rather than by writing the components again here. What stays with this package is the part daisy-cotton leaves to the project: the components tied to Django, the shell and the pages.

**Deliverables:**

- The data-presentation and form components above reachable in every project that installs the package, through R29.
- Each shown in the demo with the package's own look applied, so a developer can see it in place.

Serves G2.

### R14 — Component attribute APIs are verified, not just rendered

*multi-feature · advances G2, G11*

Every component is covered by a test that renders it and checks it does not raise. That test says so itself: it is a floor, not a specification. The 1.0.0 gate is a claim that the component library is delivered and its surface is safe to depend on, and that claim cannot rest on proof that the templates do not crash.

`tests/test_components/` holds 91 modules beyond the floor test, most of them written alongside the features that added or changed a component. The volume is no longer the problem. The shape of the coverage is: it follows what was worked on rather than what carries the widest API. Of the widest four, only the button has a contract test. The avatar and the grid have none at all, and the alert appears only in a regression test for a different defect.

The remaining gap is that nothing directs the next test at the component that most needs one.

**Deliverables:**

- A verified attribute contract for each component: what each attribute changes in the rendered markup, and what the defaults are.
- The components with the widest attribute APIs covered first. Avatar, grid and alert are open.
- The one component with no coverage at all brought up to the same bar as the rest.
- Component tests organised so a missing contract is visible rather than implied.

Serves G2 and G11. Browser-driven testing stays out. These are markup contracts.

### R15 — Accessible markup in the shipped components

*feature · advances G5, G2*

44 of the 102 component templates carry any accessibility attribute, and that proportion has held steady while the library grew. The contributing guide asks for them and nothing checks, so the practice depends on whoever wrote the component. Interactive components are where this costs most. Dropdowns, modals, the sidebar toggle and the pagination controls all need their state and relationships expressed for assistive technology, not just for sighted users. Comparable libraries in this space lead with accessibility as a property of every component, so it is expected of the category rather than a finishing touch, and it belongs with G5's promise of a finished look.

**Deliverables:**

- Interactive components carrying the roles, states and relationships their behaviour requires.
- Navigation, pagination and dialog components announcing themselves and their current position.
- Icon-only controls carrying accessible names.
- A check that holds new components to the same bar, so the guide's instruction is enforced rather than requested.

Serves G5 and G2. A full audit against the accessibility guidelines across composed pages stays out. This covers the components the package ships.

[#295](https://github.com/django-mvp/django-mvp/issues/295) is fixed: a field's error text was not announced, because its `aria-describedby` pointed at an id nothing rendered. An accessibility attribute that references nothing is the failure mode this item's check needs to catch, so it served as the proving case — but the check itself, and the rest of this item's deliverables, remain open.

### R29 — The basic daisyUI components come from daisy-cotton

*delivered in [#433](https://github.com/django-mvp/django-mvp/issues/433), [#434](https://github.com/django-mvp/django-mvp/issues/434), [#435](https://github.com/django-mvp/django-mvp/issues/435) · advances G2, G5, G6, G11*

This package used to write its own Cotton component for every basic daisyUI piece it used: button, alert, badge, card, modal, dropdown, menu and the rest. [daisy-cotton](https://github.com/django-mvp/daisy-cotton) does that job for any Django project, with one component per daisyUI component and one attribute vocabulary taken from daisyUI itself, and a second copy here meant two libraries drifting apart and every gap in R13 filled twice. The package now depends on daisy-cotton for the basic components and keeps only what is tied to Django or to the application shell: pages, forms and formsets, menus declared in Python, the shell itself, and icon lookup by name.

It landed as three features ([#433](https://github.com/django-mvp/django-mvp/issues/433), [#434](https://github.com/django-mvp/django-mvp/issues/434), [#435](https://github.com/django-mvp/django-mvp/issues/435)) and one closing change that removed the overlapping menu and single-field components ([#498](https://github.com/django-mvp/django-mvp/issues/498)). The card with a header row and footer and the modal built on it stay as this package's own components, as `<c-card>` and `<c-modal>`, which replace daisy-cotton's of those names ([ADR 0047](adr/0047-the-card-and-the-modal-override-daisy-cottons.md)). The avatar for the signed-in user sits under the `mvp.` prefix. The dropdown and a few pieces of hand-written markup in the shell also stay, because daisy-cotton's components cannot yet do what their callers need. [#499](https://github.com/django-mvp/django-mvp/issues/499) lists each of those and the change in daisy-cotton it waits on.

Both packages name their components the same way, so a name that both ship resolves to whichever app comes first in `INSTALLED_APPS`. Every other component this package keeps sits under an `mvp.` prefix (`<c-mvp.page.list>`), so a daisy-cotton name always means daisy-cotton's component and nothing depends on app order. Two names are shared on purpose: `<c-card>` and `<c-modal>` replace daisy-cotton's own, for every caller, daisy-cotton's templates included. The icon is the other exception. It stays at `<c-icon>` so that it replaces daisy-cotton's plain icon everywhere, including inside daisy-cotton's own components, which is how daisy-cotton expects a project to add name lookup.

The switch changed attribute names across the library, and it was breaking. daisy-cotton is still settling, so gaps found along the way are raised there rather than worked around here. Two of them shape this item: [classes built at render time never reach a project's stylesheet](https://github.com/django-mvp/daisy-cotton/issues/119), the same fault R10 addresses for this package, and [a menu entry cannot carry link attributes](https://github.com/django-mvp/daisy-cotton/issues/120), which the sidebar's sign-out entry and share links depend on.

**Deliverables:**

- daisy-cotton installed as a dependency, its components covered by the prebuilt stylesheet and by the build entry point a project generates, with no visible change to any page.
- Every component this package keeps moved under the `mvp.` prefix, the icon, the card and the modal excepted.
- The basic components removed here in favour of daisy-cotton's, with every template, demo page and document that calls them updated.
- The card and modal rebuilt on daisy-cotton's components, and the avatar under its new name.
- The dropdown kept or replaced on the evidence of the existing placement tests run against daisy-cotton's version.
- A field written out by hand in a template drawn with daisy-cotton's form controls, replacing the single-field component. A form rendered from a Django form stays with django-crispy-forms and django-mvp-forms.
- The shell's own hand-written daisyUI markup (messages, footer, navbar, drawer, pagination) composed from daisy-cotton's components where one exists.
- The packages built on this one capped before the release and moved onto it after.

Serves G2 and G5 through a larger, maintained component set, G6 because the prebuilt stylesheet must keep covering everything a page can render, and G11 because the component surface this package owns becomes smaller and clearly named.

### R26 — Every front-end asset ships with the package

*delivered in [#170](https://github.com/django-mvp/django-mvp/issues/170) · advances G14*

The front-end runtime was loaded from a CDN, unpinned and unverified, which put a third party in the page-load path of every project using the package and made the version a project actually ran depend on what that host served that day. It now ships inside the distribution and is versioned with it. Together with the prebuilt stylesheet from R6, a page renders from files that came out of the same install.

Serves G14. R6 covers the stylesheet half of the same promise, and the two are deliberately kept as separate items because they answer to different goals. R6 answers to installing without a build step, and this one to what the browser fetches at page load.

### R27 — An account area the shell provides and any app can extend

*delivered in [#338](https://github.com/django-mvp/django-mvp/issues/338) · advances G1, G7*

Every project builds the same account area: a landing page, a set of settings pages, and a place for an installed app to add one of its own. Before this, each project built that by hand. The shell now provides it. A project gets the area by configuring it, an installed app contributes its own page and a card on the landing page without the project wiring either, and the pages carry the packaged look like any other.

This is G1's argument applied one level in. The shell is configured rather than built, and the account area is the first region of it a project would otherwise have assembled itself.

Serves G1, and G7 for the extension point an app reaches it through.

## Expected goals: v1.x

What a complete, dependable version is expected to have.

### R16 — Integrations with the packages projects already use

*verified against [specs/004-form-pages](../specs/004-form-pages), [specs/005-list-pages](../specs/005-list-pages) · advances G10*

Views that put the packaged look around django-tables2, django-filter and htmx. django-tables2 table pages moved to their own package, [django-mvp-tables](https://github.com/django-mvp/django-mvp-tables), which builds on this one; htmx stays in its own module; django-filter became a required dependency in FS-005, because every list page's search, sort and filters come from a filterset ([ADR 0033](adr/0033-django-filter-is-a-runtime-dependency.md)).

Serves G10.

### R17 — Brand logo and icon configuration

*verified against [specs/002-front-end-themes-branding](../specs/002-front-end-themes-branding) · advances G8*

A project's logo, icon and avatar presentation are resolved from configuration and rendered by the shell, without overriding templates to change them.

Serves G8.

### R18 — Theming and branding without forking templates

*delivered in [#230](https://github.com/django-mvp/django-mvp/issues/230) · advances G8*

G8 asks for a project to depart from the packaged look without copying templates: colour, typography and density adjusted through the design system's own theming surface, with the packaged components picking the changes up. R11's rejection makes this the whole of the theming story rather than the second half of one.

Delivered. Every prebuilt daisyUI theme ships inside the package, so a project picks one through `MVP_CONFIG["theme"]` with no build step and nothing fetched from outside it. `choices` gives `<c-mvp.actions.theme-controller />` a runtime switch, a visitor's stored preference outranks the configured default, and a project writes a theme of its own as a plain CSS file that overrides a shipped theme of the same name. [Theming](theming.md) walks through writing one, including writing to a contrast obligation. The package applies no branding of its own: the `mvp` and `mvp-dark` palettes belong to the demo site, per `docs/adr/0016-branded-themes-belong-to-the-demo-site.md`.

**Deliverables:**

- A documented set of theming values a project can override, with the effect of each one shown.
- Multiple themes selectable at runtime, including a user-facing switch, without template overrides.
- Guidance on how far theming reaches and where component overrides take over.

Serves G8.

### R19 — A recorded public surface and a deprecation policy

*resolve · advances G11*

The public surface is recorded. `docs/reference/public-api.md` lists every Python name, template, block, tag, filter, setting, check ID and event a project can rely on, and `tests/test_docs/test_public_api.py` fails when one of them disappears or when a name in a module's `__all__` is not listed. Anything not on that page is internal. The page also states the deprecation policy: a change is announced in the changelog, and a removal waits one minor release after the name is deprecated. `mvp.warnings.MVPDeprecationWarning` is the warning category a project can turn into an error to find what is going away.

What is open is the changelog. It has been correct from v0.16.0 onward since the release flow was wired: of 94 tags, 72 have an entry and 22 do not, and the gap is one unbroken run from v0.1.0 to v0.15.0. Every release that shipped under the current process is recorded, and nothing before it is.

Whether the historical run is worth reconstructing is a judgement this item should make rather than assume. The releases in it predate the design-system move, so their notes describe a package that no longer exists, and the value of the entry is a reader's ability to find out what changed between two versions they might be on. Nobody is on 0.13.

**Deliverables:**

- The changelog reconstructed so every shipped release has its entry — or a recorded decision that the pre-v0.16.0 run stays unreconstructed, and why, so the gap is a choice rather than an omission.

Serves G11. This is the item that makes the 1.0.0 promise checkable.

### R20 — Documentation that matches the code

*resolve · advances G9, G11*

A test holds the documentation to the code where that can be decided mechanically: every component, import path, `MVP_CONFIG` key, link, anchor and icon name a document gives must exist, and every system-check ID is listed once on the troubleshooting page. The rule for where a form sends the user after submitting, and the setup steps, are documented as the code does them. Every registered template tag and filter, and the testing fixtures the package ships to every consumer, are listed in `docs/reference/public-api.md`. `show_code` renders `cotton/documentation.html`, which ships in the package.

What is open is the other direction for tags. `tests/test_docs/test_public_api.py` checks that every listed tag and filter is registered, and that every name in a Python module's `__all__` is listed, but nothing fails when a registered tag or filter is documented nowhere.

**Deliverables:**

- A check that fails when a registered tag or filter is documented nowhere.

Serves G9 and G11.

### R21 — A demo that shows every component in use

*feature · advances G9*

The demo application has a component gallery, and it covers 13 components of the 100 or so the package ships. G9 asks for a demo that shows every component in use, and the value of a gallery is that a developer can find what exists without reading the source. As R13 adds components, a gallery covering a fifth of them falls further behind.

**Deliverables:**

- A gallery page for every shipped component, with its attributes exercised rather than only its default rendering.
- The markup for each example visible next to it, so it can be copied.
- The gallery kept honest by a check that fails when a component has no page.

Serves G9.

### R22 — A documented way to add an integration

*feature · advances G10*

The package integrates with third-party packages by convention, and the convention is not written down. Both existing integrations follow the same shape, so the shape exists. What is missing is a statement of it that a contributor or a downstream project can follow. G10 asks for a consistent look around the packages projects already rely on, and that stays achievable only if adding the next one does not mean reverse-engineering the last one.

**Deliverables:**

- The integration contract written down: where an integration lives, how its dependency is guarded, and what it may and may not assume.
- The existing integrations checked against the stated contract.
- A check that holds new integrations to it.

Serves G10, and prepares G13.

### R23 — Retire the pre-rewrite backlog

*resolve · advances G11*

A backlog that describes a package which no longer exists cannot be read as declared intent, which is what G11's predictability rests on. The tracker was cleaned: every open issue was restated against the current package or closed as superseded, and each carries a label. The stored feature records are numbered consistently now, `specs/001-` to `specs/024-`, each titled by its feature.

**Deliverables:**

- Every open issue either restated against the current package or closed as superseded, with the reason recorded. Done.
- The stored feature records given consistent identifiers and titles. Done.
- The remaining backlog labelled, so what is accepted work is distinguishable from what is untriaged. Done.

Serves G11. The item stays until the backlog has been checked against the current package once more.

### R28 — Tables that fill the shell, with column behaviour a table author chooses

*delivered in [#253](https://github.com/django-mvp/django-mvp/issues/253) · advances G10, G1*

A table is the page in a data-centric application, and a table rendered into the standard content column wastes most of the screen it is given. A table view now fills the application shell, a table author chooses a column's alignment, width and wrapping behaviour where the column is declared rather than through per-project CSS, and sensible alignment is applied without anyone asking for it.

The table page now ships in its own package, [django-mvp-tables](https://github.com/django-mvp/django-mvp-tables), which builds on this one.

Serves G10, since this is the packaged look around django-tables2 rather than an extension of it, and G1 for the full-width variant of the shell it needed.

## Shipped outside the roadmap

These features were specified and delivered without a roadmap item. Each has a specification in `specs/` with its stories marked delivered, and the decisions behind it are in `docs/adr/`. Finished work is recorded there, not as items added here afterwards.

| Feature | Specification | Decisions |
|---|---|---|
| The Account Center and development sign-in pages | [specs/013-account-center](../specs/013-account-center) | [ADR 0053](adr/0053-every-user-model-carries-preferences.md) |
| Mounted apps | [specs/014-mounted-apps](../specs/014-mounted-apps) | [ADR 0028](adr/0028-a-mounted-app-is-known-by-the-view-its-mount-resolved.md) |
| The installable app | [specs/015-pwa-support](../specs/015-pwa-support) | |
| Site search | [specs/016-site-search](../specs/016-site-search) | [ADR 0042](adr/0042-modelsearch-is-the-supported-search-package.md), [ADR 0043](adr/0043-a-model-kind-narrows-by-primary-key.md) |
| The navigation picker | [specs/017-nav-picker](../specs/017-nav-picker) | |
| Sheets | [specs/018-sheet](../specs/018-sheet) | |
| Row actions | [specs/019-row-actions](../specs/019-row-actions) | [ADR 0046](adr/0046-a-rows-actions-are-declared-once-and-drawn-as-its-menu.md) |
| Reordering a list | [specs/020-reorder-list](../specs/020-reorder-list) | [ADR 0044](adr/0044-reordering-a-row-set-moves-rows-and-writes-order.md), [ADR 0045](adr/0045-reordering-announces-its-start-and-end-on-the-list.md) |
| Branded email | [specs/021-branded-email](../specs/021-branded-email) | [ADR 0040](adr/0040-email-is-styled-through-templates-never-sent.md), [ADR 0041](adr/0041-email-colours-are-read-from-the-theme-stylesheets.md) |
| Error pages | [specs/022-error-pages](../specs/022-error-pages) | |
| Playgrounds | [specs/023-page-playgrounds](../specs/023-page-playgrounds) | [ADR 0050](adr/0050-playgrounds-are-for-documentation-and-change-only-declared-settings.md) |
| The toolbar drawn from the filter form's layout | [specs/024-toolbar-from-filter-layout](../specs/024-toolbar-from-filter-layout) | [ADR 0049](adr/0049-headers-and-footers-are-toolbars.md), [ADR 0051](adr/0051-the-filter-forms-layout-places-each-filter.md) |
| The shell on django-mvp-layout, and one layout for every page title | [specs/001-shell-layout](../specs/001-shell-layout) | [ADR 0048](adr/0048-the-shell-is-a-layout-arranged-by-a-layout-code.md), [ADR 0052](adr/0052-every-page-title-is-drawn-in-one-layout.md) |

## Aspirational goals: v2.0

Genuine wants whose absence never makes the package incomplete.

### R24 — A hosted component gallery

*feature · advances G12, G9*

The gallery from R21, published, so the components can be browsed and copied without installing anything. Comparable libraries in this space lead with exactly this, and it is how most developers decide whether a library covers what they need. The docs deploy is scaffolded and switched off, so the distance from R21 to here is short.

Serves G12, and G9 by giving the documentation somewhere to live.

### R25 — Integrations beyond the packages currently relied on

*multi-feature · advances G13*

Further third-party packages given the same consistent look, chosen as projects and adopters ask for them rather than in advance. R22 is the precondition: the contract has to be written before the set can grow without each addition becoming its own design question.

Serves G13.
