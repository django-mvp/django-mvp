# FS-024: Toolbar from the filter form's layout

**Feature Branch**: `024-toolbar-from-filter-layout`
**Created**: 2026-12-12
**Input**: https://github.com/django-mvp/django-mvp/issues/869

**Serves**: G7 (Customization that never dead-ends, from view configuration through component override to a project's own CSS), G10 (A consistent UI around the third-party packages projects already rely on, without extending or replacing them), G3 (A short path from a Django model to a working set of pages, configured declaratively rather than written by hand)

**Depends on**: https://github.com/django-mvp/django-mvp-forms/issues/312, the `ToolbarInline` layout object in django-mvp-forms. This feature reads it, and the release that ships it is the lowest django-mvp-forms version django-mvp can require.

A list page splits its filterset's fields between the toolbar above the results and the filter panel beside them. Today the view names the toolbar's fields in `toolbar_filters`, and the toolbar picks each one's drawing from its filter class: a choice becomes a menu, a boolean a toggle, a filter with a widget of its own a toolbar dropdown. A developer cannot put two filters behind one button, keep one filter inline while another sits in a dropdown, or set a size for the toolbar alone, without overriding the template.

With this feature the developer says where every filter goes in one place, the crispy layout of the filterset's form, using two layout objects from django-mvp-forms. Fields inside a `ToolbarInline` are drawn in the toolbar row as they are. Fields inside a `ToolbarDropdown` are drawn behind a button in the toolbar. Every other field goes to the filter panel, which is a side panel on a wide screen and a dialog on a phone. The search and the sort keep their fixed places at the start and end of the toolbar. A view with no layout keeps today's toolbar filters, and `toolbar_filters` is deprecated.

The toolbar itself is laid out anew, as agreed on the `prototype-toolbar-row` branch (https://github.com/django-mvp/django-mvp/issues/882). On a phone the first row holds the search, the sort and a filter button; the toolbar filters sit on a second row that scrolls sideways with no scroll bar and ends with a More button that opens the filter panel. The filter button shows and hides that row. From a tablet's width up it is one row: the search, which never scrolls, the filter row, then the sort. The scrolling row is a component of its own, `<c-mvp.scroller>`, that a developer can use anywhere.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A developer arranges the toolbar and the filter panel in the filter form's layout (Priority: P1) — **delivered**

Delivered in https://github.com/django-mvp/django-mvp/pull/879 (v0.51.0)

Issue: https://github.com/django-mvp/django-mvp/issues/880

The developer gives the filterset's form a crispy helper whose layout wraps some fields in `ToolbarInline` and some in `ToolbarDropdown`, in the order they want them in the toolbar. One `ToolbarDropdown` may hold several fields behind one button. Sizes and drawings are stated with django-mvp-forms' `Choice`, as anywhere else in a layout. Fields the layout leaves outside both objects, bare or inside other layout objects such as a `Fieldset`, go to the filter panel and are drawn there as the layout arranges them. A filterset with no form of its own, such as one generated from `filterset_fields`, takes the same layout from the view's `filter_layout` attribute.

**Why this priority**: It is the feature. Everything a visitor sees in the toolbar follows from it.

**Independent Test**: Give a filterset's form a layout with a `ToolbarInline`, a `ToolbarDropdown` holding two fields and a `Fieldset`, request the list page, and check which fields the toolbar and the panel draw, in what order and in which object.

**Acceptance Scenarios**:

1. **Given** a filter form whose layout is `ToolbarInline("is_featured")`, `ToolbarDropdown("status")`, `ToolbarDropdown("category", "priority", label="More")` and `Fieldset("Price", "price")`, **When** the list page is drawn, **Then** the toolbar holds, in that order, the featured field inline, a Status button and a More button holding both its fields, and the filter panel holds the price field inside its fieldset.
2. **Given** a layout that places every filter in a `ToolbarInline` or a `ToolbarDropdown`, **When** the page is drawn, **Then** there is no filter panel and no Filters button.
3. **Given** a layout that places no filter in either object, **When** the page is drawn, **Then** every filter is in the panel and the toolbar holds only the search and the sort.
4. **Given** a filterset with a `SearchFilter` and a `SortFilter` and a filter form with a layout, **When** the page is drawn, **Then** the search is the first control of the toolbar and the sort the last, whether or not the layout names them, and neither is drawn a second time.
5. **Given** a view with `filter_layout` set and a filterset whose form has no helper, **When** the page is drawn, **Then** the toolbar and panel follow `filter_layout`. **Given** both, **Then** the form's own layout is used.
6. **Given** a layout that names a field the filterset does not have, or places one field in two toolbar objects, **When** the page is first requested, **Then** `ImproperlyConfigured` names the view, the field and the reason.
7. **Given** a view with a layout and a non-empty `toolbar_filters`, **When** the page is drawn, **Then** the layout decides, and a deprecation warning says `toolbar_filters` is ignored because the filter form has a layout.
8. **Given** a view with no layout, **When** the page is drawn, **Then** the toolbar filters and the panel hold the same fields as today, and a non-empty `toolbar_filters` gives a deprecation warning that names the layout objects to use instead.
9. **Given** a view with `toolbar_collapsible = False`, **When** the page is drawn on a phone, **Then** the filter row is always shown and there is no button in the first row to hide it.
10. **Given** a view with `toolbar_wrap = True`, **When** the page is drawn, **Then** the toolbar filters wrap onto more lines instead of scrolling.

---

### User Story 2 - A visitor filters a list from a toolbar arranged by a layout (Priority: P1) — **delivered**

Delivered in https://github.com/django-mvp/django-mvp/pull/879 (v0.51.0)

Issue: https://github.com/django-mvp/django-mvp/issues/881

The visitor uses the toolbar and the panel the developer arranged. An inline field updates the list as soon as its value changes; a text field updates it on Enter. A toolbar dropdown works as django-mvp-forms describes it: Apply, Clear, and a changed value applied when its panel closes. A dropdown's button and the filter button show a dot while a value they hold is set, Clear all removes every applied value, and the panel's Apply sends the toolbar's values with its own, as today.

**Why this priority**: A layout that doesn't filter the list delivers nothing to the people using the site.

**Independent Test**: On a list page arranged by a layout with one inline toggle, one inline choice, one dropdown and one panel field, change each in a browser and check the list, the address and the set dots after each change.

**Acceptance Scenarios**:

1. **Given** an inline toggle, select or checkbox, **When** the visitor changes it, **Then** the list updates without the page reloading and the address carries the new value.
2. **Given** an inline text field, **When** the visitor types and presses Enter, **Then** the list updates with the value.
3. **Given** a toolbar dropdown holding two fields, **When** the visitor sets both and presses Apply, **Then** the list is filtered by both and the button shows that a value is set.
4. **Given** values applied from the toolbar and from the panel, **When** the visitor presses Clear all, **Then** both are removed and the sort is kept. No chip is drawn for either.
5. **Given** a value set inline and a value set in the panel but not yet applied, **When** the visitor presses the panel's Apply, **Then** both are applied.
6. **Given** a phone-width screen, **When** the visitor opens the filters, **Then** the panel's fields are in the filter dialog and the toolbar's inline fields and dropdown buttons stay in the toolbar.
7. **Given** a toolbar field whose value fails validation, **When** the page is drawn, **Then** the field shows its error where it sits, inline or on its dropdown button.
8. **Given** a phone-width screen and a list with a search, a sort, toolbar filters and panel filters, **When** the page is drawn, **Then** the search, the sort and the filter button share the first row, and the toolbar filters sit on a second row, closed unless one of them is applied.
9. **Given** that second row closed, **When** the visitor presses the filter button, **Then** the row opens, and pressing it again closes it. The button says whether the row is open, and shows a dot on its corner, with "some set" for a screen reader, while any of its filters is applied.
10. **Given** more toolbar filters than fit, **When** the visitor swipes or scrolls the filter row sideways, **Then** it moves on its own with no visible scroll bar, the end with more to show fades, and the search and the sort stay where they are.
11. **Given** a list with panel filters, **When** the visitor reaches the end of the filter row and presses More, **Then** the filter panel opens. More shows how many panel filters are applied.
12. **Given** a list whose filters all go in the panel, **When** the page is drawn, **Then** there is no filter row, and the filter button opens the filter panel directly.
13. **Given** a screen at least a tablet wide, **When** the page is drawn, **Then** the search, the filter row and the sort are on one row, the filter row is always shown, and only the filter row scrolls.

---

### User Story 3 - A developer puts a row that scrolls sideways anywhere (Priority: P2) — **delivered**

Delivered in https://github.com/django-mvp/django-mvp/pull/879 (v0.51.0)

Issue: https://github.com/django-mvp/django-mvp/issues/886

The developer wraps any items, such as buttons, chips or links, in `<c-mvp.scroller>`. They stay on one line, the row scrolls sideways with no scroll bar, and the end with more to show fades, so the row reads as scrollable without one.

**Why this priority**: The toolbar's filter row is built from it, and other pages need the same row: tabs, chips, quick actions.

**Independent Test**: Draw `<c-mvp.scroller>` around more buttons than fit, in a narrow container, and check in a browser that they stay on one line, the row scrolls, no scroll bar shows and the fades follow the scroll.

**Acceptance Scenarios**:

1. **Given** `<c-mvp.scroller>` around more items than fit, **When** it is drawn, **Then** the items keep their widths on one line and the row scrolls sideways.
2. **Given** the row at its start, **When** it is drawn, **Then** only its end fades; scrolled to the middle, both ends fade; at its end, only the start fades. A row whose items fit does not fade.
3. **Given** a dropdown menu or a toolbar dropdown inside the row, **When** it is opened, **Then** its menu or panel is drawn whole, not cut off by the row.
4. **Given** a visitor who asks for reduced motion, **When** the row is used, **Then** it behaves the same with no added motion.

---

### Edge Cases

- A layout made only of layout objects that hold no fields, such as an `HTML` block, draws nothing in the toolbar and nothing in the panel beyond that block.
- A `ToolbarInline` or `ToolbarDropdown` nested inside another layout object, such as a `Div`, is not at the top of the layout, so its fields go to the panel and are drawn there as the layout arranges them.
- A filter with a widget of its own placed in a `ToolbarInline` is drawn inline by that widget, not moved into a dropdown.
- A `RangeFilter` or a date range placed in a `ToolbarDropdown` is drawn in the dropdown's panel. The layout is not limited to the filters that have a compact form today.
- A filterset whose fields are all toolbar fields and that has no search or sort still draws the toolbar.
- The same filter form drawn elsewhere with `{% crispy %}` is drawn by its layout as django-mvp-forms draws it; this feature changes nothing there.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: A list view MUST read the crispy layout of its filterset's form (the form helper's `layout`), or else the view's `filter_layout`, to decide where each filterset field is drawn. (US-1)
- **FR-002**: A field inside a `ToolbarInline` or a `ToolbarDropdown` at the top of the layout MUST be drawn in the toolbar by that object, in the layout's order. (US-1)
- **FR-003**: Every filterset field not inside a top-level `ToolbarInline` or `ToolbarDropdown`, other than the search and the sort, MUST be drawn in the filter panel, arranged as the layout arranges it, followed by any filterset field the layout does not mention. (US-1)
- **FR-004**: The search MUST be drawn first in the toolbar and the sort last, each once, whether or not the layout names them. (US-1)
- **FR-005**: A view whose filter form has a layout and whose panel holds no field MUST draw no filter panel and no Filters button. (US-1)
- **FR-006**: A layout that names a field the filterset lacks, or places one field in more than one toolbar object, MUST raise `ImproperlyConfigured` naming the view, the field and the reason on the first request. (US-1)
- **FR-007**: A view with no layout MUST draw its toolbar and panel as it does without this feature. (US-1)
- **FR-008**: `toolbar_filters` MUST give a deprecation warning when it is non-empty: that it is ignored, when the filter form has a layout, or that it is deprecated in favour of the layout objects, when it has none. (US-1)
- **FR-009**: An inline toolbar field MUST apply when its value changes, and an inline text field when Enter is pressed in it, updating the list region without a full page load. (US-2)
- **FR-010**: Toolbar values set through a layout MUST be among the refinements, be removed by Clear all, and be sent with the panel's Apply, as toolbar values are today. (US-2)
- **FR-011**: A toolbar field that fails validation MUST show its error where it is drawn. (US-2)
- **FR-012**: The documentation of list pages MUST describe arranging the toolbar and the panel with a layout as the way to choose what goes where, and `toolbar_filters` as deprecated. (US-1)
- **FR-013**: The demo's product list MUST arrange its toolbar with a layout. (US-1)
- **FR-014**: On a phone the toolbar's first row MUST hold the search, the sort and the filter button, and the toolbar filters MUST sit on a second row in a `<c-mvp.scroller>`. From 48rem the search, the filter row and the sort MUST share one row, and only the filter row scrolls. (US-2)
- **FR-015**: When the panel has fields, the filter row's last item MUST be a More button that opens the filter panel and shows the count of applied panel filters. When every filter is in the panel there MUST be no filter row, and the filter button opens the panel. (US-2)
- **FR-016**: `toolbar_collapsible`, true by default, MUST make the filter button show and hide the filter row on a phone, the row closed unless one of its filters is applied, with the button reporting whether it is open and, by a dot, whether any of its filters is applied. False, the row is always shown and the filter button is not drawn unless every filter is in the panel. (US-1, US-2)
- **FR-017**: `toolbar_wrap`, false by default, MUST draw the toolbar filters in a row that wraps instead of a `<c-mvp.scroller>`. (US-1)
- **FR-018**: `<c-mvp.scroller>` MUST keep its items on one line, scroll sideways with no visible scroll bar, and fade each end with more to show by at most 1.25rem in step with the scroll, without cutting off the menus and panels of what it holds. (US-3)
- **FR-019**: The component reference MUST document `<c-mvp.scroller>`, and the list page docs MUST describe the toolbar's rows, More, `toolbar_collapsible` and `toolbar_wrap`. (US-1, US-3)

### Key Entities

- **Filter layout**: the crispy `Layout` on the filterset form's helper, or the view's `filter_layout`. It is the one declaration of where each filter goes.
- **Toolbar filter**: a filterset field inside a top-level `ToolbarInline` or `ToolbarDropdown` of the filter layout.
- **Filter panel**: every filterset field the filter layout does not put in the toolbar, other than the search and the sort.
- **Filter row**: the toolbar's row of toolbar filters, ending with More; its own row on a phone.
- **Scroller**: `<c-mvp.scroller>`, a row of items that scrolls sideways with no scroll bar.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A developer moves a list from `toolbar_filters` to a layout by writing one layout and deleting one attribute, with no template override.
- **SC-002**: Every filterset field is drawn exactly once on a list page arranged by a layout, in the toolbar or in the panel, for every combination in US-1's scenarios.
- **SC-003**: A list view with no layout draws the same page before and after this feature.
- **SC-004**: Each kind of inline field and each toolbar dropdown updates the list in a browser without a full page load.
- **SC-005**: At 390 px and 1280 px wide, the toolbar never makes the page scroll sideways, whatever number of toolbar filters a list has.

## Clarifications

### Session 2026-12-12

The reading of the feature was agreed with the maintainer in the session. The coverage scan found five ambiguities, each resolved from that reading, the existing list pages specification (FS-005) and django-mvp-forms' toolbar dropdown. Longer rationale is in `decisions.md`.

- **Q: Does a `ToolbarInline` or `ToolbarDropdown` count when it is nested inside another layout object?**
  A: No. Only the top level of the layout places fields in the toolbar, so the toolbar's order is the layout's order and nothing deep in a panel grouping can move a field into the toolbar by accident. Recorded as FR-002 and an edge case.
- **Q: What happens to a filterset field the layout does not mention at all?**
  A: It goes to the panel after the layout's own panel fields, as crispy draws fields a layout leaves out when told to. A filter is never silently dropped. Recorded as FR-003.
- **Q: Which wins when both the form's helper and the view's `filter_layout` carry a layout?**
  A: The form's. The filterset is the one place a list declares its filters (FS-005), and `filter_layout` exists only for filtersets with no form to put a helper on. Recorded as US-1 scenario 5.
- **Q: Does a layout lift the limit on what can sit in the toolbar?**
  A: Yes. Today a filter with no compact form, such as a `RangeFilter`, cannot be named in `toolbar_filters`. In a layout it is drawn by the layout object holding it, inline or in a dropdown. Recorded as an edge case.
- **Q: Is `toolbar_filters` removed now?**
  A: No. It keeps working with a deprecation warning for views with no layout, and is removed in a later release. The projects that use it need time to move. Recorded as FR-007 and FR-008.

### Session 2026-12-13

The toolbar's layout was prototyped and agreed (https://github.com/django-mvp/django-mvp/issues/882).

- **Q: What does the filter button do on a list whose filters all go in the panel?**
  A: It opens the panel, since there is no filter row to show. Recorded as US-2 scenario 12 and FR-015.
- **Q: Does `<c-mvp.scroller>` wrap?**
  A: No. Its purpose is a row that never wraps. `toolbar_wrap` draws the toolbar filters in a plain wrapping row instead of a scroller. Recorded as FR-017 and FR-018.
- **Q: Is the filter row collapsible by default?**
  A: Yes, on a phone. A developer turns it off with `toolbar_collapsible = False`. Recorded as FR-016.

## Out of scope

- Removing `toolbar_filters`. A later release does that.
- The `ToolbarInline` layout object itself, which django-mvp-forms provides (https://github.com/django-mvp/django-mvp-forms/issues/312).
- Documenting `<c-toolbar-dropdown>` placed by hand in a template override (https://github.com/django-mvp/django-mvp/issues/868).
- Changing how the search box and the sort menu themselves are drawn; only where they sit changes.

## Assumptions

- The filter form's helper is a django-crispy-forms `FormHelper`, set on the form class the filterset uses (its `Meta.form`) or in that form's `__init__`.
- django-mvp-forms' `ToolbarInline` and `ToolbarDropdown` each report the names of the fields they hold, so the view can place fields without drawing the layout first.
- The filter panel keeps its current look; only which fields it holds, and their grouping, come from the layout.
