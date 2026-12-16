# FS-003 research

Built from:

- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/003-base-mixin-classes/research.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/004-zero-config-views/research.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/042-page-side-panel/research.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/043-page-title-layouts/research.md

## Core view mixins: document and test them

**Branch**: `003-base-mixin-classes` | **Date**: 2026-05-02

### Decision Log

---

#### 1. `base_template_name` default value and guard behaviour

**Decision**: Change `base_template_name = ""` → `base_template_name = None`. Raise `django.core.exceptions.ImproperlyConfigured` in `get_template_names()` when the attribute is still `None`.

**Rationale**: Mirrors the established Django convention in `TemplateResponseMixin.get_template_names()`, which raises `ImproperlyConfigured` when `template_name` is not set. Every concrete subclass in the project already sets a non-empty value (`"detail_view.html"`, `"list_view.html"`, etc.), so this is a safe tightening with no breaking impact on existing consumers.

**Alternatives considered**:
- Empty string default + silently skip append: permissive but confusing — callers would get incomplete template lists without any indication of misconfiguration.
- Keep empty string + always append: current behaviour; would cause `TemplateDoesNotExist` at render time for any class that forgets to set the attribute, giving a poor developer experience.

---

#### 2. `breadcrumbs` class attribute on `PageMixin`

**Decision**: Add `breadcrumbs: list = []` class attribute to `PageMixin` and change `get_breadcrumbs()` to return `self.breadcrumbs`.

**Rationale**: All other page-level data (`page_title`, `page_subtitle`, `page_icon`, `page_class`) follow a dual pattern: a class attribute for declarative configuration + a `get_*()` method as an override hook. Breadcrumbs previously only had the method, creating an asymmetry. Adding the attribute makes the API consistent and gives developers a one-liner way to set static breadcrumbs without subclassing.

**Alternatives considered**:
- Method-only (status quo): works but is inconsistent and forces a subclass just to set a static list.
- Attribute-only (no method): would remove the override hook, making dynamic breadcrumbs impossible without deep subclassing.

**Risk**: `breadcrumbs = []` is a mutable class attribute. Python shares the default list across all instances. However, `get_breadcrumbs()` returns it by reference and callers only *read* it (they don't mutate it in place), so this is safe. The docstring will note that subclasses wishing to return a computed list should override `get_breadcrumbs()`, not mutate the class attribute.

---

#### 3. Docstring format

**Decision**: Google style throughout (`Args:`, `Returns:`, `Raises:`, `Example:` sections).

**Rationale**: The codebase already uses Google-style `Returns:` sections (visible in existing partial docstrings). Google style is the most readable inline and is natively understood by Pylance/Pyright, producing useful IDE tooltips without additional configuration. Sphinx / reStructuredText is heavier and typically requires a docs build pipeline.

**Alternatives considered**:
- NumPy style: verbose with dashed separators; suited for scientific libraries, not web frameworks.
- reStructuredText: better for generated docs sites but poor inline readability.

---

#### 4. Test file location and naming

**Decision**: `tests/test_views/test_base.py` — new file, mirrors `mvp/views/base.py`.

**Rationale**: The constitution mandates that test structure mirrors the `mvp/` source tree. Existing pattern: `mvp/views/` → `tests/test_views/`. The file `test_base.py` directly mirrors `base.py`.

**Alternatives considered**:
- `tests/test_base_mixins.py` (top-level): doesn't mirror source tree; inconsistent.
- `tests/test_views/test_mixins.py`: acceptable but `test_base.py` is more precise.

---

#### 5. Test approach for mixins (no concrete Django view required)

**Decision**: Use lightweight concrete view stubs in tests — minimal `View` subclasses that mix in `BaseTemplateNameMixin` / `PageMixin` alongside `django.views.generic.TemplateView`. Use `RequestFactory` (not `Client`) to avoid URL routing overhead.

**Rationale**: Mixins have no standalone callable interface; they must be mixed with a concrete Django view. Creating minimal test stubs keeps tests fast, explicit, and isolated from URL configuration. `RequestFactory` produces proper request objects without needing URL routing.

**Alternatives considered**:
- Full `Client` + URL routing: heavier, requires demo URL configuration; unnecessary for unit-testing mixin methods.
- Calling mixin methods directly without a request: not possible for `get_context_data()` which calls `super()` up the MRO.

---

#### 6. `skills/django-mvp/SKILL.md` update scope

**Decision**: Update the skill to document the `breadcrumbs` class attribute on `PageMixin`.

**Rationale**: This is a public API addition (new class attribute on a public mixin). Principle X mandates a skill update in the same PR for any public API change.

**Alternatives considered**:
- Skip: violates Principle X; not acceptable.
- Full docstring rewrite in the skill: over-engineering; the skill only needs to reflect the new attribute.

---

### Summary Table

| # | Decision | Status |
|---|----------|--------|
| 1 | `base_template_name = None` + `ImproperlyConfigured` guard | Resolved |
| 2 | Add `breadcrumbs: list = []` attr; `get_breadcrumbs()` returns `self.breadcrumbs` | Resolved |
| 3 | Google-style docstrings | Resolved |
| 4 | Tests in `tests/test_views/test_base.py` | Resolved |
| 5 | Lightweight view stubs + `RequestFactory` | Resolved |
| 6 | Update `skills/django-mvp/SKILL.md` for breadcrumbs attr | Resolved |

## Zero-config ready-to-use views: the plain page view

**Branch**: `004-zero-config-views` | **Date**: 2026-05-02
**Purpose**: Resolve all unknowns identified in the Technical Context before Phase 1 design.

The research covered both zero-config views. The questions about the home page alone (attribute
naming, the `ImproperlyConfigured` guard for the two templates, and the bundled landing and
dashboard templates) are in FS-012's research. The questions below serve both views.

---

### Research Question 1: Current Implementation State

**Task**: Determine what already exists in `mvp/views/base.py` so the plan builds on rather than duplicates existing work.

**Findings**:

- `MVPTemplateView` = `PageMixin + django.views.generic.TemplateView` — already exists. Satisfies the requirements for a plain layout-aware template view completely. No new class needed.
- `MVPHomeView` = extends `MVPTemplateView` — already exists with:
  - `landing_template = "mvp/landing.html"` (attribute)
  - `dashboard_template = "mvp/dashboard.html"` (attribute)
  - `get_template_names()` that switches on `request.user.is_authenticated`
  - `get_landing_context()` / `get_dashboard_context()` extension hooks
- Both classes are exported from `mvp.views.__init__` via `__all__`.
- `PageMixin` is fully implemented: `page_title`, `page_subtitle`, `page_icon`, `page_class`, `breadcrumbs`, all with getter methods.

**Decision**: Do not rewrite — close the gaps only.

---

### Research Question 4: Public API Naming

**Task**: Confirm that `MVPTemplateView` and `MVPHomeView` are the only acceptable public names for these views, with no shorter aliases.

**Findings**:

The project naming convention uses `MVP*` prefix for all view classes. `MVPTemplateView` and `MVPHomeView` are consistent with this pattern and should be the only public imports.

**Decision**: Export only `MVPTemplateView` and `MVPHomeView` from `mvp/views/__init__.py` in `__all__`. No shorter aliases.

**Alternatives considered**:

- Introduce module-level aliases — rejected; adds confusion about which name is canonical. Users should import the actual class names directly.
- Use shorter names as primary classes — rejected; `MVP*` naming convention is used consistently across the project.

---

### Research Question 6: GET-Only HTTP Method Behaviour

**Task**: Confirm Django's TemplateView already handles FR-011 (GET only, 405 for all other methods).

**Findings**:

`django.views.generic.TemplateView` inherits from `View`. `View.http_method_not_allowed()` returns a `405 Method Not Allowed` response for any method not listed in `http_method_names` that has a corresponding handler. `TemplateView` defines only `get()`. POST, PUT, PATCH, DELETE, etc., return `405` by default.

**Decision**: No additional code needed. FR-011 is already satisfied by the Django base class. Document the behaviour in the contract and quickstart.

---

### Research Question 7: Demo App Integration

**Task**: Determine how to wire both views in the demo app for end-to-end validation.

**Findings**:

`demo/urls.py` already has `path("", MVPDemoView.as_view(template_name="demo/home.html"), name="home")`. The demo's home URL uses a plain `TemplateView` subclass. For this feature, the demo's home URL should be updated to use `MVPHomeView` to demonstrate the dual landing/dashboard pattern. A separate URL (e.g., `/about/`) can demonstrate `MVPTemplateView`.

**Decision**:

- Update demo home URL (`""`) to use `MVPHomeView` with demo-specific `landing_template_name` and `dashboard_template_name`.
- Add a `path("about/", ...)` URL using `MVPTemplateView` with `template_name = "demo/about.html"` and `page_title = "About"`.
- Create minimal `demo/templates/demo/landing.html` and `demo/templates/demo/dashboard.html` templates that extend the bundled `mvp/landing.html` and `mvp/dashboard.html` respectively, overriding `{% block page.content %}` with demo-specific content.

---

### Summary: All NEEDS CLARIFICATION Resolved

| # | Question | Decision |
|---|----------|----------|
| 1 | Current implementation state | Both views exist; close gaps only |
| 2 | Attribute naming | Rename to `_name` suffix: `landing_template_name`, `dashboard_template_name` |
| 3 | ImproperlyConfigured guard | Raise in `get_template_names()` when selected template attribute is `None` |
| 4 | Public API naming | Use only `MVPTemplateView` and `MVPHomeView`; no shorter aliases |
| 5 | Bundled templates | Extend `page_view.html`; use `hero_content` for landing, `request.user` for dashboard |
| 6 | HTTP method constraint | Already handled by Django's TemplateView base; no new code needed |
| 7 | Demo app integration | Update demo home URL; add `/about/`; create demo-specific template overrides |

## A side panel beside a page's content

Read against `origin/main` at `17788c4` (2026-10-21), after the shell's drawer selectors were scoped
to the shell's own drawer (#567), and against the approved prototype on `sketch/page-side`.

### Planning notes, answered

**Alpine components with real behaviour live in their own module.** Adopted. The panel's open,
close, focus, Escape, containment and widen-to-close handling becomes `Alpine.data("mvpPageSide")`
and the button `Alpine.data("mvpPageSideToggle")`, both in `assets/js/page_side.js`, registered
from `assets/js/index.js` before `Alpine.start()`, as `layout.js` is. The templates pass
configuration only. The bundle is rebuilt with `invoke build-js` (Article XV).

**The prototype is the starting point.** Adopted. Its markup, classes, copy and the stylesheet
rules Sam approved are kept. Everything behind them is rebuilt test-first, and every item under
"What the sketch faked" is a task (plan, *Sketch debt*).

**The drawer stays inside the panel; the shell's nested-drawer selectors are a defect of their own.**
Adopted. #567 already scoped `is-drawer-open`, `is-drawer-close` and the `.mvp-page-fill` rules to
the shell's own drawer (`[data-mvp-breakpoint] > .drawer-content`), and
`tests/test_components/test_nested_drawers_e2e.py` guards it. Nothing is left in the way; this
feature adds a nested-panel case to that test rather than fixing anything.

**`breakpoint=False`, not `"never"`.** Adopted. The panel writes `data-mvp-side-breakpoint` only when
`breakpoint` is truthy, so a panel with `False` matches no column rule and is a drawer at every
width.

**List panel fields join the toolbar's form through the `form` attribute, set by the view.**
Adopted. `FilterContextMixin` sets `widget.attrs["form"] = "filterForm"` on every panel field's
widget. Django deep-copies each field and its widget per form instance (`BaseForm.__init__`,
`Field.__deepcopy__`), so this never leaks between requests; `get_toolbar_field()` already sets
widget attributes the same way. A `MultiWidget` (a range filter) hands its `attrs` to every
sub-widget (`django/forms/widgets.py`, `MultiWidget.get_context`), and a choice widget to every
option, so a range or a set of checkboxes joins too. A Tom Select control keeps its original
`<select>`, which carries the attribute and is what submits. `list_view.js` reads `form.elements`,
which includes form-associated controls outside the form. This supersedes FS-005's note that every
field sits inside the form.

**`drawer-end` shrinks the panel in a column; keep the stretch.** Adopted, as the prototype has it.

**Focus moves into the drawer once it is visible; `inert` for containment.** Adopted. On open, every
sibling of every ancestor of the panel up to `<body>` is made `inert`, and exactly those are released
on close or when the component is destroyed (a list swap replaces the panel). Focus waits for the
drawer side's computed `visibility` to be `visible`, as the prototype found.

**Find a cleaner seam than searching the rendered slot.** Adopted, partly. The layout still has to
learn the side from the panel, because the panel carries its own configuration (FR-001) and a Cotton
slot reaches the layout as rendered HTML. Instead of a substring test over the whole slot, a
template filter reads one attribute off the slot's **first element** with the standard library's
`html.parser`. A string inside the panel's content (a code sample showing the attribute) can no
longer move it. Alternatives rejected: a `position` attribute on the layout too (two places to keep
in step, and FR-001's one component), CSS `order` (breaks FR-006's reading order), drawing the slot
twice (duplicate ids).

### What the prototype faked, and how it is met

| Faked | Met by |
|---|---|
| List panel is a demo template with a second form copying toolbar values | `list_view.html` and `table_view.html` draw `<c-mvp.page.list.filters.panel>`; its fields carry `form="filterForm"` |
| Layout finds the side by substring search | `root_attr` filter on the slot's first element |
| Drawer behaviour inline in `x-data` | `assets/js/page_side.js` |
| No focus containment; open drawer survives widening | `inert` walk; `matchMedia` change closes it |
| Column scroller not focusable or named | the panel's `<aside>` is the scroller, `tabindex="0"`, named by its heading (ADR 0013) |
| Filled pages not handled | `.mvp-page-fill .mvp-page-layout` rules: full-height grid, no stick |
| No `breakpoint=False` | as above |
| No tests, docs, reference entry, changelog | tasks in every story |

### The list region and the panel

A list page's htmx swap replaces `#mvp-list` only (`hx-select`), and the panel sits outside it,
beside the content. After a swap the panel's clear link (present only when a panel filter is
applied, and keeping the toolbar's current values) is stale. Every element that issues the swap —
the filter form, the chips, the pager, the empty state's Clear all, and the panel's own clear link —
also carries `hx-select-oob="#<panel id>"`, so the panel is replaced from the same response.
`mvp/partial.html` already renders the whole `content` block, so the panel is in the response.
The panel's id is a view attribute, `filter_panel_id = "filters"`, beside `list_region_id`, because
three templates and the toggle have to name it.

A swap while the drawer is open replaces the open panel with a closed one. The old component's
`destroy()` releases the `inert` it set. Focus goes where it goes today when the filter modal's
Apply swaps the region: the swapped content. Parity, recorded in `decisions.md`.

The FS-005 "put the modal's fields back on close" handler in `list_view.js` goes with the modal.
Under FR-017 a value set in the panel and not yet applied is sent with the next toolbar change, by
design.

### The table page

`table_view.html` overrides `content` and draws a filled page (`<c-mvp.page fill>`), with its own
toolbar holding the title, so `page_view.html`'s side block never reaches it. It declares its own
`page.side` block and lays out with `<c-mvp.page.layout>` inside `<c-mvp.page.content gap="0">`: the
default slot is the region (header, toolbar, table, pager); the header slot is empty. FR-011's rules
make the grid fill the page's height with the panel as a full-height, non-sticky, scrolling column.
The existing filled-page flex chain (ADR 0015) continues through `.mvp-page-main`.

### Naming

- `<c-mvp.page.side>` — the side panel; `<c-mvp.page.side.toggle>` — its button;
  `<c-mvp.page.layout>` — the page layout (the prototype's names; CONTEXT.md gains "Side panel",
  "Panel button", "Page layout").
- `<c-mvp.page.list.filters.panel>` replaces `<c-mvp.page.list.filters.modal>`. "Filter panel"
  replaces "Filter modal" in CONTEXT.md.
- Context keys `modal_fields`, `modal_applied_count`, `clear_modal_url` are renamed
  `panel_fields`, `panel_applied_count`, `clear_panel_url`. A pre-1.0 rename recorded in the
  CHANGELOG (Article XVI); keeping "modal" would name a thing that no longer exists.
- View attributes: `filter_panel_attrs` (Article XVIII, default
  `{"position": "start", "align": "content"}`, replaced not merged) and `filter_panel_id`.
- The table toolbar's existing `page.panel` block (its filter row) keeps its name; it is a row of
  the toolbar, unrelated.

### Header height

`assets/js/header_height.js` from the prototype: a `ResizeObserver` on `.mvp-header` writes
`--mvp-header-height` on `:root`, `0px` when the header's computed position is not `sticky`. One
change: with no `.mvp-header` on the page (the entrance pages) it writes `0px` instead of leaving the
`4rem` fallback. `html { scroll-padding-top: var(--mvp-header-height) }` makes the browser's own
scroll to an anchor and to a focused control clear the header (FR-019; CSSOM View applies the
scroll-padding to every scroll-into-view). ADR 0014 governs sizes reaching markup; this value is set
on the document's style by script and never written into a template.

### Breakpoints

Tailwind v4's defaults, which the stylesheet already uses: `lg` 64rem, `xl` 80rem, `2xl` 96rem. The
stylesheet writes one static rule per value (ADR 0021). The script needs the same widths only to
close an open drawer on widening; it maps the three names to `(min-width: …rem)` queries.

### What already exists

```
side block in page_view.html            · 1, needed · FR-001
side panel component                    · 7, new    · searched mvp/templates/cotton, daisy-cotton 0.2 (c-drawer)
drawer markup inside the panel          · 7, new    · daisy-cotton c-drawer (site-packages/daisy_cotton/templates/cotton/drawer/index.html) puts its checkbox in the tab order with its own label and has no hook to take it out; daisyUI's drawer classes are used as they are
panel button                            · 7, new    · daisy-cotton c-drawer.button is a <label> for the checkbox; the panel needs a real button that reports aria-expanded
page layout component                   · 7, new    · nothing in mvp/templates/cotton/mvp/page lays out a side column
empty-slot test                         · 2, repo   · mvp/templatetags/mvp.py slot_is_empty
first element's attribute               · 4, stdlib · html.parser.HTMLParser
list filter panel component             · 2, repo   · replaces cotton/mvp/page/list/filters/modal.html; fields drawn with crispy's as_crispy_field as the modal did
panel fields, count, clear URL          · 2, repo   · FilterContextMixin.get_context_data (modal_* today)
fields joining the form                 · 5, browser · the form attribute
region refresh of the panel             · 3, package · htmx hx-select-oob (htmx.org 2.0.10)
focus containment                       · 5, browser · the inert attribute
close on widening                       · 5, browser · window.matchMedia
focus into view under the header        · 5, browser · scroll-padding-top
header height                           · 5, browser · ResizeObserver; script kept from the prototype
Alpine registration                     · 2, repo   · assets/js/layout.js pattern
scrollable region rule                  · 2, repo   · ADR 0013
filled page height chain                · 2, repo   · mvp/tailwind/base.css .mvp-page-fill rules, ADR 0015
view attribute dict                     · 2, repo   · Article XVIII, related_objects_attrs precedent
```

### Baseline

The full local check on the branch after the rebase: lint, types, build, conformance and docs green;
1853 tests pass. Four browser tests in `tests/test_views/test_error.py::TestErrorPagesAccessibilityE2E`
fail here because their browser cannot fetch axe-core from a CDN through this machine's proxy. CI on
`main` at `17788c4` is green, so they are environmental, not this feature's.

## Page titles share one set of arguments and a choice of layouts

Done after the sketch was approved, against main at `f75475ff`. The approved templates, markup and
copy are kept; everything behind them is rebuilt test-first.

### Planning notes, answered

**Follow daisy-cotton-ext's heroes.** Adopted for the vocabulary and the look. The arguments are
eyebrow, title, lead and actions, the names the three hero layouts share. The eyebrow and lead
classes copy daisy-cotton-ext's `<c-heading>` (`daisy_cotton_ext/templates/cotton/heading/index.html`),
including its `text-base-content/80` contrast floor. **Not adopted:** calling `<c-heading>` or the
hero components themselves. daisy-cotton-ext is a development dependency of django-mvp only
(`pyproject.toml`, `[dependency-groups].dev`), so a shipped template cannot use it. The heroes'
`level`, `invert`, `size`, `announcement`, `footnote` and `media` are left out, as the spec says.

**Every part has a block as well as a view attribute.** Adopted. Each argument has a view
attribute, a `get_*()` method and a block: `page.eyebrow`, `page.heading`, `page.lead`,
`page.actions` and `page.info`, nested in `page.title`.

**One attribute per part, or one dictionary?** Adopted as settled at intake. One attribute and one
method per part, and one method, `get_page_title_args()`, that gathers them into a dict. The page
context carries that dict as `page.title_args`, and every block in the page templates reads its
default from it, so overriding the one method changes what every page draws. The component itself
takes one attribute or slot per argument, not the dict: the page templates fill every slot, so a
dict passed alongside would never be read. Adding an argument later still adds a block to each
page template, because FR-005 gives every argument a block of its own and Django blocks cannot be
shared through an include; recorded in `decisions.md`.

**No deprecations.** Adopted. `page_subtitle`, `get_page_subtitle()`, `page.subtitle` and the
component's `subtitle` attribute are removed and nothing warns. The CHANGELOG's Unreleased section
says so under a breaking-change heading.

### What the sketch needs, and how each is met

| Need | How |
|---|---|
| A page type on every view | `PageMixin.page_type = "page"`, overridden by `MVPFormBase` (`form`), `MVPDeleteView` (`delete`), `MVPDetailView` (`detail`), `MVPListViewMixin` (`list`) and `MVPTableViewMixin` (`table`). Built in the sketch; kept |
| Layout resolution | `get_page_title_layout()`: the view's `page_title_layout`, else `MVP_CONFIG["page_title"]["layout"]`, a string for every page or a dict by page type. A dict the project gives is deep-merged with the defaults by the existing `mergedeep` call, so naming one page type leaves the others at their defaults |
| An unknown name fails loudly (FR-012) | A function in `mvp/utils.py` turns a layout name into its component name. A shipped name maps to `mvp.page.title.<name>`; any other name must resolve to a Cotton template, probed with Django's `select_template` on the four candidates Cotton itself tries (`django_cotton/templatetags/_component.py:449-464`). Otherwise it raises `ImproperlyConfigured` naming the value. The view calls it and adds its own class name to the message |
| The setting fails at startup | A system check in `mvp/checks.py`, `mvp.E003`, runs the same function over every value in the setting |
| Arguments as one group (FR-003) | `get_page_title_args()` and `page.title_args`, which every block's default reads |
| The table page's summary outside `page.title` | Kept from the sketch. The summary is in the toolbar's own title slot, so the heading can move above the bar without it |
| View actions before the package's own | `page.actions` defaults to the view's actions. `detail_view.html` calls `{{ block.super }}` before Edit and Delete; `list_view.html` and `table_view.html` draw them before Add |
| A project's own component, by name | The same resolver; `<c-component is>` draws it |

The sketch's demo-only `?title_layout=` mixin stays in the demo, because it is how the Page Title
page shows every layout on every page type. It is in `demo/views.py` and is never shipped.

### Unknowns settled

- **Telling an emptied block from an argument with no block.** Not needed. Every page template
  fills every slot from a block whose default is the view's value, so an emptied block reaches the
  component as an empty slot and draws nothing (FR-005). In django-cotton 2.8 a declared name with
  no default and no value is absent from the component's state; it reads as `None` only under
  `only`, and otherwise falls through to the caller's context (`_vars.py:104-106`,
  `_component.py:322-332`). So the dispatcher gives every name an empty default, which shadows the
  caller's context (`_vars.py:100-102`).
- **Direct callers.** `<c-mvp.page.title title=… lead=… info=… layout=…>` keeps working with plain
  attributes. `inline_actions` with no `layout` picks `inline`. Attributes the component does not
  declare reach the layout's root through `:attrs`.
- **The table page's toolbar.** `<c-mvp.page.table.toolbar>` gains a `heading` slot and a
  `heading_above` flag, as sketched. Compact draws the heading at the start of the bar; any other
  layout draws it above the bar, inside the same band.
- **Empty title.** No `<h1>` is drawn. The info trigger is still drawn when there is info text,
  as the spec's edge case says.

### What already exists

| New piece | Where the search stopped |
|---|---|
| Per-argument attributes and methods | 2, this repo: the `page_info` / `get_page_info()` pattern in `PageMixin` |
| Picking a layout component by name | 3, django-cotton: `<c-component is>`, already used in `cotton/app/navbar.html` and `cotton/mvp/page/list/actions/index.html` |
| Deciding whether a slot is empty | 2, this repo: the `slot_is_empty` filter in `mvp/templatetags/mvp.py` |
| Drawing an action from a dict | 3, daisy-cotton: `<c-button :attrs="…">`, as `cotton/mvp/page/info.html` draws `page_info_actions` |
| Merging a partial setting with the defaults | 2, this repo: the `mergedeep.merge` call in `mvp/config.py` |
| Checking a component template exists | 4, Django: `django.template.loader.select_template` on Cotton's candidate paths |
| A startup check on a setting | 2, this repo: `mvp/checks.py`, registered in `mvp/apps.py` |
| The four layout templates | 7, new code: no layout of this shape exists in the repo, daisy-cotton or Django |
| The dispatcher's choice between a slot and an attribute | 7, new code: a few template lines in `cotton/mvp/page/title/index.html` |
| The table toolbar's `heading` slot and `heading_above` | 7, new code: two lines in `cotton/mvp/page/table/toolbar.html` |
| The name-to-component resolver and its error | 7, new code: a few lines in `mvp/utils.py` |

### Documentation to update

- `docs/views.md`: the page attributes (`page_eyebrow`, `page_lead`, `page_actions`,
  `page_title_layout`, `get_page_title_args()`), and the two places that mention the subtitle.
- `docs/layout.md`: a "Page title" section with the layouts, the setting, the blocks and a
  project's own layout, and the block tables that mention the subtitle.
- `docs/configuration.md`: `MVP_CONFIG["page_title"]`.
- `docs/components.md`: `c-mvp.page.title` and its layouts.
- `docs/integrations.md`: the table page's `page.title` row.
- `CONTEXT.md`: page title, title, eyebrow, lead, page actions, title layout.
- `CHANGELOG.md`: the feature and the breaking rename, under Unreleased.
