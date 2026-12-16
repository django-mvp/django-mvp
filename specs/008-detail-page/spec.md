# FS-008: Detail page

**Serves**: G3 (A short path from a Django model to a working set of pages, configured declaratively rather than written by hand), G7 (Customization that never dead-ends, from view configuration through component override to a project's own CSS)

The detail page shows one record inside the application shell. `MVPDetailView` is Django's
`DetailView` with the page's heading, breadcrumb trail and Edit and Delete buttons already in
place. The page body, the record's fields laid out as the project wants, is written by the project
in its own template. A user of the site opens a record, reads it, and goes on to edit or delete it
or back to the list.

Links to the record's other pages come from FS-007. Page regions, title layouts, width and side
panels are FS-003.

## User stories

### US-1 — A developer gives a model a detail page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/837

The developer subclasses `MVPDetailView`, sets `model`, turns on the links the page should offer,
and writes `<app_label>/<model_name>_detail.html` extending `detail_view.html` with the record's
fields in `{% block page.content %}`.

**Acceptance scenarios**

1. **Given** a view that sets only `model = Product`, **When** a product's page is requested,
   **Then** it renders inside the shell with the heading `str(product)`, the breadcrumb trail
   "Products" → `str(product)`, and an empty body.
2. **Given** `products/product_detail.html` exists, **When** the page renders, **Then** that
   template is used; **Given** it does not, **Then** `detail_view.html` is used.
3. **Given** `show_update_action = True` and `show_delete_action = True` and both routes
   registered, **When** the page renders, **Then** the header has an Edit button linking to the
   update page and a Delete button linking to the delete page.
4. **Given** neither flag set, **When** the page renders, **Then** the header has no Edit or
   Delete button.
5. **Given** `page_actions` on the view, **When** the page renders, **Then** those buttons are
   drawn in the header before Edit and Delete.
6. **Given** `get_page_title()` overridden, **When** the page renders, **Then** the heading and
   the last breadcrumb both show the returned value.

### US-2 — A user reads a record and acts on it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/837

The user opens a record and sees its name as the heading, where it sits in the site in the
breadcrumb trail, and the actions the page offers them.

**Acceptance scenarios**

1. **Given** a record whose `__str__` returns "Blue Widget", **When** the user opens its detail
   page, **Then** the heading reads "Blue Widget" and the trail ends with "Blue Widget".
2. **Given** a page that shows the list action, **When** the user selects the first breadcrumb,
   **Then** they reach the list page.
3. **Given** a page that offers Edit to this user, **When** they select it, **Then** they reach
   the record's update page; a user the page does not offer it to sees no Edit button.
4. **Given** a primary key that matches no record, **When** the user requests the page, **Then**
   they get the site's 404 page.

## Behaviour

### `MVPDetailView` (`mvp.views`)

Bases: `BaseTemplateNameMixin`, `PageObjectMixin`, `django.views.generic.DetailView`.

| Attribute / method | Value | Notes |
| --- | --- | --- |
| `base_template_name` | `"detail_view.html"` | Fallback after Django's `<app_label>/<model_name>_detail.html`. |
| `page_type` | `"detail"` | Picks the title layout from `MVP_CONFIG["page_title"]["layout"]["detail"]` (default `"default"`). |
| `page_class` | `"mvp-detail-page"` | Rendered as `mvp-page mvp-detail-page <model_name>-page`. |
| `page_width` | `PageWidth.WIDE` (inherited) | |
| `directory` | `["update", "delete"]` | The list link is left out because the breadcrumb already carries it. |
| `show_*_action` | all `False` (inherited) | See FS-007. |
| `get_page_title()` | `str(self.object)` | No fallback when `__str__` is empty. |
| `get_breadcrumbs()` | list link, then the page title | From `PageObjectMixin` (FS-007). |

Everything else (`model`, `queryset`, `pk_url_kwarg`, `slug_field`, `get_object()`,
`context_object_name`) is Django's `DetailView`.

### `detail_view.html`

Extends `page_view.html` (FS-003).

| Block | Default content |
| --- | --- |
| `page.actions` | `{{ block.super }}` (the view's `page_actions`), then `<c-button size="sm" variant="primary" icon="edit">` "Edit" when `directory.update_url` is set, then `<c-button size="sm" variant="error" icon="delete">` "Delete" when `directory.delete_url` is set. |
| `page.content` | Empty. The project fills it. |

Context: `object` (and Django's `<model_name>` alias), `page` (FS-003), `directory` and
`model_info` (FS-007). A project lays out fields with `<c-mvp.data-field>` or its own markup.

A view gives a record a row of local navigation tabs under the header by setting `local_menu` in
its context (FS-001).

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **The detail view takes no field list.** A detail page is layout, and layout is where an
  application's design lives, so the project writes its body. A field list would be public API
  with a long queue of follow-on options behind it (see `docs/adr/0001-detail-views-do-not-take-a-field-list.md`).

## Out of scope

- Rendering the record's fields automatically.
- Access control on the page or on what its buttons link to (FS-007).

## Code

- `mvp/views/detail.py` (`MVPDetailView`)
- `mvp/templates/detail_view.html`
- Tests: `tests/test_views/test_detail.py`
- Docs: `docs/views.md` ("Detail pages and CRUD URLs"),
  `docs/adr/0001-detail-views-do-not-take-a-field-list.md`
