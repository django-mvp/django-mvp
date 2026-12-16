# FS-010: Update page

**Serves**: G3 (A short path from a Django model to a working set of pages, configured declaratively rather than written by hand)

The update page edits an existing record. `MVPUpdateView` is Django's `UpdateView` drawn inside
the application shell, with a heading named after the model, a breadcrumb trail through the list
and the record, two save buttons, and a Delete button when the view offers one. A developer gets a
working page by setting `model` and `fields`. A user of the site changes the record and saves, or
goes on to delete it.

Behaviour every form page shares (where a save redirects to, `next`, success messages in general,
`MVPFormBase`, htmx forms, formsets and related row sets on the same page) is FS-004. The
`form_view.html` layout and its two save buttons are as described in FS-009. Links to the model's
other pages are FS-007; the delete page itself is FS-011.

## User stories

### US-1 — A developer gives a model an update page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/837

The developer subclasses `MVPUpdateView` with `model` and either `fields` or a `form_class`,
registers it under the model's update URL name, and turns on the links it should offer: the list
and the record in the breadcrumb trail, and the Delete button.

**Acceptance scenarios**

1. **Given** a view with only `model = Product` and `fields`, **When** a product's update page is
   requested, **Then** it renders with the heading "Update Product", the trail
   "Products" → `str(product)` → "Update Product", and the form filled with the record.
2. **Given** `show_list_action` and `show_detail_action` on, **When** the page renders, **Then**
   the first crumb links to the list and the second to the record's detail page; each is plain
   text while its flag is off.
3. **Given** `show_delete_action = True` and a delete route, **When** the page renders, **Then**
   a Delete button sits after the save buttons, linking to the delete page with
   `?back=<this page>&next=<list page>`.
4. **Given** `show_delete_action` off, **When** the page renders, **Then** no Delete button is
   drawn and `delete_url` is `""`.
5. **Given** `show_update_action` left at its default `False`, **When** the Delete button's link
   is built, **Then** its `back` parameter still holds this page's URL.
6. **Given** `page_title` or `success_message` set on the view, **When** the page renders or a
   save succeeds, **Then** the view's own text is used, with `%(verbose_name)s` filled in.

### US-2 — A user edits a record — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/837

The user opens a record's update page, sees where they are in the trail, changes the fields and
saves. They can leave for the delete page from the same form.

**Acceptance scenarios**

1. **Given** a valid change, **When** the user selects "Save & continue", **Then** the record is
   saved and the next page shows "product successfully updated.".
2. **Given** an invalid change, **When** the user saves, **Then** nothing is saved and the form is
   drawn again with the errors shown.
3. **Given** a view that shows the update action, **When** the user selects "Save & continue
   editing" and the save succeeds, **Then** they come back to the same update page.
4. **Given** the Delete button on a view that shows the list action, **When** the user follows
   it and then selects Back on the delete page, **Then** they return to this update page;
   **When** they confirm the deletion instead, **Then** they land on the list page.

## Behaviour

### `MVPUpdateView` (`mvp.views`)

Bases: `InlinesMixin`, `MVPModelFormBase`, `django.views.generic.UpdateView`.

| Attribute / method | Value | Notes |
| --- | --- | --- |
| `page_title` | `_("Update %(verbose_name)s")` | Filled with the title-cased `verbose_name`. A falsy `page_title` gives `""`. |
| `page_type` | `"form"` | |
| `page_class` | `"mvp-form-page mvp-update-page"` | Rendered with `mvp-page` first and `<model_name>-page` last. |
| `page_width` | `PageWidth.NARROW` | Set on `MVPFormBase`. |
| `success_message` | `_("%(verbose_name)s successfully updated.")` | `MVPModelFormBase.get_success_message()` fills `%(verbose_name)s` with `verbose_name` as the model declares it (not title-cased) and other placeholders from `cleaned_data`. |
| `base_template_name` | `"form_view.html"` | Fallback after `<app_label>/<model_name>_form.html`. |
| `get_breadcrumbs()` | `[list, str(object), page title]` | List `href` from `resolve_crud_url("list")`, record `href` from `resolve_crud_url("detail")`; a `None` href is drawn as plain text. |
| `get_delete_url()` | | `resolve_crud_url("delete")` plus `?back=` (this page's URL, reversed directly so it is not gated by `show_update_action`, `""` if it does not reverse) and `&next=` (`resolve_crud_url("list")`; while the list link is not shown it is the text `None`, which the delete page rejects as a `next` value). `""` when the delete link is not shown. |
| context `delete_url` | `get_delete_url()` | `form_view.html` draws the Delete button (`variant="error"`, pushed to the far end from `md` up) when it is truthy. |
| `inlines` | unset | Related row sets edited with the record. `fields = []` edits only the row sets (FS-004). |

## Out of scope

- Restricting who may edit: add an access mixin to the view. `show_update_action` on another page
  only hides the link to this one (FS-007).
- Optimistic locking or detecting concurrent edits.

## Code

- `mvp/views/edit.py` (`MVPUpdateView`, `MVPModelFormBase`)
- `mvp/templates/form_view.html`
- Tests: `tests/test_views/test_edit.py`
- Docs: `docs/views.md` ("Forms: create / update / generic", "Reaching it from the update page")
