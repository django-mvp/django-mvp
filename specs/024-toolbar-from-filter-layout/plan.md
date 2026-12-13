# Implementation plan: Toolbar from the filter form's layout (FS-024)

**Branch**: `024-toolbar-from-filter-layout` | **Spec**: `specs/024-toolbar-from-filter-layout/spec.md` | **Research**: `research.md`

## Summary

The list view reads the crispy layout of its filterset's form, or the view's `filter_layout`,
and splits it once: each top-level `ToolbarInline` or `ToolbarDropdown` (django-mvp-forms 0.12)
is a toolbar item, in order, and the rest of the layout, followed by every field it never names,
is the filter panel's. Search and sort are taken out of every piece and keep their fixed places.
A template tag draws each piece against the filter form with crispy's `render_layout`. A view
with no layout keeps `toolbar_filters`, which now warns that it is deprecated.

The toolbar's rows come from the `prototype-toolbar-row` branch: the search, the filter row and
the sort, on two rows on a phone and one from 48rem; the filter row is a new component,
`<c-mvp.scroller>`, ending with More; on a phone a filter button shows and hides the row. Its
markup is copied across, its styles move to the package stylesheet and its script to the bundle
and `list_view.js`, and its Python is rebuilt test-first.

## Technical context

Python 3.12+, Django 5.2, django-filter, django-crispy-forms, django-mvp-forms `>=0.12.0,<0.13`
(the first commit of the branch), django-cotton, Tailwind 4 with daisyUI 5 built by
`python manage.py mvp_tailwind`, esbuild for the bundle, pytest with pytest-django and Playwright
for browser tests. No migrations.

## Constitution check

- Spec before code, one PR, tests first: yes.
- Components are public API (ADR 0026): `<c-mvp.scroller>` is a component with `@description`,
  `@prop` and `@slot` annotations and a page in the component reference. The toolbar's row
  markup stays a partial of `list_view.html`.
- Sizing from named classes, not runtime values (ADR 0014): the fade width is a fixed 1.25rem;
  the script only sets the two custom properties within it.
- Forms are drawn by django-mvp-forms (ADR 0029): every field in a layout is drawn by the pack's
  layout objects; the view never draws markup.
- A scrollable region is focusable and named (ADR 0013): see "Decisions" below.
- No leading-underscore names in new code.

## What already exists

See `research.md`, "What already exists". New code: `<c-mvp.scroller>` and its styles and
script, the filter-row toggle handler, the inline-apply handler, `get_filter_layout`,
`get_filter_placement`, `layout_without`, and the `mvp_filter_layout` template tag.

## Layout of the change

```
pyproject.toml, uv.lock                         django-mvp-forms >=0.12.0,<0.13 (done)
mvp/views/list.py                               filter_layout, toolbar_collapsible, toolbar_wrap,
                                                get_filter_layout, get_filter_placement,
                                                layout_without, the deprecation warnings, context
mvp/templatetags/mvp.py                         mvp_filter_layout
mvp/templates/cotton/mvp/scroller.html          <c-mvp.scroller>
mvp/tailwind/scroller.css                       the scroller's styles, imported by index.css
mvp/tailwind/list_toolbar.css                   the toolbar's rows, imported by index.css
assets/js/scroller.js (+ index.js)              the fades where scroll-driven animations are missing
mvp/static/js/list_view.js                      inline apply, the filter row's button
mvp/templates/list_view.html                    the rows, the filter row, More, the filter button
mvp/templates/cotton/mvp/page/list/toolbar.html bare draws the row classes from the stylesheet
mvp/templates/cotton/mvp/page/list/filters/panel.html  draws a layout when given one
mvp/static/css/django-mvp.css, mvp/static/js/django-mvp.js  rebuilt and committed
demo/filters.py, demo/views.py, demo/playgrounds.py  the product list's layout, the presets
docs/components.md, docs/views.md, CHANGELOG.md, README.md (if it names toolbar_filters)
tests/...                                       mirrors the source tree
```

## Approach by story

**US-3, the scroller (built first, the toolbar is made of it).** The component writes one
`<div class="mvp-scroller mvp-scroller-gap-{{ gap }} {{ class }}" {{ attrs }}>`. Props: `gap`
(1 to 4, default 2) and `class`. No `wrap`. Styles from the prototype go to
`mvp/tailwind/scroller.css` unchanged except the wrap rule. The fallback script becomes
`assets/js/scroller.js`, imported by `assets/js/index.js`, idempotent, listening on scroll
(capture), resize, `DOMContentLoaded` and `htmx:afterSettle`. Reduced motion: the fades follow
the scroll position and animate nothing, so there is nothing to turn off; a test checks no
`transition` or time-based `animation-duration` is set on the scroller.

**US-1, the developer.**

- *Group 1, placement.* New view attributes `filter_layout = None`, `toolbar_collapsible = True`,
  `toolbar_wrap = False`, documented on `MVPListViewMixin`. `get_filter_layout(filterset)`
  returns the form helper's layout, else `filter_layout`, else `None`.
  `get_filter_placement(filterset, layout)` returns `(toolbar_items, panel_layout,
  toolbar_names, panel_names)`; it validates names (FR-006) and strips search and sort with
  `layout_without(obj, names)`, a deep copy with the names removed from every `fields` list.
  `get_context_data()` uses it when there is a layout: `toolbar_items` (layout objects),
  `toolbar_search` and `toolbar_sort` (described by `get_toolbar_field` as today),
  `panel_layout`, and `panel_fields` (bound fields, for the counts and for "is there a panel").
  With no layout it builds today's `toolbar_fields` and `toolbar_sort`, and from them the same
  `toolbar_search`. Either way it adds `toolbar_collapsible`, `toolbar_wrap`,
  `toolbar_applied` (applied filters in the filter row) and `filter_row` (whether the filter row
  has anything in it). Deprecation warnings per FR-008. `get_toolbar_names` is unchanged.
- *Group 1, drawing.* `{% mvp_filter_layout layout form %}` draws a layout or one layout object
  against the form with the calling template's context. `panel.html` gains `layout` and `form`
  props: given a layout it draws it with the tag, else it draws `fields` as today.
- *Group 2, the toolbar.* `list_view.html`'s `page.filters` block is rebuilt from the prototype:
  the search in `.mvp-list-toolbar-search`, then the filter row
  `#<region>-filter-row.mvp-list-toolbar-row` holding `<c-mvp.scroller>` (or a plain
  `flex flex-wrap` row when `toolbar_wrap`), with the layout's items drawn by the tag or today's
  `toolbar_fields` drawn by `<c-mvp.page.list.filters.field>`, and More last when the panel has
  fields. `page.controls` holds the sort, then the filter button: the row toggle (`md:hidden`,
  `aria-controls`, `aria-expanded`, the applied count, `data-mvp-filter-row-toggle`) when the
  row exists and is collapsible, or the panel's toggle (today's Filters button) when there is no
  filter row and the panel has fields. The row is drawn `data-collapsed` when collapsible and
  nothing in it is applied. The toolbar's `bare` root draws `mvp-list-toolbar-bare`, whose rules
  live in `mvp/tailwind/list_toolbar.css`.
- *Group 3, the demo and the guide.* `demo/filters.py` gains a form with a layout for
  `ProductFilter` (featured inline, Status and Category as dropdowns, the rest in the panel by
  fieldset) and the product list drops `toolbar_filters`. The list playground's Filters presets
  become filtersets with layouts: Both (the product list's), Inline, Dropdowns (enough to
  scroll), Panel only, None. Two toggles: Collapsible filter row (on by default) and Wrap
  toolbar filters. `docs/views.md` leads with the layout, keeps a short section on the
  deprecated `toolbar_filters`, and describes the rows, More, `toolbar_collapsible` and
  `toolbar_wrap`. `CHANGELOG.md`.

**US-2, the visitor.** `list_view.js` gains a `change` listener that submits the filter form
when the change happened inside `.mvp-toolbar-inline` in it, except from text-like inputs. The
click listener on `[data-mvp-filter-row-toggle]` that flips the row's `data-collapsed` and the
button's `aria-expanded` comes with the button, in T015. The row's height transition is in the stylesheet and turned off for
reduced motion. Browser tests drive every scenario on test views with layouts.

## Decisions

- **The scroller is not focusable.** ADR 0013 asks a scrollable region to be focusable and
  named so a keyboard can scroll it. The filter row holds only controls, and tabbing to each one
  scrolls it into view, so a keyboard reaches everything without the row itself taking focus.
  A component reference note says so, and a developer filling it with non-focusable items
  passes `tabindex="0"` and an `aria-label` through `attrs`.
- **Any field the layout holds twice is an error.** FR-006 names two toolbar objects. crispy
  draws a field named twice a second time (it only logs a warning), so a field twice in the
  panel, twice in one toolbar object, or in a toolbar object and the panel would break SC-002.
  One count over every name `layout.get_field_names()` returns covers every case, with the same
  message shape as FR-006.
- **Deprecation warnings are `mvp.warnings.MVPDeprecationWarning`**, the package's own category,
  so the filter its documentation gives catches them.
- **The filter form's helper gives only its layout.** The list page draws the toolbar and the
  panel itself, so the helper's other settings (form tag, attributes, label classes) do not
  apply there. The guide says so.
- **The row's layout is the same for lists with and without a layout.** FR-007 and SC-003 are
  read as the same fields in the toolbar and the panel: the rows themselves are the agreed new
  design for every list.
- **The toolbar's search is still drawn by `<c-mvp.page.list.filters.field>`** with a layout,
  described by `get_toolbar_field`, so its look does not depend on how the layout draws.

## Pre-existing tests this changes

| Test (`tests/test_list_filters_e2e.py`) | Why | Change | Task |
|---|---|---|---|
| `TestToolbarApplies.test_picking_a_choice_updates_the_address`, `test_the_toggle_updates_the_address`, `test_a_change_on_page_two_lands_on_page_one` | `/products/` moves to a layout, so its compact Status menu and Featured switch go | Point them at a test-only list view that keeps `toolbar_filters` on a filterset with no layout; assertions unchanged | T017 |
| `TestSeveralValuesApplyOnClose` (its `SeveralValuesFilter` subclasses `ProductFilter`) | It would inherit the demo form's layout | Its filterset takes a plain form (`Meta.form = forms.Form`) or the test-only view; assertions unchanged | T017 |
| `TestTheFiltersButtonOnAPhone` (both tests), `TestFilterPanel.test_applying_from_an_open_drawer_leaves_it_closed_and_nothing_inert` | On a phone the panel's button is now More, inside the collapsible filter row; the spec changes this | Rewritten onto the row's button and More | T015 |

No other existing test is edited. Any other test turned red is a defect in the change, not
a test to adjust.

## Testing

Unit tests for the placement, errors, warnings, context and the tag in
`tests/test_views/test_list.py` and `tests/test_templatetags/`; component tests for
`<c-mvp.scroller>` and the toolbar markup; browser tests (Playwright, the existing `e2e`
marker) for the scroller's fades and overflow, the menus not being cut off, the inline apply,
the dropdown Apply, the chips, the row toggle, More and the panel-only filter button, at 390 and
1280 px. The built stylesheet is checked for the selectors of the new rules; the classes the new
templates write are in the package's templates, which the Tailwind build scans.
