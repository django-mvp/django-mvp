# FS-009: Create page

**Serves**: G3 (A short path from a Django model to a working set of pages, configured declaratively rather than written by hand)

The create page adds a new record. `MVPCreateView` is Django's `CreateView` drawn inside the
application shell, with a heading and breadcrumb trail named after the model, two save buttons,
and a success message that names what was created. A developer gets a working page by setting
`model` and `fields`. A user of the site fills in the form, saves, and is told the record was
created.

Behaviour every form page shares (where a save redirects to, `next`, success messages in general,
`MVPFormBase`, htmx forms, formsets and related row sets on the same page) is FS-004. Links to
the model's other pages are FS-007. Creating a record from a list page without leaving it is
FS-005.

## User stories

### US-1 — A developer gives a model a create page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/837

The developer subclasses `MVPCreateView` with `model` and either `fields` or a `form_class`, and
registers it under the model's create URL name. Title, success message, width and template can
each be changed by an attribute or the matching `get_*()` method.

**Acceptance scenarios**

1. **Given** a view with only `model = Product` and `fields`, **When** the page is requested,
   **Then** it renders inside the shell with the heading "Create Product", the trail
   "Products" → "Create Product", the form, and the two save buttons.
2. **Given** a model with `verbose_name = "order line"`, **When** the page is requested,
   **Then** the heading reads "Create Order Line".
3. **Given** `page_title = _("New %(verbose_name)s")`, **When** the page is requested, **Then**
   the heading reads "New Product". **Given** `page_title = ""`, **Then** there is no heading
   text.
4. **Given** `success_message = _("%(name)s was added.")` and a valid submission with
   `name="Widget"`, **When** the record is saved, **Then** the message reads "Widget was added.".
   A placeholder missing from `cleaned_data` becomes an empty string, never a `KeyError`.
5. **Given** `show_list_action = True`, **When** the page renders, **Then** the first breadcrumb
   links to the list page; without it, the crumb is plain text.
6. **Given** `products/product_form.html` extending `form_view.html`, **When** the page
   renders, **Then** that template is used, and its `before_form`, `formset`, `actions` and
   `after_form` blocks can be overridden.

### US-2 — A user creates a record — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/837

The user opens the create page, fills in the form and saves. They land on the next page with a
message confirming what was created, or stay on the form with the errors shown.

**Acceptance scenarios**

1. **Given** a valid form, **When** the user selects "Save & continue", **Then** the record is
   saved and the next page (the list page when the view shows the list action) shows the
   message "Product successfully created.".
2. **Given** an invalid form, **When** the user saves, **Then** nothing is saved and the page is
   drawn again with the same heading and trail and the field errors shown.
3. **Given** a view that shows the update action, **When** the user selects "Save & continue
   editing", **Then** the record is saved and they land on its update page.
4. **Given** a phone-width screen, **When** the user reaches the buttons, **Then** they are
   stacked full width; from the `md` breakpoint up they sit in a row.

## Behaviour

### `MVPCreateView` (`mvp.views`)

Bases: `InlinesMixin`, `MVPModelFormBase`, `django.views.generic.CreateView`.
`MVPModelFormBase` extends `MVPFormBase` (FS-004), which brings `PageObjectMixin` (FS-007).

| Attribute / method | Value | Notes |
| --- | --- | --- |
| `page_title` | `_("Create %(verbose_name)s")` | `get_page_title()` fills `%(verbose_name)s` with the title-cased `verbose_name`. A falsy `page_title` gives `""`. |
| `page_type` | `"form"` | Title layout from `MVP_CONFIG["page_title"]["layout"]["form"]`. |
| `page_class` | `"mvp-form-page mvp-create-page"` | Rendered with `mvp-page` first and `<model_name>-page` last. |
| `page_width` | `PageWidth.NARROW` | Set on `MVPFormBase`. |
| `success_message` | `_("%(verbose_name)s successfully created.")` | `get_success_message()` fills `%(verbose_name)s` with the title-cased `verbose_name` and every other placeholder from `cleaned_data`. |
| `base_template_name` | `"form_view.html"` | Fallback after Django's `<app_label>/<model_name>_form.html`. |
| `directory` | `[]` | The page draws no action buttons of its own. |
| `get_breadcrumbs()` | list link, then the page title | From `PageObjectMixin`. |
| `inlines` | unset | Related row sets saved with the record (FS-004). |

`get_url_kwargs()` falls back to the new record's primary key once it is saved, so a redirect to
`"detail"` or `"update"` (a `success_url` shorthand or the "Save & continue editing" button)
reaches the new record. Where each button and `success_url` lead, and the order they are tried
in, is FS-004.

### `form_view.html`

Extends `page_view.html` (FS-003). The title, then `before_form`, the form (posting to
`request.path`, carrying a validated `next` as a hidden field), the `formset` block, the
`actions` block, then `after_form`, all in one column of the page's width. The default `actions`:

| Button | Submits | Look |
| --- | --- | --- |
| "Save & continue" | `default_next=list` | primary, arrow icon |
| "Save & continue editing" | `default_next=update` | primary, outline |

The form's media is added to the head and the end of the page.

## Out of scope

- Restricting who may create: add `LoginRequiredMixin` or `PermissionRequiredMixin` to the view.
- Registering URLs: the project writes the URL pattern.

## Code

- `mvp/views/edit.py` (`MVPCreateView`, `MVPModelFormBase`)
- `mvp/templates/form_view.html`
- Tests: `tests/test_views/test_edit.py`
- Docs: `docs/views.md` ("Forms: create / update / generic")
