# FS-005 research

Built from:

- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/015-mvp-list-view/research.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/021-list-inline-create/research.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/041-list-filters-from-a-filterset/research.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/014-list-search-ordering/research.md (sections 1, 3, 4 and 7 only: the sort's three-part options, the django-filter integration, the search context values and django-filter as an optional dependency, which the filterset research below replaces)

## MVPListView — Item Templates and Composed List Page

**Feature**: FS-005 | **Date**: 2026-05-06 | **Phase**: 0

### Decision Log

#### R1: Are any upstream dependencies still partially implemented?

**Decision**: Yes — `MVPListViewMixin.get_page_title()` is a stub (`pass`), and
`directory` is not set on `MVPListViewMixin` (inherits `[]` from `CRUDDirectoryMixin`).
`MVPListView` lacks `paginate_by`. Everything else (`SearchOrderMixin`, `CRUDDirectoryMixin`,
`PageMixin`, `get_list_item_template()`, `get_context_data()`) is already implemented and
tested.

**Rationale**: Reading `mvp/views/list.py` directly. These are the only three code gaps.

**Alternatives considered**: None — this is a factual audit.

---

#### R2: What does `get_list_item_template()` currently do?

**Decision**: Already complete. Returns `self.list_item_template` if set; otherwise derives
`"{app_label}/{model_name}_list_item.html"` from `self.model._meta`. Raises `AttributeError`
with an informative message when `model` is not set and `list_item_template` is falsy.

**Rationale**: Reading `mvp/views/list.py` lines 303–330. Matches FR-001, FR-002, FR-003,
FR-004, FR-014, FR-015 exactly. No changes needed.

**Alternatives considered**: None — implementation already satisfies spec.

---

#### R3: How should `get_page_title()` access the model's verbose name plural?

**Decision**: `self.model._meta.verbose_name_plural.title()`. This is the same pattern used
elsewhere in the codebase (e.g., `PageObjectMixin.get_list_title()`). The `model_meta`
cached property (from `ModelInfoMixin`) is also available but is not needed here since
`MVPListViewMixin` already has `model` via `ListView`.

**Rationale**: Consistent with existing codebase; `_meta` is the canonical Django API for
model metadata.

**Alternatives considered**: Using `self.model_meta.verbose_name_plural` — equivalent but
adds an indirect hop through `ModelInfoMixin.model_meta` when `self.model` is directly
available from `ListView`.

---

#### R4: Does `get_list_item_template()` handling of empty string match FR-002?

**Decision**: Yes. The current implementation uses `if self.list_item_template:` (truthiness
check), so an empty string `""` falls through to auto-discovery. This satisfies the edge
case in the spec.

**Rationale**: Python truthiness: `bool("") == False`.

---

#### R5: Is `paginate_by = 24` safe as a class-level default on `MVPListView`?

**Decision**: Yes. Django's `ListView` honours any value of `paginate_by`; `None` means no
pagination. Setting `24` on `MVPListView` does not affect `MVPListViewMixin` itself (which
sets no default), so developers using `MVPListViewMixin` directly with a different base
class retain full control.

**Rationale**: Standard Django ListView design; no special handling required.

---

#### R6: Are there E2E tests needed for this feature?

**Decision**: No new E2E test file is required. This feature changes only Python view
behaviour (context injection, `get_page_title()`, `directory` scoping, `paginate_by`).
The rendered HTML output of `list_view.html` is unchanged. Existing `test_list_view.py`
unit tests cover all acceptance criteria. If a future spec adds UI elements that exercise
these new context keys, E2E tests should be added then.

**Rationale**: Constitution Principle VIII: E2E tests required when user-visible behaviour
changes. No template HTML changes in this PR.

---

### All NEEDS CLARIFICATION Resolved

None present. All dependencies confirmed implemented. Implementation can proceed directly
to Phase 1.

## List View Inline Create

**Feature**: FS-005
**Date**: 2026-06-02
**Status**: Complete — no NEEDS CLARIFICATION items remain

---

### 1. `?next=` Redirect Support in `MVPCreateView`

**Question**: Does `MVPCreateView` already honour the `?next=` query parameter so the modal form action can redirect back to the list page after a successful create?

**Finding**: Yes, fully implemented. `NextURLMixin` (`mvp/views/edit.py:25`) is composed into `MVPFormBase` and therefore into `MVPModelFormBase` and `MVPCreateView`. The mixin:

- Reads `?next=` from the POST body on POST, or from the query string on GET
- Validates the candidate URL with `url_has_allowed_host_and_scheme` (open-redirect protection)
- Rejects bare words that don't start with `/` or contain `://`
- Also supports CRUD shorthands (e.g. `"list"`) resolved via `resolve_crud_url()`
- Priority in `get_success_url()`: `next_url` → `success_url` → list URL → error

**Decision**: No changes needed to `MVPCreateView`. The modal form action URL only needs to append `?next={{ request.path }}` in the template; the create view already handles it.

**Alternative considered**: Adding a dedicated `?back=` parameter (as used by `MVPDeleteView`). Rejected — `next` is the Django standard, already validated and used by `MVPCreateView`.

---

### 2. Permission Gating for `create_form` Injection

**Question**: How should `MVPListViewMixin.get_context_data()` check permission before injecting `create_form`, given that the spec requires the check to be independent of `create_url` availability?

**Finding**: `CRUDDirectoryMixin` (from which `MVPListViewMixin` inherits) defines `has_create_permission = False` as a class attribute. The existing `resolve_crud_url()` method checks it via:

```python
perm = getattr(self, f"has_{action}_permission", None)
allowed = perm(self.request.user) if callable(perm) else bool(perm)
```

This pattern handles both `has_create_permission = True` (boolean) and `has_create_permission = staticmethod(lambda user: user.is_staff)` (callable).

**Decision**: Replicate the same two-liner permission check inside `MVPListViewMixin.get_context_data()` — read `self.has_create_permission`, evaluate it (callable or bool), and only inject `create_form` when it resolves to `True`. Do not call `resolve_crud_url("create")` for this check (per FR-004 and Q3 answer: `create_form` is independent of `create_url`).

**Alternative considered**: Exposing a shared `_check_permission(action)` helper on `CRUDDirectoryMixin`. Rejected — adds an extra method for a two-line pattern; not worth the abstraction.

---

### 3. Context Key for Modal Metadata

**Question**: Should `create_modal_title` be passed as a top-level context variable, or bundled into a `create_modal` dict alongside the form?

**Finding**: The existing list view template uses flat top-level context keys (`create_form`, `filter`, `directory`, `page`, etc.). Bundling into a dict would require template changes to access `create_modal.form` instead of `create_form`.

**Decision**: Pass as two separate top-level context keys: `create_form` (form instance) and `create_modal_title` (string). This is consistent with the existing template and requires the smallest template change (replacing the hardcoded `"Create product"` string with `{{ create_modal_title }}`).

---

### 4. `create_modal_title` Default Formula

**Question**: What is the exact default string for the auto-derived modal title?

**Finding**: Django's `model._meta.verbose_name` returns the lower-case singular name (e.g. `"product"`). The pattern `verbose_name.title()` capitalises it to `"Product"`. This is consistent with how `MVPModelFormBase.get_page_title()` formats its titles.

**Decision**: Default = `f"Add {self.model._meta.verbose_name.title()}"`, e.g. `"Add Product"`. Overridable via `create_modal_title` class attribute. The mixin injects the resolved title under the key `create_modal_title` in context.

---

### 5. Cotton Template Changes Scope

**Question**: Which templates require changes, and are any Cotton `django-cotton-bs5` prebuilt components available that we should prefer?

**Finding**:

- `mvp/templates/list_view.html` — has a hardcoded `title="{% trans "Create product" %}"` and a hardcoded `action="{{ directory.create_url }}"` with no `?next=`. Both need updating.
- `mvp/templates/cotton/list/toolbar.html` — already has the correct three-state conditional logic. No changes required.
- The `<c-form>` and `<c-modal>` components used in the modal are `django-cotton-bs5` prebuilt components — no new components needed.
- The `<c-button>` component in the toolbar already has `data-bs-toggle="modal"` / `href=` variant selection.

**Decision**: Minimal template changes — only `list_view.html` needs updates. No new Cotton components required. No djlint violations expected from the changes.

---

### 6. Test Coverage Strategy

**Question**: What can be covered by pytest/Django test client vs what requires Playwright?

**Finding per Constitution VIII (Simplicity Mandate)**:

- Context injection (`create_form` present/absent) → Django test client (`Client.get()`)
- Permission gating (boolean and callable) → Django test client
- Toolbar HTML states (modal button / link button / no button) → Django test client response content
- Modal open/close, Bootstrap JS-driven interaction → **Playwright required** (genuine browser behaviour)
- Form submission via modal and `?next=` redirect → Playwright (multi-step navigation with browser state)

**Decision**: Unit/integration tests in `tests/test_views/test_list_view.py`; E2E Playwright tests in `tests/test_views/test_list_view_e2e.py` (new file, following the naming pattern of `test_edit_view_e2e.py`).

---

### Summary of Decisions

| Decision | Choice | Rationale |
|---|---|---|
| `?next=` in create view | Already supported — no changes | `NextURLMixin` already handles it |
| Permission check in list view | Read `has_create_permission` directly; evaluate callable or bool | Independent of `create_url`; reuse same 2-line pattern |
| Context keys | Two flat keys: `create_form` + `create_modal_title` | Consistent with existing template conventions |
| Modal title default | `f"Add {model._meta.verbose_name.title()}"` | Consistent with MVPModelFormBase pattern |
| Template changes | Only `list_view.html` (title + action with ?next) | Toolbar already correct |
| Test split | pytest for context/HTML; Playwright for modal JS interaction | Constitution VIII Simplicity Mandate |

## Search and sort before the filterset

From the research for `014-list-search-ordering` (2026-05-06), the search and ordering mixins
that the filterset work below replaced. Only the parts the filterset work builds on or reverses
are kept here.

### 1. OrderEntry Data Structure (FR-006a)

**Decision**: Three-tuple `(public_key, label, orm_expression)`

**Rationale**: The spec requires that the value matched by `?o=` (the public key) is an arbitrary developer-chosen string that need not match the underlying ORM field name. A three-tuple separates these concerns explicitly:

- `public_key` (str): Matched against `?o=` query parameter. Developer-chosen; never required to equal a DB column name.
- `label` (str): Human-readable description shown in the UI.
- `orm_expression` (str): ORM field name passed to `queryset.order_by()`. May have a leading `-` for descending order. Never exposed in the URL.

**Alternatives considered**:

- *Two-tuple `(value, label)`* (current implementation): `value` serves as both the public key and the ORM expression. This directly exposes DB column names in `?o=`. Rejected per FR-006a.
- *Dict `{'key': ..., 'label': ..., 'field': ...}`*: More readable but more verbose to declare and iterate. Three-tuple is idiomatic for ordered lookup tables in Python.
- *Backward-compat shim* (detect two-tuple vs three-tuple at runtime): Adds branching complexity, makes docstrings harder to write clearly, and obscures the security guarantee. Rejected. Since the package is alpha (v0.1.1), a clean breaking change is acceptable.

**Impact**: The existing demo `order_by` declarations use two-tuples and must be migrated to three-tuples in the same PR.

---

### 3. django_filters Integration (FR-011)

**Decision**: The required integration is achieved purely through MRO convention: `class MyView(SearchOrderMixin, FilterView)`. No special-case code is needed in the mixins.

**Rationale**: With `class MyView(SearchOrderMixin, FilterView)`:

```
SearchMixin.get_queryset()
  → OrderMixin.get_queryset()
      → FilterView.get_queryset()   ← returns filterset-filtered queryset
    ← applies ordering on filtered queryset
  ← applies search+distinct on ordered+filtered queryset
```

`FilterView.get_queryset()` reads `self.filterset` and returns the filtered queryset. The search and ordering mixins operate on that result via `super().get_queryset()`. No mixin resets or replaces the filtered queryset.

**The convention must be documented** in class docstrings and the quickstart as a required pattern. Reversing the order (`class MyView(FilterView, SearchOrderMixin)`) silently bypasses search and ordering.

---

### 4. `is_searchable` / `search_query` Context Sentinels (FR-003 / FR-004)

**Decision**: Always inject `is_searchable` and `search_query` regardless of whether `search_fields` is configured.

**Implementation**: The existing `SearchMixin.get_context_data()` already does this unconditionally:

```python
context["search_query"] = self.request.GET.get("q", "")
context["is_searchable"] = bool(self.search_fields)
```

No code change is needed for this requirement; only the docstring needs updating to document this guarantee.

---

### 7. No New Dependencies

**Decision**: No new dependencies are required. `django_filters` remains an optional dev dependency (`DEP004` in `pyproject.toml`). All mixin code works identically whether or not `django_filters` is installed. The `MVPFilteredListView` conditional import already handles the optional case.

## Search, sort and filters from a filterset

Investigated on 2026-10-19, against `origin/main` at 0e097f5 (after #546) and the approved sketch
at df4d6ec. django-filter 26.2, daisy-cotton 0.2.0, django-mvp-forms 0.5.0, Django 6.1.

### Planning notes, answered

Each of Sam's planning notes (`planning-notes.md`), in his words, then adopted or not, and why.

**One form wraps the toolbar fields, the Filter button and the filter modal; Add sits outside
it.** Adopted, with one change the sketch found: the Filter button only opens the modal, so it
sits outside the form too, next to Add, and the two wrap together at the end of the row. The form
holds the toolbar fields and the dialog. Add's create dialog is never inside the filter form. The
sort's control sits outside the form as well (FR-010 puts it at the end of the row); its one input
names the form with the `form` attribute.

**`display: contents` on the form.** Adopted. The sketch confirmed that the form's children take
part in the toolbar's flex row, at 1440, 1200 and 390 pixels.

**Rebuild `c-mvp.modal` on daisy-cotton 0.2.0's `c-modal`.** Adopted. 0.2.0's `c-modal`
(`daisy_cotton/templates/cotton/modal.html`) closes with `type="button"` buttons that call
`close()`, holds no form, and names the dialog with `aria-labelledby`. `c-mvp.modal` keeps its
props (`id`, `size`, `position`, `closable`, `class`) and its slots (`actions`, `footer`,
`footer_end`) and draws its card inside `c-modal`'s box. ADR 0032 governs the call: isolated,
`only`, with every value passed explicitly.

**daisy-cotton 0.2.0 is breaking: `c-alert`'s variant no longer picks an icon.** Adopted. The
seven alerts that relied on it are in `mvp/account/login.html`, `mvp/account/_development_notice.html`,
`cotton/mvp/messages.html`, `cotton/mvp/form/formset/index.html` and `delete_view.html` (three).
Each passes the icon the variant used to choose: daisy-cotton 0.1.3's alert drew
`<c-icon name="{{ variant }}">` when no icon was given, so each alert passes `icon` equal to its
variant (the messages alert passes the mapped variant it already computes). The whitespace change around `link`, `badge`,
`kbd`, `status`, `icon` and `button` is checked by rendering every demo page in the suite that
already does so; no template relies on that space in a way a test pins. Pin becomes
`daisy-cotton (>=0.2,<0.3)`.

**Fields drawn inside the filter form must not draw a `<form>` of their own.** Adopted. The modal
draws each field with `{{ field|as_crispy_field }}`, which writes no form tag. `c-mvp.form` is not
used inside the filter form.

**Search and sort filters on django-filter's public Filter interface; a thin sort filter taking
`(key, label, columns)`.** Adopted. `SearchFilter(CharFilter)` and `SortFilter(ChoiceFilter)` in a
new public module, `mvp/filters.py`, each overriding only `filter()`. django-filter's own
`OrderingFilter` was rejected: it accepts comma-separated keys, so a reader can combine orders the
developer never offered, and it has no tiebreak.

**`FilterView`'s `strict` mode; `strict = False` should give "ignore the bad value".** Not adopted
as written. `FilterView` is not used at all (see "The list view and its filterset" below), so
`strict` does not arise. `BaseFilterSet.qs` validates the form and then filters by
`form.cleaned_data`, which holds only the fields that validated, so an invalid value is already
dropped for its own field alone. That is FR-009 with no setting.

**Name the fields `q` and `o` in the documentation's examples.** Adopted.

**The compact toolbar field templates and the multi-select dropdown may belong in
django-mvp-forms.** Not adopted. They draw a filterset field in django-mvp's toolbar, read the
toolbar's own description of the field, and submit django-mvp's filter form. django-mvp-forms
draws a field inside a crispy form and knows nothing of the toolbar. A developer who wants a
django-mvp-forms control in the toolbar gives the filter that widget, and the toolbar draws it as
it is (FR-027). The toolbar's templates are components under `cotton/mvp/page/list/filters/`.

**The table view's `__init_subclass__` check becomes "drop the sort filter", silently.** Adopted,
with Sam's ruling at intake. `MVPTableViewMixin.get_filterset()` removes every `SortFilter` from
the instance's `filters` before the form is built. The `__init_subclass__` refusal of `order_by`
goes, because `order_by` is gone from every view.

**A demo page for each shape.** Adopted. The sketch's three list pages stay: the full product
list, `/products/quick/` (everything in the toolbar) and `/products/modal-only/`.

**A migration note in the documentation and the CHANGELOG.** Adopted. `docs/views.md` gains a
section "Moving search_fields and order_by into a filterset", and the CHANGELOG's breaking entry
points to it.

**An ADR replacing R16's "never a required dependency".** Adopted: `docs/adr/0033-django-filter-is-a-runtime-dependency.md`.
R16's line and the README's "Optional integrations" section are changed to say django-filter is
required and django-tables2 and htmx stay optional.

**Sam, sketch round 3: say which toolbar fields grow and which keep their size.** Not adopted in
this feature. The search grows; every other field keeps its size. A per-field choice is a new
setting nobody has a case for yet, and the existing-first list stops at "does it need to exist?".
Recorded in `decisions.md` with what would revisit it.

**Sam, sketch round 3: django-mvp does not support or load Tom Select.** Adopted. Nothing in the
package names Tom Select. The toolbar draws any widget that is not its field's default as it is
(FR-027) and applies it when focus leaves it changed. The demo loads nothing for Tom Select: the
django-mvp-forms widgets name their copy of it and its stylesheets in their media.

**Upstream django-mvp-forms#215 and #216.** Noted. Neither blocks this feature. The demo keeps the
counted Category control and django-filter's range inputs until they ship.

### What the sketch asks of the code

From `sketch.md`, each a requirement the plan meets:

| The screens need | Met by |
|---|---|
| Fields sorted into toolbar (in order) and modal | `FilterContextMixin.get_toolbar_field()` (plan, "Placement") |
| Per toolbar field: kind, label, value, choices | the same, one dict per field |
| Count of the modal's applied filters; address with only the modal's filters removed | `FilterContextMixin` |
| Sort out of applied filters, refinements, clear actions | `get_active_filters()` skips `SortFilter` |
| A table's filterset without its sort | `MVPTableViewMixin.get_filterset()` |
| Bad values ignored one filter at a time | `BaseFilterSet.qs` already does it |
| django-filter's templates available | `django_filters` in `INSTALLED_APPS`, documented in the README's install steps |
| A dialog with no form of its own; `type="button"` inside the form | `c-mvp.modal` on `c-modal`; every toolbar button names its type |
| Modal fields restored on close | `mvp/static/js/list_view.js` |
| Untouched fields left out of the address | `mvp/static/js/list_view.js`, on `formdata` |

| The sketch faked | Becomes |
|---|---|
| Prototype filters and placement | T004–T006, T013–T015, test-first |
| Old mixins and module still present | T007–T009 remove them |
| Config errors never shown | tests in T013 |
| `c-mvp.modal` patched in place | T002 |
| Old toolbar beside the new | T010 removes the old path |
| Custom-toolbar table page not converted | T026 |
| Inline modal-reset script | T018 moves it to `list_view.js` |
| Sample data with no long names | T027 adds a long-named product to the demo seed |

### The list view and its filterset

`django_filters.views.FilterView` is not used. Its `get()` replaces `object_list` after
`get_queryset()` and empties it on an invalid form in strict mode, and its `FilterMixin`
defaults `filterset_fields` to every field, so a bare `MVPListView(model=...)` would sprout a filter
for every model field. The list view needs neither.

`MVPListViewMixin` instead gains a small filterset hook built from django-filter's public pieces:
`filterset_class` (default `None`) and `filterset_fields` (default `None`). When either is set, it
builds the filterset class with `django_filters.filterset.filterset_factory`, instantiates it once
per request with `data=request.GET or None`, `request` and the view's base queryset, and
`get_queryset()` returns `filterset.qs`. When neither is set there is no filterset, no `filter` in
the context, and the toolbar draws only Add (FR-006). The filterset is in the context as `filter`
(the name the components and `FilterContextMixin` already read) and as `filterset`.

`MVPFilteredListView` and `mvp.integrations.django_filters` are deleted; `MVPListView` is the one
list view.

### The removed settings

`SearchMixin`, `OrderMixin` and `SearchOrderMixin` are deleted. A class that still sets
`search_fields` or `order_by` to anything truthy is refused in `MVPListViewMixin.__init_subclass__`
with `ImproperlyConfigured` naming the class, the setting and `SearchFilter`/`SortFilter` (FR-002),
so the error happens at import, as the table view's `order_by` check does today.

### What already exists

One line per new piece of code: where the search stopped.

| New piece | Stopped at | Found |
|---|---|---|
| Search filter | 3. installed package | `django_filters.CharFilter`; only `filter()` is new |
| Sort filter | 3. installed package | `django_filters.ChoiceFilter`; only `filter()` is new. `OrderingFilter` rejected above |
| Building the filterset | 3. installed package | `django_filters.filterset.filterset_factory`, `BaseFilterSet.qs` |
| Applied filters, labels, display values, params, clear URLs | 2. this repo | `FilterContextMixin` (`mvp/views/list.py`), extended |
| Toolbar placement | 7. new code | Nothing here or in django-filter decides which fields go where |
| Dialog that closes without a form | 3. installed package | daisy-cotton 0.2.0 `c-modal` |
| Dropdown for choices | 2. this repo | `c-mvp.dropdown`, as the current sort control uses it |
| Toggle, checkbox, input, join | 3. installed package | daisy-cotton `c-form.toggle`, `c-form.checkbox`, `c-form.input`, `c-join` |
| Field rendering in the modal | 3. installed package | crispy `as_crispy_field` with the django-mvp-forms pack |
| Submit on change, on close, on focus leaving | 5. the browser | `HTMLFormElement.requestSubmit()`, `focusout`, `change`; Alpine is already on every page |
| Dropping empty values from the address | 5. the browser | the form's `formdata` event |
| Restoring modal fields on close | 5. the browser | `defaultValue`, `defaultChecked`, `defaultSelected` |
| Page number reset on change | 5. the browser | the page number is not a field of the form, so a submit drops it |
| Count row | 2. this repo | `c-mvp.page.list.summary` and `c-mvp.page.list.refinements` |
| The toolbar field and modal components | 7. new code | `c-mvp.dropdown` and `c-mvp.modal` are composed, nothing draws a filterset field compactly |
| The toolbar's `bare` prop | 2. this repo | `c-mvp.page.list.toolbar`, one prop added |
| Refusing removed settings at import | 2. this repo | the pattern of `MVPTableViewMixin.__init_subclass__` |
| The table dropping its sort | 7. new code | a few lines in `MVPTableViewMixin.get_filterset()` |
| `mvp/static/js/list_view.js` | 7. new code | a new plain static file, like `formset.js`; the old file was deleted in e4c0a8b |
