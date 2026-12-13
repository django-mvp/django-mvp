# Decisions

## Only the top level of the layout places fields in the toolbar

The toolbar is one row, drawn in the layout's order. A `ToolbarInline` or `ToolbarDropdown` inside a `Div` or a `Fieldset` has no row position of its own, and honouring it would move fields into the toolbar from wherever a panel grouping happens to sit. Treating only top-level objects as toolbar objects keeps the rule simple to read off a layout.

## Fields the layout leaves out go to the panel, never nowhere

crispy drops fields a layout does not mention unless `render_unmentioned_fields` is set. A filter that exists on the filterset but is drawn nowhere still filters the list from the address with no way to see or clear it, so the panel draws every unmentioned filterset field after the layout's own panel fields.

## The search and the sort keep their fixed places

The maintainer agreed the layout need not mention them. Their drawing (the search box with its button, the sort menu with the order named beside the count) is not a field drawing a layout object reproduces, and their positions at the start and end of the row are part of the list page's design (FS-005).

## `toolbar_filters` is deprecated, not removed

django-mvp is used by other packages and projects that name their toolbar fields in `toolbar_filters`. Removing it in the same release as the layout would break each of them on upgrade. It keeps working for views with no layout and warns, and a later release removes it.

## `filter_layout` on the view

A filterset generated from `filterset_fields` has no form class to put a helper on. A view attribute gives those lists the same declaration. The form's own layout wins when both exist, because the filterset is the one place a list declares its filters.

## D1 Every list gets the new toolbar rows

SC-003 and FR-007 say a list with no layout draws its toolbar and panel as it does today; FR-014 and FR-016 give every list the new rows, collapsed on a phone by default. The build reads SC-003 and FR-007 as the same fields in the toolbar and the same fields in the panel, and draws the rows for every list, since the rows are the agreed design and a list without a layout would otherwise keep a toolbar the prototype replaced. A project that wants the row always shown sets `toolbar_collapsible = False`.

**ADR:** none — a reading of this feature's own requirements, recorded here and in the changelog.

## D2 Any field the layout holds twice is refused

FR-006 refuses a field in two toolbar objects. crispy draws a field named twice a second time and only logs a warning, so a field twice in the panel, twice in one toolbar object, or in the toolbar and the panel would be drawn twice. One count over every name the layout holds refuses all of them, with the view, the field and where it appears.

**ADR:** docs/adr/0051-the-filter-forms-layout-places-each-filter.md

## D3 The deprecation warning is the package's own

`toolbar_filters` warns with `MVPDeprecationWarning` from `mvp/warnings.py`, which subclasses `DeprecationWarning` and is the category the package's documentation tells projects to filter on.

**ADR:** none — follows the existing convention.

## D4 The filter form's helper gives only its layout

The list page draws the toolbar and the panel itself, so the helper's other settings (form tag, attributes, label classes) do not apply there. The list pages guide says so.

**ADR:** none — local to how the list page reads a layout.

## D5 A toolbar dropdown nested in the panel

A `ToolbarDropdown` nested inside another layout object is not at the top of the layout, so its fields go to the panel and the dropdown is drawn there as the layout arranges it. Its own Apply and Clear submit the filter form like the panel's Apply. Nothing is added to prevent it; the guide says to put toolbar objects at the top of the layout.

**ADR:** none — follows from the spec's top-level rule.

## D6 The scroller is not focusable

ADR 0013 asks a scrollable region to be focusable and named, so a keyboard can scroll it. `<c-mvp.scroller>` holds controls, and tabbing to each one scrolls it into view, so a keyboard reaches everything without the row taking focus. The component reference says that a row of items that cannot take focus should be given `tabindex="0"` and an `aria-label`.

**ADR:** none — an application of ADR 0013 to one component, documented on the component.

## D7 Existing browser tests on the demo's product list

Moving the demo's product list to a layout removes the compact controls several browser tests drive. Those tests keep their assertions and move to a test-only list view that keeps `toolbar_filters`, which makes them the browser check of the no-layout path. The tests of the phone's Filters button are rewritten for the row's button and More, whose behaviour the spec changes. No other existing test changes.

**ADR:** none — test arrangement.

## D8 The search leads the toolbar for every list

An existing test pinned the toolbar's form order to the order `toolbar_filters` names, with the search second. FR-004 puts the search first in every toolbar, and the new rows draw it in its own place before the filter row, so the test now expects the search first and the other fields in the order named.

**ADR:** none — follows FR-004.

## D9 The demo's panel has no fieldsets

django-mvp-forms draws a `Fieldset` as a card on the page's raised surface, and inside the filter panel that paints one surface on another. The check that no demo page names a surface against its meaning caught it on the product list. The demo's layout lists its panel fields without fieldsets; the guide still shows a `Fieldset`, because the panel draws whatever the layout says.

**ADR:** none — a choice in the demo.
