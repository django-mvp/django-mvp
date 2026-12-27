# FS-004: Form pages

**Serves**: G3 (A short path from a Django model to a working set of pages, configured declaratively rather than written by hand), G4 (A usable front end for the Django features that ship backend machinery without one), G7 (Customization that never dead-ends, from view configuration through component override to a project's own CSS)

A form page draws a Django form inside the page layout (FS-003), sends the visitor somewhere
sensible after a valid submission, and says what happened. Every form view in the package is built
on `MVPFormBase`, which supplies the form template, the narrow page width, success messages and a
redirect chain that honours a safe `next` URL. `MVPFormView` is the form view with no model behind
it; the model form views (`MVPCreateView`, `MVPUpdateView`, `MVPDeleteView`, FS-009 to FS-011)
build on `MVPModelFormBase`. A create or update page can carry one or more sets of related rows,
declared as `InlineFormSet` classes and saved with the parent in one transaction, and any form page
renders a formset it is given. `HtmxFormMixin` makes a form view answer htmx submissions with a
partial or a client redirect.

## User stories

### US-1 — A developer builds a form page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/840

The developer subclasses `MVPFormView` with a `form_class` and a `success_url`, or uses a model
form view, and gets the form drawn in the page layout with save buttons, a success message and a
safe redirect. They change the form's look with a crispy-forms helper or the template's blocks.

**Acceptance scenarios**

1. **Given** an `MVPFormView` subclass with `form_class` and `success_url` and no template,
   **When** its URL is visited, **Then** `form_view.html` draws the form in a narrow column with
   "Save & continue" and "Save & continue editing" buttons.
2. **Given** a valid submission with a same-origin `next` (in the query string, carried as a hidden
   `next` field), **When** the form is saved, **Then** the visitor is redirected to `next`.
3. **Given** a `next` that is another origin, protocol-relative, a `javascript:` URL, a bare word,
   or `http://` on an HTTPS request, **When** the form is submitted, **Then** it is ignored and the
   next step of the chain is used. Under `DEBUG` a warning is logged.
4. **Given** no `next`, **When** a model form view is saved, **Then** `success_url` is reversed
   from the registered URL name when it is a CRUD shorthand (`"list"`, `"detail"`, `"update"` …),
   whatever `show_*_action` says, or used as a path (filled in from the record's fields, as
   Django does) when it contains `/`, else the object's `get_absolute_url()`. **Given** a
   shorthand whose URL is not registered, **Then** `NoReverseMatch` names the URL to register.
   **Given** none of these, **Then** `ImproperlyConfigured` is raised.
5. **Given** `next=detail` on a create page, **When** the new record is saved, **Then** the redirect
   uses the new record's primary key.
6. **Given** `success_message` with `%(field)s` placeholders, **When** the form is saved, **Then**
   the message is shown with values from `cleaned_data`, a missing key becoming `""`; a model form
   view also fills `%(verbose_name)s`.
7. **Given** an `MVPFormView` with no `page_title`, **When** it is drawn, **Then** the title comes
   from the class name (`ContactUsView` → "Contact Us View"), and the breadcrumb trail holds only the
   title, with no link to a list.
8. **Given** a form with a crispy `helper` whose `form_tag` is `False`, **When** the page is drawn,
   **Then** the form is drawn through the helper's layout inside the page's own `<form>`.
9. **Given** a template extending `form_view.html` that fills `before_form`, `formset`, `actions` or
   `after_form`, **When** it is drawn, **Then** that region is replaced and the rest is unchanged.

### US-2 — A developer puts sets of related rows on a form page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/840

The developer declares each related model as an `InlineFormSet` and lists it on `inlines` of a
create or update view, or adds a formset of their own to any form view's context. The page renders,
validates and saves every set with the parent.

**Acceptance scenarios**

1. **Given** an `MVPUpdateView` with `inlines = [OrderLineInline]`, **When** the page is drawn,
   **Then** the parent's fields are followed by the set, headed by its `title` (default: the related
   model's `verbose_name_plural`) and `description`, with add and remove controls.
2. **Given** a submission where any set is invalid, **When** it is posted, **Then** nothing is saved,
   every set is validated, and the page shows each error in its row or above its set.
3. **Given** a valid submission, **When** it is posted, **Then** the parent and every set are saved
   in one transaction, the success message is added and the visitor is redirected.
4. **Given** two declarations that resolve to the same prefix, **When** the page is built, **Then**
   `ImproperlyConfigured` names both classes and says to set `prefix`.
5. **Given** `fields = []` on an update view with inlines, **When** a valid submission is posted,
   **Then** the parent form is never saved; with `touch_parent` on, only its `auto_now` fields are
   written. A single set on such a page is drawn without its heading.
6. **Given** `fields = []` on a create view, or on an update view with no `inlines`, **When** the
   page is built, **Then** `ImproperlyConfigured` is raised.
7. **Given** `max_num` on a declaration, **When** the set reaches it, **Then** the add control is
   disabled and a submission over the limit is rejected; `min_num` is enforced the same way.
8. **Given** a view that puts any formset in its context as `formset`, **When** `form_view.html` is
   drawn, **Then** the formset is rendered in the form with no further configuration.
9. **Given** `<c-mvp.form.formset layout="tabular">`, **When** drawn from `sm` up, **Then** labels
   become column headings and each row lays its fields on those columns; below `sm` it is stacked.

### US-3 — A developer makes a form answer htmx submissions — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/840

The developer adds `HtmxFormMixin` in front of a form view so a form posted by htmx gets back the
form with its errors, a success component, or a client-side redirect, and can fire client events.

**Acceptance scenarios**

1. **Given** `HtmxFormMixin` and an invalid htmx POST, **When** it is answered, **Then** the
   response is `htmx_form_component` (default `mvp.form`) rendered with the bound form, status 200.
2. **Given** a valid htmx POST and `htmx_success_component`, **When** it is answered, **Then** the
   object is saved and the response is that component rendered with the view's context.
3. **Given** `htmx_redirect_on_success = True`, **When** a valid htmx POST is answered, **Then** the
   response carries `HX-Redirect` to the success URL, whatever `htmx_success_component` says.
4. **Given** neither a success component nor `htmx_redirect_on_success`, **When** a valid htmx POST
   arrives, **Then** `ImproperlyConfigured` is raised.
5. **Given** `htmx_success_components` and an `X-Success-Component` header naming a listed alias,
   **When** a valid htmx POST is answered, **Then** the paired component is used; an unknown alias
   falls back to `htmx_success_component`, and the header is ignored when the list is empty.
6. **Given** `htmx_trigger` as a name or a dict, **When** a valid htmx POST is answered, **Then**
   the response carries the event in `HX-Trigger` (or `-After-Settle`/`-After-Swap` per
   `htmx_trigger_after`).
7. **Given** a request not made by htmx, **When** the form is posted, **Then** the view behaves as
   it would without the mixin.

### US-4 — A user fills in and submits a form — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/840

A visitor fills in a form, corrects any errors, adds or removes related rows, saves, and lands
where they meant to go with a message saying it worked.

**Acceptance scenarios**

1. **Given** a form reached from a link carrying `?next=`, **When** the visitor saves it, **Then**
   they return to that page, even after first correcting validation errors.
2. **Given** a form page, **When** the visitor presses "Save & continue", **Then** they go to the
   list page, and "Save & continue editing" brings them to the record's edit page, unless the page
   was opened with its own `next`.
3. **Given** a set of rows, **When** the visitor presses the add control, **Then** a new blank row
   appears without a page load. **When** they remove a saved row and save, **Then** that record is
   deleted; removing an unsaved row drops it.
4. **Given** an invalid submission, **When** the page is drawn again, **Then** every value the
   visitor entered, including rows they added, is still there with its error beside it.
5. **Given** a phone, **When** a form page is drawn, **Then** the buttons are stacked at full width,
   and sit in a row from `md` up.

## Behaviour

### Views (`mvp.views`)

| Class | Bases | Notes |
|---|---|---|
| `NextURLMixin` (`mvp.views.edit`) | — | `get_next_candidate()`: on POST `next`, else `default_next`; on GET `next`. `get_next_url()` accepts only a value starting with `/` or containing `://` that passes `url_has_allowed_host_and_scheme` against the request host (`require_https` on a secure request); else `None`. Puts `next_url` in the context |
| `MVPFormBase` | `SuccessMessageMixin`, `BaseTemplateNameMixin`, `NextURLMixin`, `PageObjectMixin` | `base_template_name = "form_view.html"`, `page_class = "mvp-form-page"`, `page_width = PageWidth.NARROW`. `get_next_url()` resolves a CRUD shorthand from `crud_views` (`MVP_CONFIG["view_names"]`) before validating a URL. `get_success_url()`: `next`, then `success_url`, else `ImproperlyConfigured` |
| `MVPModelFormBase` | `MVPFormBase` | `get_page_title()` interpolates `%(verbose_name)s` (title-cased); `get_success_message()` adds `verbose_name`; `get_success_url()`: `next`, `success_url` (a path when it contains `/`, otherwise a shorthand reversed whatever the `show_*_action` flags say), `object.get_absolute_url()`, else `ImproperlyConfigured`. After a create, shorthand URL kwargs use the new object's pk |
| `MVPFormView` | `MVPFormBase`, `FormView` | No model needed. `success_url` used as a path, never a shorthand. Title from the class name when `page_title` is empty. `success_message` interpolated from `cleaned_data` only; empty gives no message |

The `next` hidden field, the `default_next` button values and a shorthand all go through the same
chain, and a button never overrides an explicit `next`. Rejected values fall through silently;
under `DEBUG` a `logger.warning` names them.

### `form_view.html`

Extends `page_view.html`, adds `form.media`, `formset.media` and each inline's media to `head` and
`extra_js`, and fills `page.content-wrapper` with the title and `page.content`:

| Block | Default |
|---|---|
| `before_form` | Empty, above the form |
| `formset` | `<c-mvp.form.formset>` for `formset` and for each of `inlines` |
| `actions` | "Save & continue" (`default_next=list`, primary), "Save & continue editing" (`default_next=update`, outline), and Delete when `delete_url` is set, pushed to the row's end from `md` |
| `after_form` | Empty, below the form |

The form is drawn by `<c-mvp.form>` (CSRF token, `multipart` when the form, `formset` or any inline
needs it) and `<c-mvp.form.render>`, which uses django-crispy-forms with django-mvp-forms' `daisyui`
template pack and honours a form's `helper`.

### Related row sets (`mvp.views.inline`)

`InlineFormSet` (exported from `mvp.views`), one class per related model:

| Attribute | Meaning |
|---|---|
| `model` | The related model (required; `ImproperlyConfigured` without it) |
| `fields`, `exclude`, `form`, `formset`, `extra`, `can_delete`, `fk_name` | Passed to `inlineformset_factory` |
| `min_num`, `max_num` | Also set `validate_min` / `validate_max` |
| `factory_kwargs` | Any other factory argument; wins over the shorthands |
| `prefix`, `initial`, `formset_kwargs`, `form_kwargs` | Instance arguments; `prefix` only when set |
| `title`, `description` | Heading (default `verbose_name_plural`) and help text |

Hooks: `get_factory_kwargs()`, `get_formset_class()`, `get_formset_kwargs()`, `get_title()`,
`get_description()`, `get_form_kwargs(index)` (`index` is `None` for the empty form),
`sort_forms(forms)` (display order only), `construct_formset()`.

`InlinesMixin` is on every `MVPCreateView` and `MVPUpdateView`: `inlines` (default `[]`, a no-op),
`touch_parent` (default `True`), `is_rows_only()` (`fields` set and empty), `get_inlines()`,
`get_parent_model()`, `construct_inlines()` (built once per request so an invalid submission keeps
its bound sets), `touch_parent_timestamp()`. The context gets `inlines`. `form_valid()` validates
every set with `all_valid`, then saves the parent (or touches it) and every set inside
`transaction.atomic()`, adds the success message and redirects.

### Formset components

- `<c-mvp.form.formset>`: props `formset`, `title`, `description`, `class`, `layout`
  (`stacked`/`tabular`), `add-label` ("Add row"), `remove-label` ("Remove"). Draws the management
  form, set-level errors once above the rows, one `<c-mvp.form.formset.row>` per form, and the
  add control cloned from the empty form. A row whose form has a crispy `layout` is drawn through it,
  stacked.
- Removing a row uses the `DELETE` flag and never renumbers the rows
  (docs/adr/0004-row-removal-uses-the-delete-flag-and-never-reindexes.md). Reordering rows is FS-020.
- The add/remove behaviour is two Alpine components, `mvpFormset` and `mvpFormsetRow`, built
  from `assets/js/formset.js` into the bundle. A page reached by a boosted link has them too.

### The parent, its rows, and their bookkeeping

- The **parent record** is the one object the page is about, edited through one `ModelForm` as
  on a single-form page and given by the view's `model`. On a create page it does not exist until
  the submission is saved.
- A **related row** is one record that belongs to the parent through a foreign key, given by the
  declaration's `model`. Rows are created, edited and removed on the parent's page and persist
  only when that page is submitted. `inlineformset_factory` finds the foreign key from the two
  models; where the related model has more than one relation to the parent, `fk_name` names it.
- A **row set** is those rows together with the bookkeeping that lets the submission be read
  back: a `BaseInlineFormSet`, reaching the template in the list `inlines`.

Every bookkeeping field is Django's; the page keeps them consistent:

| Field | Role on the page |
|---|---|
| `<prefix>-TOTAL_FORMS` | How many rows the submission carries. Raised by one when a row is added, never lowered |
| `<prefix>-INITIAL_FORMS` | How many rows already existed. The page never changes it |
| `<prefix>-MIN_NUM_FORMS` / `-MAX_NUM_FORMS` | The configured bounds. The server enforces both; the add control compares the rows not marked for removal with `max_num` |
| `<prefix>-<n>-id` | The primary key of a saved row, as a hidden field, so a submitted row is matched to its record |
| `<prefix>-<n>-DELETE` | Whether the row is removed. A hidden input driven by the row's state, never a checkbox |
| `__prefix__` | The index placeholder in the empty form, replaced with the new row's index when a row is added |

What a row is on submission:

| Row | `id` | `DELETE` | On submission |
|---|---|---|---|
| Saved, unchanged | yes | unset | Left alone |
| Saved, edited | yes | unset | Updated |
| Saved, removed on the page | yes | set | Deleted |
| Added on the page and filled in | no | unset | Created |
| Added on the page, then removed | no | set | Nothing; Django's `save_new_objects` skips it |
| Blank extra row, untouched | no | unset | Nothing; its form has not changed |

Where each check lives and where its message is shown:

- An invalid field: in the row's form, shown beside the field inside the row.
- A row that is inconsistent in itself: the row form's `clean()`, shown inside the row above its
  fields.
- Rows that conflict with each other: the formset's `clean()`, shown above the set.
- Too few or too many rows: Django, through `validate_min` and `validate_max`, shown above the set.
- A missing or tampered management form: Django makes the set invalid, so nothing is saved.
- The parent and every set are valid together or nothing is saved (the view).

A row marked for removal is not validated (Django skips it in `is_valid()`), so removing an
invalid row is a way to fix the page.

### htmx (`mvp.views.htmx`)

`HtmxMixin`: `htmx_trigger` (`None`, a name, or `{name: params}`), `htmx_trigger_after`
(`"receive"`, `"settle"` or `"swap"`), puts `htmx_enabled = True` in the context.
`HtmxFormMixin(HtmxMixin)`: `htmx_success_component` (`None`), `htmx_success_components`
(`()`, `(alias, component)` pairs chosen by the `X-Success-Component` header),
`htmx_form_component` (`"mvp.form"`), `htmx_redirect_on_success` (`False`); hooks
`get_htmx_success_component()` and `get_htmx_form_component()`. It tells an htmx request by its
`HX-Request` header, so it needs no middleware. On a valid htmx POST the messages queued by the save are
drained, so none appear as a stale toast on the next full page; feedback goes through
`htmx_trigger` instead. Partials are rendered with `render_component`, which has no `head` or
`body` portal.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- Forms are drawn by django-crispy-forms with django-mvp-forms' template pack, a runtime dependency
  with no per-view renderer setting (docs/adr/0029-forms-are-drawn-by-django-mvp-forms.md,
  docs/adr/0006-crispy-forms-is-a-runtime-dependency.md).
- `next` is accepted only after `url_has_allowed_host_and_scheme` against the request's own host, so
  a form can never become an open redirect; a bare word must be a known shorthand.
- A submit button's destination (`default_next`) only applies when the caller gave no `next`.
- A row set is declared as its own class named after Django admin's inlines and
  `inlineformset_factory`'s parameters, and listed on the view
  (docs/adr/0007-a-row-set-is-declared-as-its-own-class.md,
  docs/adr/0018-row-sets-are-available-on-every-model-form-page.md).
- The parent and every set save in one transaction after every set is validated, so a page never
  half-saves (docs/adr/0005-the-inline-view-save-path.md,
  docs/adr/0008-the-inline-pages-save-path-across-many-sets.md).
- A rows-only page touches the parent's `auto_now` fields with `update_fields` instead of saving it,
  so a concurrent change to another column is not overwritten
  (docs/adr/0009-a-rows-only-page-touches-the-parent-rather-than-saving-it.md).
- Removing a row, saved or not, sets the same `DELETE` flag and leaves Django to decide what it
  means: an unsaved row is never created and a saved one is deleted, so the page has no separate
  path for the two.
- Rendering a formset is generic; which view configured it does not matter
  (docs/adr/0002-formset-rendering-is-generic-the-configured-view-is-not.md,
  docs/adr/0003-the-packaged-component-owns-formset-structure.md).
- `absolute_max` is never derived from `max_num`, because Django counts deleted rows in
  `TOTAL_FORMS` and a valid submission would be cut short.
- Every form page uses the narrow width; a view widens it with `page_width` (FS-003).

## Out of scope

- What create, update and delete pages add of their own (titles, delete confirmation, related
  objects summary): FS-009, FS-010, FS-011.
- Reordering rows in a set: FS-020.
- Inline create on a list page: FS-005.

## Code

- `mvp/views/edit.py` (`NextURLMixin`, `MVPFormBase`, `MVPModelFormBase`, `MVPFormView`)
- `mvp/views/inline.py` (`InlineFormSet`, `InlinesMixin`), `mvp/views/htmx.py` (`HtmxMixin`, `HtmxFormMixin`)
- `mvp/templates/form_view.html`, `mvp/templates/cotton/mvp/form/` (`index.html`, `render.html`, `formset/`)
- `mvp/templatetags/mvp.py` (formset filters), `assets/js/formset.js`
- Docs: `docs/views.md` (Forms, Plain form pages, A parent and its related rows, htmx), `docs/formsets.md`
