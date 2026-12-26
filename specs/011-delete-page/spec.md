# FS-011: Delete page

**Serves**: G3 (A short path from a Django model to a working set of pages, configured declaratively rather than written by hand), G4 (A usable front end for the Django features that ship backend machinery without one)

The delete page asks a user to confirm deleting one record. `MVPDeleteView` is Django's
`DeleteView` drawn inside the application shell. It warns that deletion is permanent, can list
the related records the deletion would take with it, refuses a deletion that a protected relation
blocks, and can ask the user to type the record's name before the Delete button works. A user of
the site confirms the deletion and lands on the list page, or goes back.

The page is a form page laid out by `delete_view.html`, which extends the `form_view.html` layout
(FS-009). Shared form behaviour (`next` handling, `MVPFormBase`) is FS-004. Links to the model's
other pages, and how the update page's Delete button reaches this page, are FS-007 and FS-010.

## User stories

### US-1 — A developer gives a model a delete page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/837

The developer subclasses `MVPDeleteView` with `model`, registers it under the model's delete URL
name, and chooses how much the page asks of the user: nothing beyond a confirming click, a summary
of the cascade, or the record's name typed in.

**Acceptance scenarios**

1. **Given** a view with only `model = Product`, **When** a product's delete page is requested,
   **Then** it renders with the heading "Delete Product", the trail
   "Products" → `str(product)` → "Delete Product", a warning that the deletion is permanent, and
   a "Confirm delete" button.
2. **Given** `show_related_objects = True` and a record with cascading children, **When** the
   page renders, **Then** an alert lists those records grouped under each model's plural name,
   each group capped at `related_objects_max_per_group` with "… and N more" past the cap.
3. **Given** `related_objects_attrs = {"variant": "warning"}`, **When** the summary renders,
   **Then** it is a warning alert instead of the default info alert.
4. **Given** `require_confirmation = True`, **When** the page renders, **Then** it shows the value
   to type and a confirmation field, and the Delete button is disabled until the field matches.
5. **Given** `get_confirmation_value()` returning `self.object.sku` and `confirmation_label` set,
   **When** the page renders, **Then** the user is asked for the SKU under that label.
6. **Given** no `next`, no `success_url` and no URL registered under the list action's name,
   **When** a deletion succeeds, **Then** `NoReverseMatch` names the URL to register and says to
   set `success_url` instead.

### US-2 — A user deletes a record — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/837

The user reaches the page from a record's Delete button, reads what the deletion will do, and
confirms it or goes back.

**Acceptance scenarios**

1. **Given** a record that nothing protects, on a view with a registered list URL, **When** the
   user confirms, **Then** the record (and
   anything it cascades to) is deleted, and they land on the list page with the message
   "product successfully deleted.".
2. **Given** the user arrived from the update page's Delete button, **When** they select Back,
   **Then** they return to that update page and nothing is deleted.
3. **Given** a record that a `PROTECT` or `RESTRICT` relation blocks, **When** the user opens the
   page, **Then** an error alert says it cannot be deleted and lists the blocking records, and
   there is no Delete button or confirmation field.
4. **Given** that blocked record, **When** a delete request is posted anyway, **Then** nothing is
   deleted and the same page is returned with status 200.
5. **Given** type-to-confirm, **When** the user submits a value that does not match (including
   an empty one), **Then** nothing is deleted and the field shows "The value you entered does not
   match. Please try again.".
6. **Given** type-to-confirm, **When** the user types the exact value, **Then** the Delete button
   becomes active and confirming deletes the record.
7. **Given** a record blocked by, or cascading to, records of a model the user has no `view`
   permission on, **When** the page renders, **Then** it shows how many of that model there are
   and does not name them. Records of a model the user may view are named as before.
8. **Given** a view that overrides `filter_related_objects` or `get_protected_display`, **When**
   the page renders, **Then** it names only the records those hooks return and counts the rest.

## Behaviour

### `MVPDeleteView` (`mvp.views`)

Bases: `MVPModelFormBase`, `django.views.generic.DeleteView`.

| Attribute / method | Default | Notes |
| --- | --- | --- |
| `base_template_name` | `"delete_view.html"` | Fallback after `<app_label>/<model_name>_confirm_delete.html`. |
| `page_class` | `"mvp-delete-page"` | Rendered as `mvp-page mvp-delete-page <model_name>-page`. |
| `page_width` | `PageWidth.NARROW` | |
| `page_title` | `_("Delete %(verbose_name)s")` | Filled with the title-cased `verbose_name`. |
| `success_message` | `_("%(verbose_name)s successfully deleted.")` | `verbose_name` as the model declares it; other placeholders become `""`. |
| `show_related_objects` | `False` | Show the cascade summary. |
| `related_objects_max_per_group` | `25` | Records listed per model before the overflow note. |
| `related_objects_attrs` | `{"variant": "info"}` | Passed to the summary's `<c-alert>`; replaces the default rather than adding to it. Its `icon`, else its `variant`, names the alert's icon. |
| `require_confirmation` | `False` | Swap in `DeleteConfirmForm`. |
| `confirmation_label` | `_("Type the name to confirm")` | The confirmation field's label. |
| `can_view_related(model)` | the model's `view` permission | Whether the user may be shown the names of that model's records. |
| `filter_related_objects(model, instances)` | all of them when `can_view_related(model)`, else none | The related records the summary may name. The rest are counted. |
| `get_protected_display(objs)` | those of a model `can_view_related` allows | The blocking records the page may name. The rest are counted per model. |
| `get_confirmation_value()` | `str(self.object)` | The text the user must type. |
| `get_breadcrumbs()` | `[list, str(object), page title]` | Each `href` from `resolve_crud_url()`; plain text when not shown. |
| `get_back_url()` | | A `?back=` URL that passes `url_has_allowed_host_and_scheme` for this host; else the list URL; else `object.get_absolute_url()` (`""` if it raises `NoReverseMatch`); else `""`, and no Back button. |
| `get_success_url()` | | Validated `next` or action shorthand; else `success_url` (a path when it contains `/`, filled in from the record before it goes; otherwise an action shorthand reversed whatever the `show_*_action` flags say); else the registered list URL, else `NoReverseMatch` naming it. Never `get_absolute_url()`: the record is gone. |
| `form_valid()` | | Works out the success URL, deletes the object, adds the success message with `messages.success`, redirects. |
| `post()` | | Re-checks protection first; a protected record re-renders the page without validating the form. |

Context added: `is_protected`, `protected_objects` (the blocking records the user may be shown),
`protected_hidden` (a list of `(plural model name, count)` for the rest), `related_objects` (a list
of `(plural model name, records, overflow count)`, empty unless `show_related_objects` and not
protected), `related_hidden` (a list of `(plural model name, count)` for models whose records the
user may not be shown), `related_objects_attrs`, `require_confirmation`, `confirmation_value`,
`confirmation_label`, `back_url`. On a protected record `form` is `None`.

The cascade is read with Django's `Collector` on the record's database, once per request,
including the cascades Django would run as fast deletes. Those are counted, and only the rows
the summary lists are loaded; without `show_related_objects` none are. The names shown do not
follow the view's `get_queryset()`. `ProtectedError` and `RestrictedError` from the collector mark
the record protected.

### `DeleteConfirmForm` (`mvp.forms`)

One `CharField`, `confirmation` (label "Confirmation" unless `confirmation_label` is given,
`autocomplete="off"`). The entry is stripped and must equal `confirmation_value`; with
`confirmation_value=None` any non-empty entry passes.

### `delete_view.html`

Extends `form_view.html`.

| Block | Content |
| --- | --- |
| `before_form` | Protected: an error alert naming the blocking records. Otherwise: a warning alert ("You are about to permanently delete this record. This action cannot be undone."), the related-records alert when there is one, and with type-to-confirm the line "To confirm, type **value** below:". |
| `actions` | "Back" (outline, arrow icon) when `back_url` is set. Unless protected: "Confirm delete" (`variant="error"`), or with type-to-confirm a "Delete" button starting `disabled`. |
| `extra_js` | With type-to-confirm, a small script that enables the Delete button only while `id_confirmation` equals the expected value. The server check stands on its own. |

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **A blocked deletion is a page, not an error.** Protection is found before the user commits,
  and a forced POST gets the same explanation back rather than reaching `ProtectedError`.
- **Type-to-confirm is checked on the server.** The script only decides when the button is
  clickable; the form refuses a mismatch whatever the browser sent.
- **After a deletion the page falls back to the list, never the record's own URL**, because the
  record no longer exists.

## Out of scope

- Soft deletion or undo.
- Restricting who may delete: add an access mixin to this view (FS-007).
- Deleting several records at once.

## Code

- `mvp/views/edit.py` (`MVPDeleteView`), `mvp/forms.py` (`DeleteConfirmForm`)
- `mvp/templates/delete_view.html`
- Tests: `tests/test_views/test_edit.py`
- Docs: `docs/views.md` ("Delete flows")
