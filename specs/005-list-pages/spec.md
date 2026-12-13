# FS-005: List pages

**Serves**: G3 (A short path from a Django model to a working set of pages, configured declaratively rather than written by hand), G10 (A consistent UI around the third-party packages projects already rely on, without extending or replacing them), G7 (Customization that never dead-ends, from view configuration through component override to a project's own CSS)

A list page shows a model's records as a paginated grid of cards inside the page layout (FS-003).
`MVPListView` with only `model` set gives a working page: a title, a count, the records drawn with
a per-item template, a pager and an empty state. Every search, sort and filter the page offers
comes from one django-filter filterset, drawn as compact controls in the toolbar or in a filter
panel beside the results. The list updates in place with htmx and keeps the address in step. An
optional create form opens in a dialog from the list. A user of the site searches, filters, sorts,
pages through the records and adds one without leaving the list.

## User stories

### US-1 — A developer builds a list page for a model

The developer subclasses `MVPListView`, sets `model`, writes an item template, and optionally sets
the grid, page size, empty state, a create form for a dialog, and overrides template blocks.

**Acceptance scenarios**

1. **Given** `MVPListView` with only `model`, **When** the URL is visited, **Then** the page is
   titled with the model's `verbose_name_plural`, draws each record with
   `<app_label>/<model_name>_list_item.html`, 24 to a page, and a pager when there is more than one
   page.
2. **Given** `list_item_template` and `grid = {"md": 2, "xl": 3}`, **When** the page is drawn,
   **Then** each record uses that template in a grid of those columns.
3. **Given** a list with no records and no refinements, **When** it is drawn, **Then** there is no
   toolbar, and the empty state shows `empty_state_heading`, `empty_state_message` and an add button
   when the create action is shown. **Given** the create action hidden, **Then** the message is left
   out and only the heading shows.
4. **Given** `show_create_action` true for the user, **When** the page is drawn, **Then** the title's
   row ends with an Add button linking to the create view, and the toolbar has none. A list with no
   filters or toolbar still has it. **Given** also `create_form_class`, **Then** Add opens a dialog
   titled `create_modal_title` (default "Add <Verbose Name>") holding that form. **Given** the
   page's title is hidden (`page_title = False`), **Then** the empty state still offers Add, and
   opens the create dialog when there is one.
5. **Given** the create dialog, **When** it is submitted, **Then** it posts to the create view with
   `?next=` the list's path, so a valid submission returns to the list.
6. **Given** a template extending `list_view.html` that fills `page.actions` with
   `{{ block.super }}`, **When** it is drawn, **Then** its buttons sit beside the view's actions and
   Add in the title's row.
7. **Given** a view that declares `search_fields`, `max_search_words`, `order_by`,
   `get_search_fields` or `get_order_by_choices`, or composes django-filter's `FilterView`, **When**
   its module is imported, **Then** `ImproperlyConfigured` names the view and what replaces it.

### US-2 — A developer offers search, sort and filters from a filterset

The developer writes a django-filter `FilterSet` with `SearchFilter`, `SortFilter` and
`ToggleFilter` from `mvp.filters` beside ordinary filters, sets it as `filterset_class` (or lists
`filterset_fields`), and chooses which fields appear in the toolbar with `toolbar_filters`.

**Acceptance scenarios**

1. **Given** `filterset_class` with `q = SearchFilter(fields=[...])`, **When** `?q=red lamp` is
   requested, **Then** records with any word in any named field are listed once each, ignoring case,
   using at most `max_words` (10) words.
2. **Given** `o = SortFilter(options=[(key, label, columns), ...])`, **When** `?o=<key>` is
   requested, **Then** the list is ordered by that option's columns. **Given** an unknown key,
   **Then** the default order applies and the other filters still apply.
3. **Given** `toolbar_filters = ["q", "status", "o"]`, **When** the page is drawn, **Then** those
   fields are drawn in the toolbar in that order, the sort at the end of the row, and every other
   field in the filter panel with a Filters button counting its applied filters.
4. **Given** every field named in `toolbar_filters`, **When** the page is drawn, **Then** there is no
   filter panel and no Filters button.
5. **Given** a name in `toolbar_filters` the filterset lacks, or a filter with no compact form such
   as a `RangeFilter`, **When** the page is first requested, **Then** `ImproperlyConfigured` names
   the view, the field and the reason.
6. **Given** `filter_panel_attrs = {"position": "start", "width": "lg"}`, **When** the page is drawn,
   **Then** the filter panel is a side panel (FS-003) with those attributes.
7. **Given** a view that scopes `get_queryset()`, **When** the filterset is built, **Then** it
   filters that queryset, and `filter.qs` is scoped the same way.
8. **Given** an override of `get_refinements(context)` adding an entry, **When** the page is drawn,
   **Then** it is among the refinements that Clear all removes, and a template that adds
   `<c-mvp.page.list.refinements>` back in `page.refinements` draws it as a removable chip with the
   others.
9. **Given** `is_featured = ToggleFilter()`, **When** `?is_featured=true` is requested, **Then** only
   the matching records are listed. **When** it is off, or the address carries
   `?is_featured=false`, **Then** nothing is narrowed and it is not an applied filter.

### US-3 — A user finds records in a list and adds one

A visitor searches, filters, sorts and pages through the records without the page reloading, sees
that the list is narrowed and clears it, and adds a record from the list.

**Acceptance scenarios**

1. **Given** a filterset, **When** the visitor picks a choice, the sort or a toggle in the toolbar,
   **Then** the list updates at once without a page load, goes back to the first page, and the
   address bar shows the new query, so back and a copied link work.
2. **Given** a search box, **When** the visitor presses Enter or Search, **Then** the list is
   searched. **Given** a field holding several values, **Then** it applies when it closes with a
   changed choice.
3. **Given** filters in the panel, **When** the visitor presses Apply, **Then** they apply together
   with the toolbar's values. On a narrow screen the panel is a drawer opened by the Filters button.
4. **Given** an applied search or filter, one or several, **When** the page is drawn, **Then** the
   count row reads "N results", names the chosen sort, and offers "Clear all", which removes the
   search and every filter and keeps the sort. No chip is drawn for each.
5. **Given** a search or filter that matches nothing, **When** the page is drawn, **Then** it says
   nothing matched and offers to clear them.
6. **Given** more than one page, **When** the visitor uses the pager, **Then** the next page loads in
   place. A wide screen shows the range and numbered pages; a phone shows Previous, "Page 2 of 6"
   and Next. The browser title carries "(page 2 of 4)".
7. **Given** a browser without JavaScript, **When** the visitor submits the filter form, **Then** it
   is an ordinary GET and the page reloads with the result.
8. **Given** an Add button with a create dialog, **When** the visitor fills in a valid form, **Then**
   the record is created and they return to the list. **Given** an invalid form, **Then** they land
   on the create page showing the errors.

## Behaviour

### `MVPListViewMixin` and `MVPListView` (`mvp.views.list`)

`MVPListViewMixin(BaseTemplateNameMixin, FilterContextMixin, CRUDDirectoryMixin, PageMixin)` is the
base to compose with another view class; `MVPListView(MVPListViewMixin, ListView)` sets
`paginate_by = 24`.

| Attribute | Default | Meaning |
|---|---|---|
| `base_template_name` | `"list_view.html"` | Fallback template |
| `page_type` | `"list"` | Title layout `inline` by default (FS-003) |
| `directory` | `["create"]` | Only `create_url` is resolved, gated by `show_create_action` |
| `list_item_template` | `None` | Else `<app_label>/<model_name>_list_item.html` |
| `grid` | `{}` | Breakpoint columns, passed to the list as `grid_config` |
| `empty_state_heading` | "There's nothing here yet" | `None` for none |
| `empty_state_message` | translated default | Dropped when the create action is hidden; `None` for none |
| `create_form_class` | `None` | Form for the create dialog |
| `create_modal_title` | `None` | Else "Add <Verbose Name>" |
| `filterset_class` | `None` | The filterset |
| `filterset_fields` | `None` | Fields django-filter generates a filterset from when no class is set |
| `toolbar_filters` | `[]` | Filterset fields drawn in the toolbar; the rest go in the panel |
| `list_region_id` | `"mvp-list"` | Region swapped in place |
| `filter_panel_attrs` | `{"position": "end"}` | Attributes for the panel's `<c-mvp.page.side>`; a subclass's dict replaces it whole |
| `filter_panel_id` | `"filters"` | Id of the panel root |
| `partial_base_template` | `"mvp/partial.html"` | Extended instead of `base.html` for a region request |

Hooks: `get_filterset_class()`, `get_filterset()` (built once per request from `request.GET` over
`get_queryset()`), `get_create_form()`, `get_list_item_template()`, `get_empty_state_heading()`,
`get_empty_state_message()`, `get_grid_config()`, `get_page_title()` (`page_title` or title-cased
`verbose_name_plural`), `get_breadcrumbs()` (the view's `breadcrumbs`, empty by default), `get_result_count(context)`,
`get_refinements(context)`, `get_url_without(*params)` (also drops the page number),
`is_region_request()`. From `FilterContextMixin`: `get_active_filters()`, `get_filter_params()`,
`get_filter_label()`, `get_filter_display()`, `get_clear_filters_url()`, `get_sort_label()`,
`get_toolbar_field(filterset, name)`.

Context: `result_count`, `refinements` (each `{kind, name, label, value, params, remove_url}`; the
sort is never one), `clear_refinements_url`, `list_item_template`, `empty_state`, `grid_config`,
`directory`, `create_form` and `create_modal_title` (only with `create_form_class` and the create
action shown), `filter` and `filterset`, `applied_filters`, `applied_filter_count`,
`clear_filters_url`, `sort_label`, `toolbar_fields`, `toolbar_sort`, `panel_fields` (widgets carry
`form="filterForm"`), `panel_applied_count`, `clear_panel_url`, `list_region_id`,
`filter_panel_attrs`, `filter_panel_id`, `page_base_template` (region requests only).

### Filters (`mvp.filters`)

| Filter | Arguments | Behaviour |
|---|---|---|
| `SearchFilter` | `fields`, `max_words` (10), `label` ("Search") | `icontains` per word per field, OR-ed, `distinct()`; empty term or no fields narrows nothing |
| `SortFilter` | `options` `[(key, label, columns)]`, `label` ("Sort"), `empty_label` ("Default order") | Orders by `columns`; only the key is in the address; an unknown key fails validation and is ignored |
| `ToggleFilter` | those of `BooleanFilter` | On keeps the records whose field is true; off narrows nothing and is never "No". Its widget `OnOffToggle` sends `true` when ticked and nothing when not, and reads anything else as not set |

Toolbar kinds from `get_toolbar_field()`: `search`, `text` (`CharFilter`), `sort`, `choice`
(`ChoiceFilter`, `ModelChoiceFilter`, empty choice named by `empty_label` or "Any"), `multichoice`,
`toggle` (`BooleanFilter`, `ToggleFilter`), `widget` (any filter given a non-default widget, which gains
`select w-full` or `input w-full` and an `aria-label`, and is drawn in the panel of a toolbar
dropdown: a button of the toolbar's size with a dot while a value is set, and Clear and Apply in
the panel, which closes with a changed value applied). Any other filter named in `toolbar_filters`
raises `ImproperlyConfigured` on the first request. `js/list_view.js` drops empty values and the
`unknown` choice of `NullBooleanSelect` from the address, and applies a multi-value field when
focus leaves it changed.

### `list_view.html`

Extends `page_view.html`. The title's `actions` slot holds the view's `page_actions` then
`<c-mvp.page.list.actions.create>` (`page.actions`), at the end of the title's row. Region `#mvp-list`
holds, top to bottom:

| Block | Holds |
|---|---|
| `page.toolbar` | `<c-mvp.page.list.toolbar>`: `page.filters` (the `#filterForm` GET form with `toolbar_fields`) and `page.controls` (sort and Filters toggle). Not drawn when the list has no records and nothing applied |
| `page.refinements` | Count row: `page.summary` ("32 products" / "3 results"), "Sorted by …", and "Clear all" to `clear_refinements_url` whenever `refinements` is not empty. `<c-mvp.page.list.refinements>`, the chips, is not drawn; a project adds it back in this block |
| `page.results` | `<c-mvp.page.list>` grid; `page.empty` holds `<c-mvp.page.list.empty>` (no records, or no match) |
| `page.pagination` | `<c-mvp.page.list.footer>` (prop `param`, default `page`); nothing for one page |

`page.side` holds `<c-mvp.page.list.filters.panel>` with Apply and Clear in a foot. Without a
filterset no form, panel or filter context is drawn.

### In-place updates

The filter form, Clear all, the panel and the pager carry `hx-boost`,
`hx-target="#<list_region_id>"`, `hx-select` of the region, `hx-select-oob="#<filter_panel_id>"`
and `hx-swap="outerHTML"`. A request whose `HX-Target` header equals `list_region_id` is answered
with `page_base_template = "mvp/partial.html"`: the `<title>` and the `content` block without the
shell, through the same template, so overridden blocks are drawn. Every response sends
`Vary: HX-Target`. django-htmx and its middleware are not needed. An open panel drawer comes back
closed after a swap.

### The table page type

django-mvp provides only what table pages built by django-mvp-tables rely on: the `"table"`
`page_type` and its entry in `MVP_CONFIG["page_title"]["layout"]` (default `compact`),
`MVPListViewMixin` to compose a table view from, the filled-page layout that bounds a long table to
the shell, and the `print:hidden` class kept in the stylesheet for leaving a column off a printout.
Table views, templates and settings are django-mvp-tables'.

## Decisions

- Search, sort and filters come from one django-filter filterset rather than view attributes, so a
  list has one source for every way it narrows and orders
  (docs/adr/0033-django-filter-is-a-runtime-dependency.md).
- The sort's columns never come from the address: only a declared key is accepted, so a visitor
  cannot order by an arbitrary column.
- `SearchFilter` caps the words it searches, because each word adds a branch per field and the term
  is chosen by the visitor.
- The sort is never an applied filter: not counted, not a refinement, not removed by either clear
  action.
- A set filter shows on its own control, by a dot on its button, rather than as a chip under the
  toolbar, so the count row stays one line on a phone. Clear all is therefore offered from one
  refinement, since no chip removes it.
- A filter that means "show me just these" is a `ToggleFilter`: one switch whose off state applies
  nothing, so a visitor is never shown a "No" they did not choose.
- A value a filter cannot accept is ignored for that filter alone, so a stale bookmark never empties
  the list.
- The swap sits on each control, not on the region, so htmx a project adds inside a result keeps its
  own target; what sits beside the region (the panel) is refreshed out of band
  (docs/adr/0034-what-sits-beside-the-list-region-is-refreshed-out-of-band.md).
- A region request is detected from the `HX-Target` header so the list needs no htmx middleware.
- `paginate_by = 24` divides evenly into one to four columns.
- The empty-state message points at the add button, so it is dropped for a user who has none.

## Out of scope

- Table pages, their columns and settings: django-mvp-tables.
- Row actions and reordering rows on a list: FS-019 and FS-020.
- The create view the dialog posts to: FS-009.

## Code

- `mvp/views/list.py` (`FilterContextMixin`, `MVPListViewMixin`, `MVPListView`), `mvp/filters.py`
- `mvp/templates/list_view.html`, `mvp/templates/mvp/partial.html`
- `mvp/templates/cotton/mvp/page/list/` (`index.html`, `toolbar.html`, `summary.html`, `refinements.html`, `empty.html`, `footer.html`, `filters/`, `actions/`)
- `mvp/static/js/list_view.js`
- Docs: `docs/views.md` (List pages), `docs/integrations.md` (django-filter, django-tables2), `docs/components.md`
