# ADR 0051 — The filter form's layout places each filter

**Status:** accepted

## Decision

A list page reads the crispy layout of its filterset's form (`form.helper.layout`), or the
view's `filter_layout` when the filterset has no form of its own, to decide where each filter is
drawn. Each `ToolbarInline` or `ToolbarDropdown` from django-mvp-forms at the top of the layout is
drawn in the toolbar, in the layout's order. Everything else in the layout is drawn in the filter
panel as the layout arranges it, followed by every filterset field the layout does not name. The
search and the sort are never placed by the layout: they keep their places at the start and the
end of the toolbar.

The view only decides placement. The fields are drawn by django-mvp-forms' layout objects, through
crispy's `render_layout`, with the `mvp_filter_layout` template tag. A layout that names a field
the filterset lacks, or names one field twice anywhere, raises `ImproperlyConfigured`.

`toolbar_filters` still works for a list with no layout and is deprecated.

## Why

Before this, the view listed its toolbar fields in `toolbar_filters` and the toolbar picked each
field's drawing from its filter class. A developer could not put two filters behind one button,
keep one filter inline while another sat in a dropdown, or size the toolbar on its own, without
overriding the template. The crispy layout is where a django-mvp-forms project already says how a
form is drawn, so it is the one declaration that can say both where a filter goes and how it is
drawn.

Only the top level of the layout places fields in the toolbar, because the toolbar is one row in
the layout's order. A toolbar object nested in a panel grouping has no position in that row.
Fields the layout leaves out go to the panel rather than nowhere, because a filter drawn nowhere
still filters the list from the address with no way to see or clear it. A field named twice is
refused because crispy would draw it twice.

## Revisit if

django-mvp-forms stops providing `ToolbarItem.held_names()`, or a list needs a toolbar position
that the layout's top level cannot express, such as filters at both ends of the row.
