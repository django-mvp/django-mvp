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
