# Tasks: Toolbar from the filter form's layout (FS-024)

Tests come first in each task. No leading-underscore names. Line length 88. Built files
(`mvp/static/css/django-mvp.css` with its `django-mvp.css.br`, and `mvp/static/js/django-mvp.js`)
are rebuilt with `uv run invoke build-stylesheet` and `uv run invoke build-js` and committed with
the change that needs them. Stories run one after another, US3 then US1 then US2: US1 draws the
filter row's button that US2 wires, and both rebuild the stylesheet.

## Phase 1: Foundation

- [x] T001 Require `django-mvp-forms[timezone]>=0.12.0,<0.13` in `pyproject.toml` and lock it (`uv lock --upgrade-package django-mvp-forms`).

## Phase 2: User Story 3 — A developer puts a row that scrolls sideways anywhere (P2)

Built first: the toolbar's filter row is made of it.

### Group 1: The scroller

- [x] T002 [US3] Component tests then `mvp/templates/cotton/mvp/scroller.html`, ported from the prototype branch without `wrap` and without its inline `<style>` and `<script>`: one `div.mvp-scroller.mvp-scroller-gap-<gap>` with `class` and `attrs` passed through, `gap` 1 to 4 defaulting to 2, `@description`, `@prop` and `@slot` annotations (FR-018, US-3 scenario 1).
- [x] T003 [US3] `mvp/tailwind/scroller.css`, imported by `mvp/tailwind/index.css`: the prototype's rules (no scroll bar, items `flex: none`, the mask with `--fade-start`/`--fade-end` at most 1.25rem, `@property`, the keyframes and the `@supports (animation-timeline: scroll())` block), without the wrap rule. A test reads the built stylesheet for the selectors and that the scroller sets no `transition` (US-3 scenario 4). Rebuild and commit the CSS.
- [x] T004 [US3] `assets/js/scroller.js`, imported by `assets/js/index.js`: the prototype's fallback that sets the fades on scroll, resize, load and `htmx:afterSettle`, skipped where scroll-driven animations exist and run once. Rebuild and commit the bundle.
- [x] T005 [US3] Browser tests on a test page with a narrow container: items on one line keeping their widths, the row scrolls, no scroll bar takes height, the fades at the start, middle and end and none when the items fit, a `<c-mvp.dropdown>` menu and a django-mvp-forms toolbar dropdown inside it drawn whole (US-3 scenarios 1 to 3; SC-005 at 390 and 1280 px).
- [x] T006 [US3] `<c-mvp.scroller>` in `docs/components.md`: what it is for, its props, the fades, the note on focus for non-focusable items, an example; `CHANGELOG.md` "Added" entry (FR-019).

## Phase 3: User Story 1 — A developer arranges the toolbar and the filter panel in the filter form's layout (P1)

### Group 2: Placement and drawing

- [x] T007 [US1] Tests then `filter_layout`, `toolbar_collapsible = True`, `toolbar_wrap = False` on `MVPListViewMixin` with their docstring entries, and `get_filter_layout(filterset)` in `mvp/views/list.py`: the helper's layout, else `filter_layout`, else `None`; both given, the form's wins (US-1 scenario 5; FR-001).
- [x] T008 [US1] Tests then `layout_without(obj, names)` and `get_filter_placement(filterset, layout)`: top-level `ToolbarItem`s in order, nested ones left to the panel, search and sort taken out everywhere, an emptied toolbar object dropped, the panel's layout followed by every unmentioned field, `dropped_filters` skipped, and `ImproperlyConfigured` naming the view, the field and the reason for an unknown name, and for any name the layout holds more than once (one count over every `Pointer.name` from `layout.get_field_names()`: two toolbar objects, a toolbar object and the panel, twice in the panel, twice in one toolbar object) (US-1 scenarios 1 to 4 and 6; edge cases 1, 2; FR-002, FR-003, FR-004, FR-006; SC-002).
- [x] T009 [US1] Tests then `{% mvp_filter_layout layout form %}` in `mvp/templatetags/mvp.py`: draws a `Layout` or one layout object against the form with the template's context, with no `<form>` tag; tests in `tests/test_templatetags.py`, which mirrors `mvp/templatetags/mvp.py`.
- [x] T010 [US1] Tests then the context in `get_context_data()`: with a layout `toolbar_items`, `toolbar_search`, `toolbar_sort`, `panel_layout`, `panel_fields` with `form="filterForm"` on their widgets before drawing, the panel counts and clear URL as today; with none, today's `toolbar_fields` and `toolbar_sort` plus `toolbar_search`; always `toolbar_collapsible`, `toolbar_wrap`, `toolbar_applied`, `filter_row`. Deprecation warnings, as `mvp.warnings.MVPDeprecationWarning` (tests use `pytest.warns(MVPDeprecationWarning)`): ignored with a layout, deprecated without, none when `toolbar_filters` is empty (US-1 scenarios 7, 8; FR-005, FR-007, FR-008).
- [x] T011 [US1] Tests then `panel.html` with `layout` and `form` props: given a layout it draws it with the tag (a `Fieldset` keeps its legend), else `fields` as today; no fields, no panel (US-1 scenarios 1, 2, 3; FR-003, FR-005). Docstring of `FilterContextMixin` updated. The panel's two rows in `docs/components.md` gain `layout` and `form`.
- [x] T012 [US1] `docs/views.md`: "Choosing which filters go in the toolbar" rewritten around the layout (`ToolbarInline`, `ToolbarDropdown`, the panel, search and sort, `filter_layout`, the errors), the old `toolbar_filters` text reduced to a deprecated section that names the layout objects to use; `{% mvp_filter_layout %}` for a template that overrides `page.filters`; the "Toolbar" and "Toolbar filter" entries in `CONTEXT.md` rewritten for the layout; `CHANGELOG.md` "Added" and "Deprecated" entries (FR-012).

### Group 3: The toolbar's rows

- [x] T013 [US1] Tests then `mvp/tailwind/list_toolbar.css`, imported by `index.css`: the prototype's `.mvp-list-toolbar-bare` rules unchanged in value (the first row on a phone, one row from 48rem with the search at 20rem, the collapsed row, reduced motion), and `toolbar.html` drawing `mvp-list-toolbar-bare` in place of its utility classes when `bare`; the `bare` example in `docs/components.md` updated. Rebuild and commit the CSS.
- [x] T014 [US1] Tests then `list_view.html`, ported from the prototype: the search wrapper, the filter row `#<region>-filter-row` with `<c-mvp.scroller>` or, with `toolbar_wrap`, a plain wrapping row; the layout's items drawn with the tag, or today's fields with `<c-mvp.page.list.filters.field>`; More (`<c-mvp.page.side.toggle>`, the applied panel count) last when the panel has fields; `data-collapsed` when collapsible and nothing in the row is applied; no filter row when it would be empty. Test-client assertions cover what the server draws: the source order search, filter row, sort (FR-004); the row drawn closed with nothing in it applied and open with one applied; a panel-only list with no filter row; a toolbar field in error drawn in error inline and on its dropdown button (US-1 scenarios 1, 9, 10; US-2 scenarios 7, 8, 12; FR-011, FR-014, FR-015, FR-017).
- [x] T015 [US1] Tests then `page.controls`: the sort, then the row's button (`md:hidden`, `data-mvp-filter-row-toggle`, `aria-controls`, `aria-expanded`, the applied count, a "Filters" name for screen readers) when the row exists and is collapsible; the panel's own button when there is no filter row and the panel has fields; neither when `toolbar_collapsible` is false and the row exists. The click handler in `mvp/static/js/list_view.js` on `[data-mvp-filter-row-toggle]` that flips the row's `data-collapsed` and the button's `aria-expanded`. The two `TestTheFiltersButtonOnAPhone` tests and `test_applying_from_an_open_drawer_leaves_it_closed_and_nothing_inert` are rewritten onto the row's button and More here, since this task changes what they drive (US-1 scenario 9; FR-015, FR-016).
- [x] T016 [US1] `docs/views.md`: the toolbar's rows on a phone and a wide screen, More, `toolbar_collapsible`, `toolbar_wrap` (FR-019); `CHANGELOG.md` "Changed" entry for the toolbar's rows.

### Group 4: The demo

- [x] T017 [US1] Tests then the demo's product list on a layout: a filter form for `ProductFilter` with featured inline, Status and Category as dropdowns and the rest in the panel, and no `toolbar_filters` on `ProductListView` (FR-013). The browser tests in `tests/test_list_filters_e2e.py` that drive the old compact controls on `/products/` keep their behaviour by moving to a test-only list view that keeps `toolbar_filters` with a filterset that has no layout, as the table in `plan.md` lists. They become the browser cover of the no-layout path (FR-007).
- [x] T018 [US1] Tests then the list playground: the Filters presets become filtersets with layouts (Both, Inline, Dropdowns with enough to scroll, Panel only, None), and two toggles, Collapsible filter row (on, the view's default) and Wrap toolbar filters; the code the playground writes names each preset's filterset class. Existing playground tests updated.

## Phase 4: User Story 2 — A visitor filters a list from a toolbar arranged by a layout (P1)

### Group 5: Behaviour

- [x] T019 [US2] `mvp/static/js/list_view.js`: a `change` listener that submits the filter form for a change inside `.mvp-toolbar-inline`, except text-like inputs. Header comment updated (FR-009).
- [x] T020 [US2] Browser tests on a test view with a layout of one inline select, one inline text field, one dropdown holding two fields and one panel field: each change updates the list without a page load and the address carries the value; Enter in the text field; Apply in the dropdown and its dot; chips for toolbar and panel values and removing one; the panel's Apply sends an unapplied inline value; at 390 px the panel's fields are in the dialog and the toolbar's stay; (US-2 scenarios 1 to 6; SC-004). A field in error is covered in T014.
- [x] T021 [US2] Browser tests at 390 and 1280 px: the first row holds search, sort and the filter button side by side; the button opens and closes the row with `aria-expanded` and the count; the row scrolls and the search and sort stay put; More opens the panel with its count; a panel-only list's filter button opens the panel; from 1280 px one row, the row always shown, the button hidden; the page never scrolls sideways (US-2 scenarios 8 to 13; SC-005).
- [x] T022 [US2] `docs/views.md`: how a visitor uses the toolbar (inline fields apply on change, text on Enter, dropdowns on Apply, the filter row's button on a phone, More) (FR-012).

## Review fixes

- [x] T023 [US1] Mutation pass over the rendered toolbar and panel: each conditional broken once and its test seen to fail.
- [x] T024 [US1] A layout holding a piece with no field (an `HTML` block, a `Submit`) is placed in the panel instead of failing.
- [x] T025 [US1] A toolbar field in error counts toward the filter row's applied count, so the row is drawn open and its error shows (FR-011).
- [x] T026 [US2] A date or time inline field applies on Enter, not while it is typed; the text-field browser test reads a submit count instead of waiting.
- [x] T027 [US1] One django-mvp-forms minimum in the changelog, the unused quick filter removed from the demo, `strip_names` documented.
