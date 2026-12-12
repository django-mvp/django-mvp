# Tasks: Toolbar from the filter form's layout (FS-024)

Tests come first in each task. No leading-underscore names. Line length 88. Built files
(`mvp/static/css/django-mvp.css`, `mvp/static/js/django-mvp.js`) are rebuilt with
`npm run build:css` and `npm run build:js` and committed with the change that needs them.

## Phase 1: Foundation

- [x] T001 Require `django-mvp-forms[timezone]>=0.12.0,<0.13` in `pyproject.toml` and lock it (`uv lock --upgrade-package django-mvp-forms`).

## Phase 2: User Story 3 — A developer puts a row that scrolls sideways anywhere (P2)

Built first: the toolbar's filter row is made of it.

### Group 1: The scroller

- [ ] T002 [US3] Component tests then `mvp/templates/cotton/mvp/scroller.html`, ported from the prototype branch without `wrap` and without its inline `<style>` and `<script>`: one `div.mvp-scroller.mvp-scroller-gap-<gap>` with `class` and `attrs` passed through, `gap` 1 to 4 defaulting to 2, `@description`, `@prop` and `@slot` annotations (FR-018, US-3 scenario 1).
- [ ] T003 [US3] `mvp/tailwind/scroller.css`, imported by `mvp/tailwind/index.css`: the prototype's rules (no scroll bar, items `flex: none`, the mask with `--fade-start`/`--fade-end` at most 1.25rem, `@property`, the keyframes and the `@supports (animation-timeline: scroll())` block), without the wrap rule. A test reads the built stylesheet for the selectors and that the scroller sets no `transition` (US-3 scenario 4). Rebuild and commit the CSS.
- [ ] T004 [US3] `assets/js/scroller.js`, imported by `assets/js/index.js`: the prototype's fallback that sets the fades on scroll, resize, load and `htmx:afterSettle`, skipped where scroll-driven animations exist and run once. Rebuild and commit the bundle.
- [ ] T005 [US3] Browser tests on a test page with a narrow container: items on one line keeping their widths, the row scrolls, no scroll bar takes height, the fades at the start, middle and end and none when the items fit, a `<c-mvp.dropdown>` menu and a django-mvp-forms toolbar dropdown inside it drawn whole (US-3 scenarios 1 to 3; SC-005 at 390 and 1280 px).
- [ ] T006 [US3] `<c-mvp.scroller>` in `docs/components.md`: what it is for, its props, the fades, the note on focus for non-focusable items, an example; `CHANGELOG.md` "Added" entry (FR-019).

## Phase 3: User Story 1 — A developer arranges the toolbar and the filter panel in the filter form's layout (P1)

### Group 2: Placement and drawing

- [ ] T007 [US1] Tests then `filter_layout`, `toolbar_collapsible = True`, `toolbar_wrap = False` on `MVPListViewMixin` with their docstring entries, and `get_filter_layout(filterset)` in `mvp/views/list.py`: the helper's layout, else `filter_layout`, else `None`; both given, the form's wins (US-1 scenario 5; FR-001).
- [ ] T008 [US1] Tests then `layout_without(obj, names)` and `get_filter_placement(filterset, layout)`: top-level `ToolbarItem`s in order, nested ones left to the panel, search and sort taken out everywhere, an emptied toolbar object dropped, the panel's layout followed by every unmentioned field, `dropped_filters` skipped, and `ImproperlyConfigured` naming the view, the field and the reason for an unknown name, a field in two toolbar objects, and a field in a toolbar object and the panel (US-1 scenarios 1 to 4 and 6; edge cases 1, 2; FR-002, FR-003, FR-004, FR-006; SC-002).
- [ ] T009 [US1] Tests then `{% mvp_filter_layout layout form %}` in `mvp/templatetags/mvp.py`: draws a `Layout` or one layout object against the form with the template's context, with no `<form>` tag; a test in `tests/test_templatetags.py`.
- [ ] T010 [US1] Tests then the context in `get_context_data()`: with a layout `toolbar_items`, `toolbar_search`, `toolbar_sort`, `panel_layout`, `panel_fields` with `form="filterForm"` on their widgets before drawing, the panel counts and clear URL as today; with none, today's `toolbar_fields` and `toolbar_sort` plus `toolbar_search`; always `toolbar_collapsible`, `toolbar_wrap`, `toolbar_applied`, `filter_row`. Deprecation warnings: ignored with a layout, deprecated without, none when `toolbar_filters` is empty (US-1 scenarios 7, 8; FR-005, FR-007, FR-008).
- [ ] T011 [US1] Tests then `panel.html` with `layout` and `form` props: given a layout it draws it with the tag (a `Fieldset` keeps its legend), else `fields` as today; no fields, no panel (US-1 scenarios 1, 2, 3; FR-003, FR-005). Docstring of `FilterContextMixin` updated. The panel's two rows in `docs/components.md` gain `layout` and `form`.
- [ ] T012 [US1] `docs/views.md`: "Choosing which filters go in the toolbar" rewritten around the layout (`ToolbarInline`, `ToolbarDropdown`, the panel, search and sort, `filter_layout`, the errors), the old `toolbar_filters` text reduced to a deprecated section that names the layout objects to use; `{% mvp_filter_layout %}` for a template that overrides `page.filters`; `CHANGELOG.md` "Added" and "Deprecated" entries (FR-012).

### Group 3: The toolbar's rows

- [ ] T013 [US1] Tests then `mvp/tailwind/list_toolbar.css`, imported by `index.css`: the prototype's `.mvp-list-toolbar-bare` rules unchanged in value (the first row on a phone, one row from 48rem with the search at 20rem, the collapsed row, reduced motion), and `toolbar.html` drawing `mvp-list-toolbar-bare` in place of its utility classes when `bare`. Rebuild and commit the CSS.
- [ ] T014 [US1] Tests then `list_view.html`, ported from the prototype: the search wrapper, the filter row `#<region>-filter-row` with `<c-mvp.scroller>` or, with `toolbar_wrap`, a plain wrapping row; the layout's items drawn with the tag, or today's fields with `<c-mvp.page.list.filters.field>`; More (`<c-mvp.page.side.toggle>`, the applied panel count) last when the panel has fields; `data-collapsed` when collapsible and nothing in the row is applied; no filter row when it would be empty (US-1 scenarios 1, 9, 10; FR-014, FR-015, FR-017).
- [ ] T015 [US1] Tests then `page.controls`: the sort, then the row's button (`md:hidden`, `data-mvp-filter-row-toggle`, `aria-controls`, `aria-expanded`, the applied count, a "Filters" name for screen readers) when the row exists and is collapsible; the panel's own button when there is no filter row and the panel has fields; neither when `toolbar_collapsible` is false and the row exists (US-1 scenario 9; FR-015, FR-016).
- [ ] T016 [US1] `docs/views.md`: the toolbar's rows on a phone and a wide screen, More, `toolbar_collapsible`, `toolbar_wrap` (FR-019); `CHANGELOG.md` "Changed" entry for the toolbar's rows.

### Group 4: The demo

- [ ] T017 [US1] Tests then the demo's product list on a layout: a filter form for `ProductFilter` with featured inline, Status and Category as dropdowns and the rest in the panel, and no `toolbar_filters` on `ProductListView` (FR-013).
- [ ] T018 [US1] Tests then the list playground: the Filters presets become filtersets with layouts (Both, Inline, Dropdowns with enough to scroll, Panel only, None), and two toggles, Collapsible filter row (on, the view's default) and Wrap toolbar filters; the code the playground writes names each preset's filterset class. Existing playground tests updated.

## Phase 4: User Story 2 — A visitor filters a list from a toolbar arranged by a layout (P1)

### Group 5: Behaviour

- [ ] T019 [US2] `mvp/static/js/list_view.js`: a `change` listener that submits the filter form for a change inside `.mvp-toolbar-inline`, except text-like inputs; a click listener on `[data-mvp-filter-row-toggle]` that flips the row's `data-collapsed` and the button's `aria-expanded`. Header comment updated (FR-009, FR-016).
- [ ] T020 [US2] Browser tests on a test view with a layout of one inline select, one inline text field, one dropdown holding two fields and one panel field: each change updates the list without a page load and the address carries the value; Enter in the text field; Apply in the dropdown and its dot; chips for toolbar and panel values and removing one; the panel's Apply sends an unapplied inline value; at 390 px the panel's fields are in the dialog and the toolbar's stay; a field in error shows it (US-2 scenarios 1 to 7; SC-004).
- [ ] T021 [US2] Browser tests at 390 and 1280 px: the first row holds search, sort and the filter button; the row is closed unless one of its filters is applied; the button opens and closes it with `aria-expanded` and the count; the row scrolls and the search and sort stay put; More opens the panel with its count; a panel-only list has no filter row and its filter button opens the panel; from 1280 px one row, the row always shown, the button hidden; the page never scrolls sideways (US-2 scenarios 8 to 13; SC-005).
- [ ] T022 [US2] `docs/views.md`: how a visitor uses the toolbar (inline fields apply on change, text on Enter, dropdowns on Apply, the filter row's button on a phone, More) (FR-012).

## Review fixes
