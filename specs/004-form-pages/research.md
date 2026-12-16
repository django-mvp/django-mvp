# FS-004 research

Built from:

- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/008-safe-post-submit-redirect/research.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/009-form-view-base/research.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/010-mvp-form-view/research.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/020-htmx-form-mixin/research.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/024-formset-pages/research.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/025-multiple-related-sets/research.md

The six parts below are kept whole and ordered by topic. Entry numbers (R1, R2, …) restart in
each part. Code comments in `mvp/views/inline.py` that cite "research R<n>" refer to the R
numbers in the several-sets part; "single-set" means the part before it. Both parts belong to
FS-004.

## Redirect after a valid submission

**Feature**: FS-004 (safe post-submit redirect)
**Date**: 2026-05-03
**Status**: Complete — all NEEDS CLARIFICATION items resolved

---

### Decision Log

#### 1. Canonical URL validation function

**Decision**: `django.utils.http.url_has_allowed_host_and_scheme`

**Rationale**: Already used by `NextURLMixin`. It covers all three classes of unsafe inputs in a single call:

- Cross-origin absolute URLs (different host) → `False`
- Protocol-relative URLs (`//evil.com/…`) → `False` when host differs
- Non-http/https schemes (`javascript:`, `data:`, etc.) → `False`
- Same-host relative paths (`/records/`, `../up`) → `True`
- Empty string → `False` (Django guards this internally)

`require_https=self.request.is_secure()` mirrors the spec clarification: HTTPS is required when the request itself was HTTPS; HTTP-only environments accept same-host `http://` absolute URLs.

**Alternatives considered**:

- `urllib.parse.urlparse` + manual host comparison: more code, more edge cases, misses scheme normalization.
- `django.utils.http.is_safe_url` (deprecated alias): removed in Django 4.0; not available.

---

#### 2. Gap analysis: what `NextURLMixin` already satisfies

| FR | Description | Status |
|----|-------------|--------|
| FR-001 | Read `next` from POST (submission) / GET (initial render) | ✅ Implemented |
| FR-002 | Accept relative same-origin paths | ✅ Implemented |
| FR-003 | Reject external-origin absolute URLs | ✅ Implemented |
| FR-004 | Reject protocol-relative URLs | ✅ Implemented |
| FR-005 | Reject unsafe schemes | ✅ Implemented |
| FR-005a | HTTPS mirrors `request.is_secure()` | ✅ Implemented |
| FR-005b | DEBUG-level log on rejection | ❌ **Gap** |
| FR-006 | CRUD shorthand resolution in ALL form views | ❌ **Gap** — `MVPFormView` has none |
| FR-007 | Object-level shorthands use just-saved object | ✅ Implemented (via `get_url_kwargs` override in `MVPModelFormBase`) |
| FR-008 | Unresolvable shorthand falls through silently | ✅ Implemented (via `resolve_crud_url`) |
| FR-009 | Full priority chain: URL → shorthand → success_url → fallback | ❌ **Gap** — step 3 (`success_url`) missing |
| FR-010 | Inject `next_url` into context on GET | ✅ Implemented |
| FR-011 | `next_url = None` when absent/empty/unsafe | ✅ Implemented for safe-URL path |
| FR-012 | Retain `next_url` on failed POST re-render (incl. shorthands) | ❌ **Gap** — shorthand "list" fails `url_has_allowed_host_and_scheme` → lost |

**Four gaps identified**: FR-005b, FR-006, FR-009, FR-012.

---

#### 3. Gap detail: FR-005b — DEBUG-level logging

**Decision**: Use Python `logging` module with a module-level logger (`logging.getLogger(__name__)`). Emit `logger.warning(...)` guarded by `settings.DEBUG`. This is consistent with Django's own internal behaviour (Django uses `logger.warning` in `url_has_allowed_host_and_scheme` contexts when DEBUG is on).

**Implementation pattern**:

```python
import logging
logger = logging.getLogger(__name__)

def get_next_url(self):
    ...
    if candidate and url_has_allowed_host_and_scheme(...):
        return candidate
    if candidate and settings.DEBUG:
        logger.warning(
            "next parameter %r rejected (unsafe or cross-origin); "
            "falling back to default destination.",
            candidate,
        )
    return None
```

Note: the log is emitted only when `candidate` is truthy (i.e., `next` was present but rejected). Absent `next` is silent even in DEBUG.

**Alternatives considered**:

- `warnings.warn()`: Not appropriate for security feedback; no Django integration.
- Always-on `logger.warning` (FR option C): Rejected per Q4 clarification — noisy in production.

---

#### 4. Gap detail: FR-006 / FR-012 — Context injection and shorthand preservation on re-render

**Problem**: `get_context_data()` calls `get_next_url()` which validates `next` as a URL. CRUD shorthands (e.g. `"list"`, `"detail"`) are not valid URLs and therefore return `None`. On a failed POST re-render, the shorthand is lost from the template context, breaking the round-trip.

**Decision**: Extend `get_context_data()` to expose the raw `next` value when it is a recognized CRUD shorthand. `next_url` in context will hold:

1. A validated same-origin URL (current behaviour), or
2. A recognized CRUD shorthand string (new), or
3. `None` (current behaviour for absent/empty/rejected values)

The template treats `next_url` as an opaque string to embed in a hidden field — it does not distinguish between a path and a shorthand.

**Implementation pattern** (on `MVPFormBase` or `MVPModelFormBase`):

```python
def get_context_data(self, **kwargs):
    context = super().get_context_data(**kwargs)
    # super() already set context["next_url"] via NextURLMixin
    # If it's None, check whether the raw next value is a CRUD shorthand
    if context.get("next_url") is None:
        raw = (
            self.request.POST.get("next")
            if self.request.method == "POST"
            else self.request.GET.get("next")
        )
        if raw and hasattr(self, "crud_views") and raw in self.crud_views:
            context["next_url"] = raw
    return context
```

This keeps `NextURLMixin.get_next_url()` pure (URL validation only) and adds shorthand preservation only where CRUD resolution is available (model form views).

**Alternatives considered**:

- Modify `get_next_url()` to also accept shorthands: mixes URL validation with CRUD knowledge; violates single-responsibility.
- A separate `get_next_url_for_context()` method: extra surface area for minimal gain.

---

#### 5. Gap detail: FR-009 step 3 — `success_url` in priority chain

**Decision**: Insert `super().get_success_url()` (Django's `FormMixin.get_success_url()`) as step 3 in the priority chain of `MVPModelFormBase.get_success_url()`, before falling back to `self.resoluve_crud_url("list")`. Guard with `try/except ImproperlyConfigured` since Django raises that when `success_url` is not set.

**Current chain**: validated URL → shorthand → `self.resoluve_crud_url("list")`
**Target chain**: validated URL → shorthand → `success_url` → `self.resoluve_crud_url("list")`

**Implementation pattern**:

```python
from django.core.exceptions import ImproperlyConfigured

def get_success_url(self):
    if next_url := self.get_next_url():
        return next_url
    next_key = self.request.POST.get("next")
    if next_key and next_key in self.crud_views:
        if url := self.resolve_crud_url(next_key):
            return url
    try:
        return super().get_success_url()  # Django FormMixin — uses self.success_url
    except ImproperlyConfigured:
        pass
    return self.self.resoluve_crud_url("list")
```

**Alternatives considered**:

- Check `self.success_url` directly: bypasses the MRO and misses potential overrides in subclasses.
- Leave current behaviour unchanged and add `success_url` only in tasks: violates FR-009 directly.

---

#### 6. Gap detail: FR-006 scope — shorthand resolution in `MVPFormView`

**Decision**: Move shorthand resolution logic up from `MVPModelFormBase.get_success_url()` to `MVPFormBase.get_success_url()`. In `MVPFormBase`, attempt shorthand resolution only when `hasattr(self, 'crud_views')` (i.e., `CRUDDirectoryMixin` is in the MRO). If not, silently skip. `MVPModelFormBase` inherits this behaviour and adds the `success_url` → `self.resoluve_crud_url("list")` fallback chain.

**Implementation pattern** (on `MVPFormBase`):

```python
def get_success_url(self):
    if next_url := self.get_next_url():
        return next_url
    if hasattr(self, "crud_views"):
        next_key = self.request.POST.get("next")
        if next_key and next_key in self.crud_views:
            if url := self.resolve_crud_url(next_key):
                return url
    return super().get_success_url()  # FormMixin uses self.success_url
```

`MVPModelFormBase.get_success_url()` then wraps the `super().get_success_url()` in the `try/except ImproperlyConfigured` guard that falls back to `resoluve_crud_url("list")`.

**Alternatives considered**:

- Keep resolution only in `MVPModelFormBase`: violates Q2 clarification that all form views should attempt shorthand resolution.
- Duplicate the shorthand block in both `MVPFormBase` and `MVPModelFormBase`: violates DRY.

---

#### 7. Test approach

**Decision**: `RequestFactory` for unit tests of `NextURLMixin` and `get_success_url()`; Django `Client` for integration tests that exercise the full request-response cycle (form submit → redirect). Playwright E2E for the "create with ?next=list → redirected to list" story.

**Rationale**: Consistent with the approach used across the test suite (`test_base.py`, `test_crud_directory_mixin.py`, `test_delete_view.py`). `RequestFactory` avoids URL routing overhead for mixin unit tests; `Client` is used only where the full response is needed.

Test file location: `tests/test_views/test_edit_view.py` — mirrors `mvp/views/edit.py` per Principle I.

## Form view base classes

### Scope

This document records all investigation findings for `MVPFormBase` and `MVPModelFormBase`
in `mvp/views/edit.py`, mapping each functional requirement in the spec to the current
implementation state.

---

### FR-by-FR Implementation Audit

#### FR-001 — `form_view.html` fallback template

**Status: COMPLETE**

`MVPFormBase` sets `base_template_name = "form_view.html"`. `BaseTemplateNameMixin.get_template_names()`
appends this as the last candidate, giving every subclass the shared layout with no extra
configuration required.

#### FR-002 — Success message machinery

**Status: COMPLETE**

`MVPFormBase` inherits from `SuccessMessageMixin` (Django built-in). Subclasses set
`success_message` to activate message display after `form_valid()`.

#### FR-003 — `mvp-form-page` scoped CSS class

**Status: COMPLETE**

`MVPFormBase` sets `page_class = "mvp-form-page"`. `PageMixin` injects this into
`context["page"]["class"]`.

#### FR-004 — Redirect priority chain (next → success_url)

**Status: COMPLETE**

`MVPFormBase.get_success_url()`:
1. Calls `get_next_url()` (validates `next` parameter and resolves CRUD shorthands).
2. Falls back to `str(self.success_url)` if set and truthy.

#### FR-005 — `ImproperlyConfigured` for `MVPFormBase` misconfiguration

**Status: COMPLETE**

When neither `next` nor `success_url` is present, `MVPFormBase.get_success_url()` raises:

```python
raise ImproperlyConfigured(
    f"'{self.__class__.__name__}' must define 'success_url' or override 'get_success_url()'."
)
```

#### FR-006 — CRUD action shorthand resolution

**Status: COMPLETE**

`MVPFormBase.get_next_url()` checks whether the raw `next` candidate is a key in
`self.crud_views` and resolves it via `resolve_crud_url()`. Unknown shorthands fall
through to base-class URL validation silently.

#### FR-007 — `%(verbose_name)s` interpolation + empty string for missing placeholders

**Status: INCOMPLETE — code change required**

Current implementation:

```python
def get_success_message(self, cleaned_data):
    return self.success_message % {
        **cleaned_data,
        "verbose_name": self.model_meta.verbose_name,
    }
```

**Gap**: `%(verbose_name)s` interpolation works correctly for create/update views where
`cleaned_data` is populated. However, on `MVPDeleteView` the delete confirmation form
has no data fields, so `cleaned_data = {}`. If a developer puts `%(name)s` in a
delete-view `success_message`, Python's `%` operator raises `KeyError` because `name`
is absent from the dict.

**Decision**: Substitute `""` (empty string) for missing field placeholders, using
`collections.defaultdict(str, ...)`. This is safe, backward-compatible, and consistent
with the clarification accepted in session 2026-05-04.

**Rationale**: `defaultdict(str, mapping)` returns `str()` (i.e. `""`) for any key
not present in the mapping. The `%` operator on strings calls `mapping.__getitem__()`,
which `defaultdict` overrides to trigger the default factory. All existing success
messages (`%(verbose_name)s only`) are unaffected; `verbose_name` is always injected
explicitly.

**Alternatives considered**:
- `string.Template.safe_substitute()` — requires changing the format string syntax from
  `%(name)s` to `$name`; would break all existing `success_message` strings. Rejected.
- `try/except KeyError` — catches and swallows the error but doesn't substitute; the
  output would be a malformed string. Rejected.
- Raise `KeyError` as-is — the spec explicitly says no error should be raised for
  missing field placeholders on delete views. Rejected.

#### FR-008 — List-view fallback in `MVPModelFormBase` + `ImproperlyConfigured` when unresolvable

**Status: INCOMPLETE — code change required**

Current implementation:

```python
def get_success_url(self):
    try:
        return super().get_success_url()
    except ImproperlyConfigured:
        return self.resolve_crud_url("list")
```

**Gap**: When `resolve_crud_url("list")` returns `None` (e.g. no `crud_views`
configured, no list permission), the method returns `None`. Django then uses `None` as
a redirect URL, producing a cryptic `TypeError` or `ValueError` at response time — not
`ImproperlyConfigured`, and not a named, actionable error.

**Decision**: Raise `ImproperlyConfigured` when `resolve_crud_url("list")` returns
`None`, symmetric with FR-005. This is the clarification accepted in session 2026-05-04.

**Rationale**: FR-005 establishes the principle that misconfiguration produces a named,
actionable error. `MVPModelFormBase` should honour the same principle. Returning `None`
defeats the intent and produces harder-to-diagnose bugs.

**Alternatives considered**:
- Return `None` and let Django fail — matches current behaviour; error message is cryptic
  and points to framework internals, not the misconfiguration site. Rejected.
- Raise `ValueError` — would be inconsistent with FR-005 which uses
  `ImproperlyConfigured`. Rejected.

#### FR-009 — Post-create pk fallback in `MVPModelFormBase`

**Status: COMPLETE**

`MVPModelFormBase.get_url_kwargs()` checks `self.object.pk` after the object is saved,
so CRUD shorthand redirects that require a pk (e.g. `?next=detail`) work on create
views where `self.kwargs` is still empty at request time.

#### FR-010 — Clean composition with Django generic views

**Status: COMPLETE**

`MVPCreateView`, `MVPUpdateView`, `MVPDeleteView` all inherit from `MVPModelFormBase` +
the corresponding Django generic view. All existing tests (35 passing) confirm the
composition does not break Django's form processing or validation.

---

### Test Coverage Audit

#### Existing tests (`tests/test_views/test_edit_view.py`) — 35 tests, all passing

Covered:
- `NextURLMixin.get_next_candidate()` — GET/POST behavior, override contract
- `NextURLMixin.get_next_url()` — safe URLs, cross-origin rejection, empty string
- `MVPFormBase.get_success_url()` — next URL, success_url, CRUD shorthands
- `MVPModelFormBase.get_success_url()` — list fallback, shorthand resolution
- `MVPFormBase` `ImproperlyConfigured` is implicitly covered via the `MVPFormView`
  test with `success_url` set (happy path only)
- Open-redirect protection logging (DEBUG on/off)

**Gaps — tests needed for this spec**:

| Test ID | Description |
|---------|-------------|
| T-FM-001 | `get_success_message()` with `%(verbose_name)s` on create view → verbose_name resolved |
| T-FM-002 | `get_success_message()` on delete view with `%(name)s` → empty string, no error |
| T-FM-003 | `get_success_message()` with combined `%(verbose_name)s` + `%(name)s` on update view → both resolved |
| T-FM-004 | `MVPModelFormBase.get_success_url()` when `resolve_crud_url("list")` returns `None` → `ImproperlyConfigured` |
| T-FM-005 | `MVPFormBase.get_success_url()` with no next and no success_url → `ImproperlyConfigured` (explicit, not just implied) |
| T-FM-006 | `MVPFormBase.base_template_name` is `"form_view.html"` |
| T-FM-007 | `MVPFormBase.page_class` is `"mvp-form-page"` |

---

### Dependency Confirmation

| Dependency | Status |
|------------|--------|
| FS-008 — Object Page Foundation (`PageObjectMixin`, `CRUDDirectoryMixin`) | ✅ In place |
| FS-004 — Safe Post-Submit Redirect (`NextURLMixin`, open-redirect protection) | ✅ In place |
| Django `SuccessMessageMixin` | ✅ Already composed into `MVPFormBase` |
| `form_view.html` template | ✅ Exists in `mvp/templates/` |

---

### Conclusions

Two code changes are required:

1. **`MVPModelFormBase.get_success_message()`** — wrap the interpolation dict in
   `collections.defaultdict(str, ...)` so missing field placeholders resolve to `""`
   instead of raising `KeyError`.

2. **`MVPModelFormBase.get_success_url()`** — after catching `ImproperlyConfigured`
   from `super()`, check whether `resolve_crud_url("list")` returned `None` and raise
   `ImproperlyConfigured` with a clear message if so.

All other FRs are already satisfied by the existing implementation. The test suite
needs seven new unit tests targeting the two new behaviors and explicit coverage of
class-level attribute contracts.

## Form pages with no model behind them

**Phase**: 0 — Outline & Research
**Branch**: `010-mvp-form-view`
**Date**: 2026-05-04

### Research Findings

#### Finding 1 — `MVPFormView` stub already exists

**Decision**: Extend the existing stub rather than creating a new class.

**Rationale**: `mvp/views/edit.py` line 238 defines:
```python
class MVPFormView(MVPFormBase, generic.FormView):
    page_class = "mvp-form-page"
```
This stub already satisfies FR-001 through FR-004, FR-006, FR-007, FR-009, and FR-010
through inheritance. Only FR-005 and FR-008 require new code on the class body.

**Alternatives considered**: Creating a new class or moving `MVPFormView` to its own
file — rejected because the stub is already in the right place and consistent with the
existing layout of `edit.py`.

---

#### Finding 2 — `SuccessMessageMixin.get_success_message()` API

**Decision**: Override `get_success_message()` on `MVPFormView` using `defaultdict(str, cleaned_data)`.

**Rationale**: Django's base `SuccessMessageMixin.get_success_message()` does
`self.success_message % cleaned_data`. When `cleaned_data` is a plain `dict`,
any `%(key)s` token whose key is absent raises `KeyError`. Wrapping in
`defaultdict(str, cleaned_data)` silently substitutes `""` for unknown tokens —
identical to the pattern already used by `MVPModelFormBase.get_success_message()`.

The difference from `MVPModelFormBase`:
- `MVPModelFormBase` injects `verbose_name` → `data["verbose_name"] = self.model_meta.verbose_name`
- `MVPFormView` MUST NOT inject `verbose_name` (no model available); the key is simply absent
  from the dict, so `%(verbose_name)s` → `""` if accidentally present.

**Alternatives considered**: Not overriding (keep vanilla `SuccessMessageMixin` behaviour) —
rejected because it would raise `KeyError` when a developer accidentally uses an unknown
`%(token)s` in a message, violating the spec's robustness requirement (FR-005 clarification).

---

#### Finding 3 — `django.utils.text.camel_case_to_spaces()` API

**Decision**: Use `camel_case_to_spaces(self.__class__.__name__).title()` for the default title.

**Rationale**: `django.utils.text.camel_case_to_spaces("ContactFormView")` returns
`"contact form view"`. Applying `.title()` gives `"Contact Form View"`. This is a stable,
well-documented Django utility used internally by Django's own ORM (for `verbose_name`
generation from model class names). No third-party dependency needed.

**API signature** (confirmed from Django source):
```python
from django.utils.text import camel_case_to_spaces
camel_case_to_spaces("ContactFormView")  # → "contact form view"
```

**Override location**: `MVPFormView.get_page_title()` — NOT `MVPFormBase.get_page_title()`.
Placing it on `MVPFormView` only ensures model form views (`MVPCreateView`, `MVPUpdateView`,
`MVPDeleteView`) are unaffected; they supply their own `page_title` defaults via class
attributes set on those concrete classes.

**Alternatives considered**: Class-name as-is (no split) — rejected (unreadable:
`"ContactFormView"`). Empty string fallback — rejected per spec clarification Q2 answer.
A generic `"Form"` literal — rejected per spec clarification Q2 answer.

---

#### Finding 4 — Existing test coverage

**Decision**: Append a new `TestMVPFormView` class to `tests/test_views/test_edit_view.py`.

**Rationale**: The file already imports `MVPFormView` and contains related helpers
(`make_next_url_view`, `RequestFactory` setup). Adding a focused class is consistent with
the existing structure and avoids creating a new test module for a two-method change.

**Tests required** (5 total):

| ID | Method under test | Scenario |
|----|------------------|---------|
| T001 | `get_success_message()` | Message with `%(email)s` and `email` in `cleaned_data` → substituted |
| T002 | `get_success_message()` | Message with unknown `%(foo)s` → `""` substituted, no `KeyError` |
| T003 | `get_success_message()` | `%(verbose_name)s` present → `""` substituted, no error, no model dependency |
| T004 | `get_page_title()` | No `page_title` set, class `ContactFormView` → `"Contact Form View"` |
| T005 | `get_page_title()` | Explicit `page_title = "My Form"` set → `"My Form"` (existing behaviour preserved) |

**Existing tests that already cover `MVPFormView`** (no changes needed):
- `test_form_view_no_next_with_success_url` (line 478) — FR-003
- `test_get_success_url_raises_improperly_configured` (line 526) — FR-006
- `test_base_template_name` (line 508) — FR-001
- `test_page_class` (line 514) — class-level attribute
- US3 next=list fallthrough test (line 355) — FR-004

### Resolved Unknowns

| Unknown | Resolved As |
|---------|------------|
| Is `MVPFormView` a new class or an extension? | Extension of existing stub |
| Does `get_success_message()` need a `defaultdict`? | Yes — same pattern as `MVPModelFormBase`, minus `verbose_name` injection |
| Where does `%(verbose_name)s` go when present? | Silently → `""` (not injected; not an error) |
| Default title source? | `camel_case_to_spaces(cls.__name__).title()` |
| Override location for `get_page_title()`? | `MVPFormView` only, not `MVPFormBase` |
| Contracts needed? | None — pure Python method additions, no external interface |

## Answering htmx submissions

**Date**: 2026-05-28
**Branch**: `020-htmx-form-mixin`

All decisions below were established during the spec clarification session (2026-05-28) via direct inspection of `django-htmx` and `django-cotton` source code and documentation. No unknowns remain.

---

### Decision Log

#### 1. Htmx Request Detection

**Decision**: Use `request.htmx` from `django-htmx`'s `HtmxMiddleware`.

**Rationale**: `request.htmx` is a boolean-compatible `HtmxDetails` object that evaluates to `True` when the `HX-Request` header is present. It is injected by `HtmxMiddleware` and provides a clean, library-tested API. Raw header inspection (`request.headers.get("HX-Request")`) is fragile and bypasses this tested path.

**API**:

```python
from django_htmx.middleware import HtmxMiddleware  # configured in MIDDLEWARE

if request.htmx:
    # htmx-initiated request
```

**Alternatives considered**:

- Raw `request.headers.get("HX-Request") == "true"` — rejected (not idiomatic when django-htmx is installed; bypasses the library's tested interface)

---

#### 2. Partial Response Rendering

**Decision**: Use `render_component(request, component_name, context)` from `django_cotton`.

**Rationale**: `django-cotton==2.6.1` is already a package dependency. `render_component()` renders a Cotton component to an HTML string using dot-notation component names. This integrates seamlessly with the project's existing Cotton template ecosystem.

**API**:

```python
from django_cotton import render_component
from django.http import HttpResponse

html = render_component(request, "ui.form-success", {"form": form, "object": obj})
response = HttpResponse(html)
```

**Component name convention**: `"ui.form-success"` → `cotton/ui/form_success.html`

**Alternatives considered**:

- `render_to_string()` with a standard Django template — rejected (does not integrate with Cotton component system)
- `TemplateResponse` — rejected (`render_component` returns a string; wrapping in `HttpResponse` is idiomatic)

---

#### 3. Client-Side Redirect on Success

**Decision**: Use `HttpResponseClientRedirect(url)` from `django_htmx.http`.

**Rationale**: Sets the `HX-Redirect` response header, causing htmx to perform a full browser navigation to the target URL. This is the idiomatic django-htmx API for triggering client-side redirects after htmx requests.

**Note**: Django's standard `HttpResponseRedirect` (302) is ignored by htmx. `HttpResponseLocation` (SPA-style navigation) is out of scope for this feature.

**API**:

```python
from django_htmx.http import HttpResponseClientRedirect

return HttpResponseClientRedirect(self.get_success_url())
```

**Alternatives considered**:

- `HttpResponseLocation` — rejected (SPA-style navigation without full reload; not the behaviour requested)
- Setting `HX-Redirect` header manually — rejected (not idiomatic when django-htmx is available)

---

#### 4. Client-Side Event Triggers

**Decision**: Use `trigger_client_event(response, name, params=None, *, after='receive')` from `django_htmx.http`.

**Rationale**: Modifies the response to include the appropriate `HX-Trigger` family header. The `after` parameter supports `'receive'` (default → `HX-Trigger`), `'settle'` (→ `HX-Trigger-After-Settle`), and `'swap'` (→ `HX-Trigger-After-Swap`). Safe to call multiple times on the same response for multiple events.

**API**:

```python
from django_htmx.http import trigger_client_event

trigger_client_event(response, "itemCreated", after="receive")
trigger_client_event(response, "listRefresh", {"section": "active"}, after="settle")
```

**Header mapping**:

| `after=` | Header set |
|---|---|
| `'receive'` | `HX-Trigger` |
| `'settle'` | `HX-Trigger-After-Settle` |
| `'swap'` | `HX-Trigger-After-Swap` |

**Alternatives considered**:

- Setting `HX-Trigger` header directly — rejected (not idiomatic; `trigger_client_event` handles JSON serialization and multiple calls correctly)

---

#### 5. Django Messages Handling on HTMX Paths

**Decision**: Drain the message queue via `list(get_messages(request))` immediately after `super().form_valid()` on htmx success paths.

**Rationale**: `SuccessMessageMixin.form_valid()` (in the base view chain) queues a success message into the Django session. When returning an htmx partial instead of a full page, that message would surface as a stale toast on the next full-page navigation. `get_messages(request)` iterates the queue and marks messages as used, clearing them from the session.

**Important**: `get_messages()` must be iterated (not just called) for messages to be marked as used. The idiomatic pattern is `list(get_messages(request))`.

**API**:

```python
from django.contrib.messages import get_messages

# After super().form_valid() on htmx path:
list(get_messages(request))  # iterate to consume and discard
```

**Alternatives considered**:

- Passing messages to the partial via context — rejected (adds complexity; spec decision is to discard and use `htmx_trigger` for htmx-native feedback)
- Skipping `super().form_valid()` — rejected (would bypass object saving and other mixin logic)

---

#### 6. Form-Error Response Status Code

**Decision**: Return HTTP 200 for form-error partials.

**Rationale**: Htmx by default only swaps content for 2xx responses. HTTP 422 or 400 responses require explicit client-side error handling configuration (`htmx.on('htmx:responseError', ...)` or `hx-validate`). HTTP 200 works with htmx's default swap behavior without any additional client-side configuration, matching the django-htmx recommended pattern.

**Alternatives considered**:

- HTTP 422 — rejected (requires `hx-validate` or custom JS error handler on the client)
- HTTP 400 — rejected (same issue as 422)

---

#### 7. Mixin File Placement

**Decision**: New file `mvp/views/htmx.py`. Export `HtmxFormMixin` from `mvp/views/__init__.py`.

**Rationale**: Isolating the mixin in a dedicated file keeps `edit.py` clean (already ~250 LOC), makes the `django-htmx` dependency boundary explicit, and groups future htmx-related views naturally. Direct import in `__init__.py` (not try/except) since both libraries are required.

**Alternatives considered**:

- Adding to `edit.py` — rejected (edit.py is already complex; mixing form base classes with an htmx overlay creates conceptual clutter)
- Top-level `mvp/htmx.py` — rejected (inconsistent with the existing `mvp/views/` module structure)

---

#### 8. Dependency Addition

**Decision**: Add `django-htmx>=1.0,<2.0` to `pyproject.toml` as a required package dependency.

**Rationale**: `django-cotton` is already present. `django-htmx` must be explicitly added. Both are required for the mixin to function.

**Required setup by consumers**:

1. `poetry add django-htmx` (or equivalent)
2. Add `"django_htmx.middleware.HtmxMiddleware"` to `MIDDLEWARE` in settings (after `SessionMiddleware`)

---

### Summary Table

| Decision | Choice | Rationale Key |
|---|---|---|
| Htmx detection | `request.htmx` | Library-idiomatic, tested API |
| Partial rendering | `render_component()` from django-cotton | Existing dep, Cotton ecosystem |
| Success redirect | `HttpResponseClientRedirect` | Sets `HX-Redirect`, full nav |
| Event triggers | `trigger_client_event()` | Sets `HX-Trigger` family correctly |
| Messages drain | `list(get_messages(request))` | Standard Django; clears session |
| Error status | HTTP 200 | htmx default swap, no client config |
| File placement | `mvp/views/htmx.py` | Separation of concerns |
| Dependency | `django-htmx>=1.0,<2.0` added | Required, not optional |

## Pages with one set of related rows (single-set)

**Feature**: FS-004 (formset pages) | **Date**: 2026-08-05

Every unknown the Technical Context raised, resolved against the installed source of the
libraries involved rather than against documentation. File references are to the versions
resolved in this repository's lock file: Django 5.2, django-crispy-forms 2.7,
crispy-tailwind 1.0.3.

---

### R1 — How a formset renders through the packaged form path

**Decision**: The packaged formset component renders the set's structure itself and delegates
only the individual fields to crispy, field by field, through `|as_crispy_field`. It does not
use crispy's `|crispy` filter on the formset.

**Rationale**: `|crispy` does accept a formset — `as_crispy_form` checks
`isinstance(form, BaseFormSet)` and switches to `<pack>/uni_formset.html`. For the `tailwind`
pack that template is four lines:

```django
{% with formset.management_form as form %}{% include 'tailwind/uni_form.html' %}{% endwith %}
{% for form in formset %}<div class="multiField">{% include 'tailwind/uni_form.html' %}</div>{% endfor %}
```

It has two properties that make it unusable here:

1. **It never renders `formset.non_form_errors`.** FR-017 requires set-level errors above the
   set, and the only crispy template that renders them is `errors_formset.html`, reachable
   only through the separate `|as_crispy_errors` filter. Rendering through `|crispy` alone
   would silently drop every set-level error — the exact failure FR-018 forbids.
2. **Its sibling error templates are not DaisyUI.** `errors_formset.html` and `errors.html`
   emit `bg-red-500`, `text-red-700`, `border-red-400` — raw utility colours from crispy's own
   Tailwind styling, not the DaisyUI semantic classes the package uses everywhere else.
   Article XI forbids raw utility classes in templates demonstrating a component, and the
   result would not match the packaged look FR-004 requires.

Delegating per field keeps SC-008 exactly true. `as_crispy_field` renders through
`tailwind/field.html`, which is the same template `uni_form.html` includes for every field of a
single form. A row's fields therefore go through a byte-identical path to a single form's
fields, including this repository's own `tailwind/layout/help_text.html` override and the
per-field error block in `tailwind/layout/help_text_and_errors.html`. That block is what
satisfies FR-016 with no work: a row's field error already renders adjacent to its field.

**Alternatives considered**:

- *Override `tailwind/uni_formset.html` in `mvp/templates/`, as this repo already does for
  `tailwind/layout/help_text.html`.* Rejected: the override would have to reintroduce the
  errors, the add and remove controls, the empty-form template and the Alpine root, at which
  point it is a component wearing a vendored template's path — invisible to
  `tests/test_components/test_render_all.py`, not overridable by a consumer at a
  `cotton/` path, and in breach of Article XI's rule that reusable markup is a Cotton
  component.
- *Render rows with the packaged `<c-form.field>` component.* Rejected: `<c-form.field>` is
  the manual DaisyUI-native path and produces different markup from the crispy path a single
  form takes. Using it would make a formset row visibly different from a single form's field
  and break SC-008.

---

### R2 — What removing a row means

**Decision**: Every row, saved or unsaved, is removed the same way — Django's `DELETE` flag is
set and the row is hidden. Nothing is re-indexed and `TOTAL_FORMS` is never decremented.

**Rationale**: Django already distinguishes the two cases, so the page does not have to.
`BaseModelFormSet.save_new_objects` (`django/forms/models.py:950`) reads:

```python
for form in self.extra_forms:
    if not form.has_changed():
        continue
    # If someone has marked an add form for deletion, don't save the object.
    if self.can_delete and self._should_delete_form(form):
        continue
```

An unsaved row marked for deletion is therefore never created, satisfying FR-022, and a saved
row marked for deletion is deleted by `save_existing_objects` on submission, satisfying FR-023.
`can_delete_extra` defaults to `True` (`django/forms/formsets.py:545`), so extra forms carry a
`DELETE` field and the uniform treatment is available without configuration.

Not decrementing `TOTAL_FORMS` is the load-bearing half. Django reads submitted forms by index
from `0` to `TOTAL_FORMS - 1`, so removing a row from the middle of the page and decrementing
the count silently shifts every later row onto the wrong index. Hiding rather than deleting the
markup keeps the indices contiguous and keeps the submitted values intact, which is also what
makes the re-render edge case work: an invalid submission comes back with the removal still
applied, because the `DELETE` value was submitted like any other field.

**Alternatives considered**: removing unsaved rows from the DOM and re-indexing the survivors.
Rejected — it is the standard source of off-by-one bugs in hand-written formset pages, it
requires rewriting every `name`, `id` and `for` attribute in the remaining rows, and it buys
nothing that the `DELETE` flag does not already give.

---

### R3 — Adding a row without a reload

**Decision**: The component renders `formset.empty_form` once into an inert
`<template x-ref>` element. Adding a row clones that markup, replaces every `__prefix__`
occurrence with the monotonic `total` counter described below, appends it, and increments both
counters and `TOTAL_FORMS`.

**Rationale**: This is what `empty_form` exists for. It is a real, unbound form whose prefix is
the literal `__prefix__`, so its field names, ids and label `for` attributes are all
substitutable in one pass. Holding it in a `<template>` keeps it out of the submitted document
and out of Alpine's reach until it is cloned. The Alpine 3 runtime and its plugins are already
loaded by the packaged base template (`mvp/templates/mvp/base.html:34-39`), so FR-025 is met
with no build tooling and no new client-side dependency.

The row cap in FR-026 reads from `formset.max_num`, which `formset_factory` always sets
(defaulting to `DEFAULT_MAX_NUM`), so the add control has a number to compare against in every
configuration.

Two details, both added after the design review:

- **The state is two counters, not one.** `total` is monotonic and seeds both `__prefix__` and
  `TOTAL_FORMS`; `visible` counts rows not marked for removal and is what the add control compares
  against the cap. With a single counter, removing a row on a capped set would permanently forfeit
  its slot, which is neither what the user expects nor what Django accepts — `full_clean` tests
  `total_form_count() - len(deleted_forms) > max_num`.
- **`total` is seeded from `formset.total_form_count`, never from the DOM.** The management form's
  `TOTAL_FORMS` input is a string the server re-emits verbatim after an invalid submission. Reading
  it back and substituting it into cloned markup would put a user-supplied string into the `name`
  and `id` attributes of a new row. Seeding from the template variable takes an integer Django has
  already clamped to `absolute_max`.

**Alternatives considered**: fetching a fresh blank row from the server. Rejected outright by
FR-024, which forbids any row change reaching the server before submission.

---

### R4 — Atomicity

**Decision**: The parent save and the formset save happen inside a single
`transaction.atomic()` block in the view's `form_valid`.

**Rationale**: FR-011 states atomicity as a requirement on the feature, not an assumption about
the database. Django gives no implicit transaction around a view unless `ATOMIC_REQUESTS` is
set, which is a project-level setting the package cannot rely on. Wrapping the two saves is the
whole of the mechanism: if saving a row raises, the parent's `INSERT` or `UPDATE` is rolled
back with it and nothing is persisted.

Ordering matters and follows Django's documented inline pattern: save the parent first, assign
it to `formset.instance`, then save the formset. `BaseInlineFormSet.save_new` reads
`self.instance` at save time to set the foreign key, so assigning the freshly-created parent
after the fact is sufficient and satisfies FR-014 for the create case.

**What must stay outside the block**: the success message and the redirect. Django's message
storage is not transactional, so a flash queued inside the block outlives the rollback — a request
that persisted nothing would still tell the user the record was saved. The transaction wraps the
two saves and nothing else.

**And `super().form_valid()` is not how they get produced.** It reaches `SuccessMessageMixin`,
whose first statement delegates to `ModelFormMixin.form_valid`, whose first statement is
`self.object = form.save()`. Neither `MVPCreateView` nor `MVPUpdateView` overrides it, so calling
it after the block would save the parent a second time — outside the transaction, after the rows
were written, re-running `_save_m2m` and firing a consuming project's `post_save` receivers twice
for one user action. `form_valid` therefore queues the message and returns the redirect itself,
exactly as `MVPDeleteView.form_valid` already does.

---

### R9 — `max_num` is not a cap unless `validate_max` is set

**Decision**: `get_formset_factory_kwargs()` sets `validate_max=True` whenever `inline_max_num`
is configured, and leaves `absolute_max` at Django's default.

**Rationale**: `inlineformset_factory` defaults `validate_max=False`, and `BaseFormSet.full_clean`
raises `too_many_forms` only when `self.validate_max` is set, or when the submitted `TOTAL_FORMS`
exceeds `absolute_max` — which defaults to `max_num + DEFAULT_MAX_NUM`, that is `max_num + 1000`
(`django/forms/formsets.py:552-557`). Passing `max_num` alone therefore rejects nothing: a view
configured for three rows accepts and saves a submission carrying a thousand.

That would have made FR-026 a browser-side suggestion and left the spec's own edge case false —
it says the add control stops "rather than adding a row the submission will reject", which
assumes a rejection the design had not arranged. For a published package the distinction is not
academic: the consumer sets `inline_max_num` and reasonably believes it binds.

**`absolute_max` must not be derived from the cap**, and an earlier draft of this entry said it
should. That was wrong, and demonstrably so — the design review reproduced it against this
project's own environment rather than reasoning about it. Two properties of Django's check make a
cap-derived bound break correct submissions:

- The `absolute_max` clause reads the **raw** submitted `TOTAL_FORMS` and, unlike the
  `validate_max` clause beside it, does not subtract `deleted_forms`. A user working within a cap
  of three who adds four rows and removes two submits `TOTAL_FORMS=5` with two `DELETE` flags:
  `validate_max` passes, because 5 − 2 = 3, and a cap-derived `absolute_max` rejects it anyway.
- `total_form_count()` returns `min(TOTAL_FORMS, absolute_max)`, and only that many forms are
  constructed. Rows past the bound are dropped before validation and never re-rendered, so what
  the user typed vanishes — a direct breach of FR-013.

The second case is worse than the first. A record whose rows already exceed the cap, after an
import or a lowered limit, could never be brought back into compliance, because the submission
marking the surplus for deletion is exactly the one rejected.

The justification the earlier draft gave was also false. It claimed an unbounded `absolute_max`
lets a request force a thousand form constructions "while holding a write transaction open". It
does not: the formset is validated **before** `transaction.atomic()` opens, so `full_clean` never
runs inside a write transaction. What remains is the ordinary cost of Django's own default
ceiling, which every inline formset in every Django project already carries.

**Alternatives considered**: leaving enforcement to the consumer through
`get_formset_factory_kwargs()`. Rejected — a property that only holds when the consumer
independently discovers an override hook is a design defect in a package, not a documentation gap.
A separate opt-in attribute capping add operations per page load was also considered and rejected:
no FR or SC asks for one, and it cannot be derived from `inline_max_num` without reintroducing the
defect above.

---

### R5 — Declaring the crispy dependencies

**Decision**: `django-crispy-forms` and `crispy-tailwind` move from the dev group to
`[project].dependencies`, and both are added to deptry's `DEP002` ignore list. The consumer
setup documentation gains the two `INSTALLED_APPS` entries and the two `CRISPY_*` settings.

**Rationale**: `mvp/templates/cotton/form/render.html:1-2` unconditionally loads
`crispy_forms_tags` and `tailwind_filters`. The packaged form rendering has always required
both distributions at render time while the metadata declared them dev-only, which is the
defect US1 exists to close. Article VII asks for a stated justification for a runtime
dependency, and the justification is that the dependency already existed in the code.

`DEP002` (declared but not imported) fires because neither package is imported from Python in
`mvp/` — they are reached through `{% load %}` and `INSTALLED_APPS`. That is the same shape as
`django-flex-menus` and `django-easy-icons`, which are already listed there
(`pyproject.toml:100`), so the ignore entry follows established precedent rather than
suppressing a real finding.

The documentation half is not optional. Django resolves template tag libraries only from apps
in `INSTALLED_APPS`, so installing the distributions is necessary but not sufficient —
`{% load crispy_forms_tags %}` still raises `TemplateSyntaxError` without the app entries.
`docs/integrations.md` currently presents crispy as an optional add-on; that section moves to
the required setup in `README.md` and `docs/getting-started.md`.

**Alternatives considered**: a Django system check that reports the missing apps at startup
instead of a template error at render time. Declined — no requirement asks for it, and a check
is a public surface of its own needing an id, documentation and a CHANGELOG entry. Recorded in
`decisions.md` rather than built.

---

### R6 — Where the formset renders on the page

**Decision**: `mvp/templates/form_view.html` gains a `{% block formset %}` inside the `<c-form>`
body, above the actions block, whose default content renders `<c-form.formset>` when a
`formset` is present in the context. No new page template is added, and no new view is needed
for the standalone case.

**Rationale**: This is the smallest change that satisfies FR-006 and US2 scenario 4 together.
Any packaged form view that puts a `formset` in its context — including the existing
`MVPFormView` with a standalone formset — renders it, in the right place, with no further
configuration. The configured view of US3 then needs no template of its own: it inherits
`form_view.html` unchanged and only has to supply the context entry.

The block sits inside the `<c-form>` slot, which is where the existing `{% block actions %}`
already lives, so the pattern is the one the template already uses.

One consequence: `<c-form>` decides the form's `enctype` from `form_obj.is_multipart` alone, so
a file field on a row would submit without the multipart encoding. `<c-form>` therefore gains a
`formset` attribute consulted in the same condition. `BaseFormSet.is_multipart` interrogates the
first form, or `empty_form` when there are none, so it answers correctly for an empty set.

**Alternatives considered**: a dedicated `inline_form_view.html` extending `form_view.html`.
Rejected under Article II once the default block content covered both cases — the extra
template would have carried one line and left the standalone case unsolved.

---

### R7 — Where the view lives, and what it is called

**Decision**: A new module `mvp/views/inline.py` holds `InlineFormsetMixin`,
`MVPInlineCreateView` and `MVPInlineUpdateView`. The two views are exported from
`mvp/views/__init__.py`; the mixin is not, matching the existing rule stated in that file.
Tests live in `tests/test_views/test_inline.py`.

**Rationale**: The testing standard requires tests to mirror the source tree and to split by class within
one module rather than across files. Either placement satisfies it, so the choice is about
cohesion: `mvp/views/edit.py` already carries the form, create, update and delete views across
roughly six hundred lines, and the parent-and-rows page is a distinct concern with its own
configuration surface. A separate module keeps each test file targeted.

"Inline" is Django's own word for a formset bound to a parent through a foreign key
(`inlineformset_factory`), so the name is the domain vocabulary rather than an invention.

**Configuration surface**: `inline_model`, `inline_form_class`, `inline_fields`,
`inline_extra`, `inline_can_delete`, `inline_max_num` as class attributes for the common cases,
plus `get_formset_factory_kwargs()` returning the full kwargs dictionary so `min_num`,
`validate_min`, `validate_max` and a custom base formset are each one override away. Article
III is satisfied — this is configuration on one class, not a layer between the caller and the
work.

---

### R8 — The demo models behind the worked example

**Decision**: The worked example and the demo page use the existing `Product` and `OrderLine`
models. No new demo model is added.

**Rationale**: `demo/models.py:229` already defines `OrderLine` with a `PROTECT` foreign key to
`Product` (`related_name="order_lines"`) and a `quantity` field. It is the only true
line-item-shaped pair in the demo application and needs no new model and no new factory. Its
docstring records that it was added for delete-view tests; that stays true and gains a second use.

**Correction after the design review**: an earlier draft of this section claimed the pair needed
no `verbose_name`/`help_text` work either. That was wrong. Neither `OrderLine.product` nor
`OrderLine.quantity` carries either, and Article IX makes both mandatory and says explicitly that
it applies to `demo/`. It matters here beyond conformance: this is the pair the worked example
renders, and a page whose job is to demonstrate that a row's field gets the same label and help
text a single form's field gets cannot demonstrate it with a field that has neither. The fields
are given both, with `gettext_lazy`, and the resulting migration is squashed with the branch's
others when the branch is finished.

The naming is a shade off the spec's illustration of an order and its line items, but the shape
is identical and Article II prefers what is already there.

---

### R10 — Why the view is written here rather than taken from django-extra-views

*Added 2026-08-10, after the rest of this document. `django-extra-views` is the established
package for this problem and Phase 0 never compared against it. That omission is recorded here
rather than quietly corrected, because the conclusion below only carries weight if it is clear
when it was reached.*

**Decision**: Keep the view layer in this package. Do not depend on `django-extra-views`.

**Rationale**: The package solves a different share of the problem than it first appears to. It
ships no templates outside its own test app, so the DaisyUI component, the add and remove
controls and the error placement — the majority of this feature — are untouched by it. What a
dependency would replace is the roughly 120 lines of save-flow logic in `mvp/views/inline.py`.

Against that saving, three differences in behaviour, read from the installed source at v0.16:

1. **The save is not atomic** (`extra_views/advanced.py:52-59`). `forms_valid` calls
   `self.form_valid(form)`, which saves the parent and builds the redirect, and only then
   loops over the formsets calling `save()`. A row rejected at the database layer leaves a
   committed parent and a partial set of rows, and `get_success_url()` is resolved before the
   rows exist. FR-011 requires one commit, so this would have to be overridden.
2. **A class-level dictionary is mutated in place** (`extra_views/formsets.py:77-79`). The
   `.copy()` is shallow, so `setdefault("form_kwargs", {}).update(...)` writes into the
   attribute shared by every request using that inline. It bites only when both
   `formset_kwargs["form_kwargs"]` and `form_kwargs` are set, and then it accumulates for the
   life of the process.
3. **`model` names two different things** (`advanced.py:19-20`). It is declared as the related
   model and reassigned to the parent model at construction, so any `get_*` override reading
   `self.model` receives the parent. Here the two are `model` on the view and `inline_model` on
   the mixin, and neither is reassigned.

Two smaller ones: the parent model is read as the view's `self.model` with no fallback, so a
view configured with `queryset` alone raises, and nothing detects two inline sets resolving to
the same prefix, whose submitted fields then merge silently. Neither reaches this package's
single-set surface today, and both are constraints on the follow-up below.

The deciding factor is not the list. Correcting the first item means overriding `post`,
`forms_valid` and `forms_invalid` — the whole of the logic that was to be inherited — while
still carrying the dependency. Its last commit is 2025-04-28 and it has not been exercised
against Django 6.0, whereas this package declares `django >=5.2` with no upper bound.

**A defect the comparison found here, not there**: at `advanced.py:108,119` the view restores
`self.object = initial_object` after a failed submission, which changes nothing, because
`initial_object` is the same object `form.save(commit=False)` returned. A page rendering
`{{ object }}` therefore shows values that were just refused. This package has the same
behaviour for the same reason — `form.is_valid()` writes the submitted values onto
`form.instance`, which is `self.object`, and `form_valid` hands straight to `form_invalid`
without re-reading it. Filed as #193; not fixed here, because it is a behaviour change and this
feature is through review.

**Alternatives considered**:

- *Depend on it and subclass around the differences.* Rejected for the reason above: after the
  overrides, nothing inherited remains.
- *Depend on it for the standalone formset views (`FormSetView`, `ModelFormSetView`).* Not
  applicable. Per the spec's clarification, the standalone case is a documented rendering
  pattern on the existing form view, not a shipped view class, so there is no gap to fill.

**Credit**: `django-extra-views` (MIT, Andrew Ingram) is the prior art for putting a parent form
and its related rows on one page through a class-based view, and the shape of the problem — a
per-model declaration, kwargs for the factory kept apart from kwargs for the instance — is its
formulation, arrived at years before this one.

**Follow-up**: the one thing this package should take from it is the configuration surface. The
`inline_*` attributes here support a single related set, whereas a declaration class listed in a
view-level `inlines` supports several and would let a developer moving from that package find
the names where they expect them. That is a change to the public API and a widening past this
feature's scope, so it is filed as #194 rather than folded in here.

---

### Technology summary

| Concern | Resolution |
|---|---|
| Row field rendering | `\|as_crispy_field`, per field, skipping `DELETE` |
| Set-level errors | Rendered by the packaged component into `<c-alert variant="error">` |
| Row-level field errors | Already handled by `tailwind/layout/help_text_and_errors.html` |
| Row removal | `DELETE` flag set, row hidden, indices untouched |
| Row addition | `empty_form` in a `<template>`, `__prefix__` substitution, `TOTAL_FORMS` incremented |
| Row cap | `validate_max=True` on the server; the add control compares the visible-row count |
| Client runtime | Alpine 3, already loaded by `mvp/templates/mvp/base.html` |
| Atomicity | `transaction.atomic()` around parent save and formset save |
| Dependencies | crispy pair promoted to runtime, deptry `DEP002` ignores extended |
| Stylesheet | Rebuilt with `invoke build-stylesheet`; new classes are literal, so no safelist entry |

## Pages with several sets of related rows (several-sets)

Findings that shaped the plan. Each is evidence, read from source rather than recalled.

### R1 — django-extra-views' configuration surface, read from upstream

Read at commit `d37136d` (master, 2025-04-26), `__version__ = "0.16.0"`, MIT.

`InlineFormSetFactory` declares no attributes of its own. They come from two bases:

```python
# extra_views/formsets.py:22-28  (BaseFormSetFactory)
initial = []
form_class = None
formset_class = None
prefix = None
formset_kwargs = {}
factory_kwargs = {}
form_kwargs = {}

# extra_views/formsets.py:181-184  (BaseInlineFormSetFactory)
model = None
inline_model = None
exclude = None
fields = None
```

The whole declarative surface is `model`, `inline_model`, `fields`, `exclude`, `form_class`,
`formset_class`, `prefix`, `initial`, `factory_kwargs`, `formset_kwargs`, `form_kwargs`.

**There is no `extra`, `max_num`, `min_num`, `can_delete`, `can_order` or `fk_name`.** Those were
removed as class attributes in 0.11.0 and must be written into `factory_kwargs`.

The split itself is Django's two-phase construction, and it is exact:

- `factory_kwargs` → `inlineformset_factory(parent, child, **kwargs)` — shapes the class.
- `formset_kwargs` → `FormSetClass(**kwargs)` — shapes the instance.

### R2 — The naming inversion in `__init__`, and why it is not copied

```python
# extra_views/advanced.py:19-25
def __init__(self, parent_model, request, instance, view_kwargs=None, view=None):
    self.inline_model = self.model
    self.model = parent_model
```

A developer writes `model = OrderLine` meaning the *related* model, and at construction the
attribute is overwritten with the *parent* model. Every method downstream then reads `self.model`
as the parent. The upstream docs have to warn about this explicitly.

**Decision: keep the declaration's `model` meaning the related model for its whole life, and hold
the parent in a separately-named attribute.** This is also what `django.contrib.admin` does — an
`InlineModelAdmin`'s `model` is the related model from declaration to render, and the parent is
never written over it. The rebinding is upstream's alone, and its own documentation has to warn
about it.

### R3 — The default prefix comes from Django, not from django-extra-views

`get_prefix()` upstream returns `self.prefix` verbatim, defaulting to `None`
(`extra_views/formsets.py:43-47`). There is no `get_default_prefix()` anywhere in the package. When
the prefix is `None` it falls through to Django:

```python
# django/forms/formsets.py:93
self.prefix = prefix or self.get_default_prefix()

# django/forms/models.py:1149-1150  (BaseInlineFormSet)
@classmethod
def get_default_prefix(cls):
    return cls.fk.remote_field.get_accessor_name(model=cls.model).replace("+", "")
```

Verified against the project's own environment rather than the docs.

Two consequences the spec depends on. The prefix is derived from **the relation**, so two sets on
the same related model through different foreign keys already differ with nothing declared
(FR-004, US2 scenario 6). And because `prefix or ...` is a truthiness test, an empty string falls
through to the default rather than producing an unprefixed set.

### R4 — django-extra-views has no transaction and no collision detection. Both are ours.

`grep -rn "atomic\|transaction" extra_views/` returns nothing. `forms_valid` saves the parent then
loops the formsets, so a failure in the third inline leaves the parent and the first two committed
(`extra_views/advanced.py:53-57`).

Prefix collisions are equally unhandled: `construct_inlines` appends without inspecting the
resulting prefixes (`advanced.py:72-83`), and `NamedFormsetsMixin` names *context variables*, not
form prefixes, so it does not help. Two declarations over the same relation both parse the same
POST keys and share one management form, silently.

FR-009 and FR-005 are therefore things this package does that its prior art does not, and both
were named in the tracking issue before any research ran.

### R5 — `all_valid` is the mechanism FR-008 needs, and short-circuiting is the trap

```python
# django/forms/formsets.py:581-584
def all_valid(formsets):
    """Validate every formset and return True if all are valid."""
    # List comprehension ensures is_valid() is called for all formsets.
    return all([formset.is_valid() for formset in formsets])
```

The comment is the point: the list comprehension exists to defeat `all()`'s short-circuit, so
every formset accumulates its errors for re-rendering. Upstream also places `all_valid(inlines)` as
the **left** operand of `and` (`advanced.py:116`), so the inlines are validated even when the
parent form has already failed. Reversing those operands would suppress every inline error on the
page reporting the failure.

Use Django's helper rather than reimplementing it, and preserve the operand order.

### R6 — A defect upstream that must not be copied

```python
# extra_views/formsets.py:77-79
kwargs = self.formset_kwargs.copy()
kwargs.setdefault("form_kwargs", {}).update(self.get_form_kwargs())
```

`.copy()` is shallow. When a subclass declares `formset_kwargs = {"form_kwargs": {...}}` at class
level, `setdefault` returns that same nested dict and `.update()` mutates class-level state in
place, accumulating across every request the process serves. Only the outer dict is protected.

Copy both levels.

### R7 — The shorthand attributes are Django's names, not a divergence

**This entry replaces an earlier version that had the argument backwards**, and the correction
matters because the earlier version asked for a justification that was never needed.

The earlier text described `extra`, `max_num`, `can_delete` and `fk_name` as shorthands kept "in
deliberate divergence from django-extra-views", which removed them as class attributes in 0.11.0.
That framing takes django-extra-views as the baseline. It is not. Those are **Django's own names**,
in two places at once:

- they are parameters of `inlineformset_factory`;
- they are attributes of `django.contrib.admin`'s `InlineModelAdmin`. Read from the class in the
  project's environment, its class attributes are exactly:

```
['can_delete', 'classes', 'extra', 'fk_name', 'max_num', 'media',
 'min_num', 'model', 'show_change_link', 'template', 'verbose_name', 'verbose_name_plural']
```

So keeping them is alignment with the framework, and django-extra-views is the outlier for having
dropped them. Nothing here needs justifying against that package.

The same reading settles the class name. `InlineFormSetFactory` was borrowed wholesale, and
"Factory" was never accurate for it: the class *declares* a set, and something else manufactures
the formset from the declaration. `InlineFormSet` says what it is, and reads as the sibling of
admin's `TabularInline` and `StackedInline` that it functionally is.

Two more names follow admin rather than the borrowed surface: `form` and `formset`, not
`form_class` and `formset_class`. Those are both admin's attribute names and
`inlineformset_factory`'s parameter names, so they agree twice over.

`title` and `description` keep their own names rather than becoming admin's `verbose_name_plural`,
because ours is a rendered heading with help text beneath it and admin has no equivalent for the
second half. Borrowing the name for only half the concept would cost more than it saves.

**`title` defaults to the related model's `verbose_name_plural`** (Sam, when approving the plan). So the admin
name is where the default comes *from*, even though it is not what the attribute is called — which
is the right way round: a developer who sets nothing gets the same heading admin would give them,
and a developer who sets something is plainly overriding a heading rather than renaming a model.

### R8 — `fields = []` produces a valid form, and saving it is the risk

`ModelFormMixin.get_form_class` raises only when `fields is None`. With `fields = []`,
`modelform_factory(model, fields=[])` returns a `ModelForm` with no fields, which is always valid.

So the rows-only page (FR-014) needs no new form machinery — but `form.save()` on that empty form
still issues a full `UPDATE` of every column, which touches `auto_now` fields and fires
`pre_save`/`post_save` with `update_fields=None`. FR-015 forbids writing the record's field values
at all, and it forbids losing a concurrent change, which a full UPDATE does. See R12 for the
measurement.

**The parent form is never saved when the page carries no parent fields.** The formsets bind to the
loaded instance, which already has a pk. Where the parent's timestamp is to be updated, that is a
separate surgical write, not this form's save (FR-016, R12).

This is also why FR-017 exists: on create there is no loaded instance, so a page with no parent
fields would have to save an empty parent to obtain a pk for the rows to hang off, which is exactly
the record nobody asked to create.

### R9 — The current view's decisions that carry forward unchanged

Three were settled in the single-set work by design review and are not reopened. Each is load-bearing here
because the multi-set flow has the same shapes:

- **`validate_max=True` whenever a cap is set, and `absolute_max` left at Django's default.**
  `inlineformset_factory` defaults `validate_max=False`, so a cap alone rejects nothing. Bounding
  `absolute_max` to the cap looks like defence in depth and is not: Django reads the raw submitted
  `TOTAL_FORMS` before subtracting deleted rows, and drops every row past the bound *before*
  validation, so a submission legitimately within the cap is silently truncated (single-set D25).
- **`super().form_valid()` is never called.** It reaches `SuccessMessageMixin` → `
  ModelFormMixin.form_valid`, which saves the parent a second time outside the transaction
  (single-set D26).
- **The success URL is resolved after the transaction commits, not before.** Resolving it above the
  block breaks the create path, where `self.object` has no pk yet (single-set D28).

### R10 — Why the view logic is written here rather than inherited

Recorded in the single-set research as R10 and not reopened. Restated in one line because this feature adopts
the upstream *surface* while still not depending on the package: the save flow this package needs
is transactional, and the two behaviours it must add — the transaction and the collision check —
are precisely the two upstream does not have (R4).

### R11 — What the sketch on `024-multi-inline-wip` is worth

It is one commit, tests and demo still on the old attribute names, and Sam described it as a
sketch of the shape rather than a candidate for merge. Under D7 it is not a behavioural oracle
either.

Read for shape, it agrees with this plan on the declaration surface, the prefix collision check,
the `all([...])` validation and the transaction. Two things in it are wrong and the plan does not
carry them:

- Formsets are validated only on the path where the parent form is valid. When the parent form
  fails, Django's `ProcessFormView.post` calls `form_invalid` directly, so nothing calls
  `is_valid()` on the sets and their errors reach the page only by lazy evaluation during
  rendering. US3 scenario 2 requires the parent's errors and every set's errors together, so the
  sets are validated explicitly on both paths.
- It has no rows-only page, which is US4.

The plan is written against the specification. Where the sketch happens to agree, that is
corroboration, not authority.

### R12 — Touching the parent on a rows-only page, measured rather than assumed

FR-016 asks the rows-only page to record its change on the parent's own timestamp. The obvious
implementation — save the empty parent form — is the wrong one, and the difference is a data-loss
bug rather than a matter of taste. Three probes against the project's own database:

| What was done | Result |
|---|---|
| `parent.save(update_fields=["modified"])` on a model with `auto_now=True` | timestamp bumped |
| the same, after another writer changed a different field | the other writer's change survived |
| `parent.save()` — what `form.save()` on a field-less form does | **the other writer's change was lost** |

The third row is the whole argument. An empty `ModelForm` is always valid and its `save()` issues a
full `UPDATE` of every column from values read when the page was opened, so any change made in
between is silently overwritten. That risk is highest on exactly the pages this feature targets:
a long-lived editing page for a record other people also edit.

So the mechanism is a surgical touch of the model's `auto_now` fields, not a save of the parent
form. It produces the timestamp the developer wants and cannot lose a concurrent write.

**Default on**, for a reason that also bounds the blast radius: a model with no `auto_now` field
has nothing to touch, so the feature does nothing at all there. It acts only where the developer
has already declared, by putting such a field on the model, that they care when the record last
changed. Switching it off is a one-line opt-out on the view.

One consequence worth stating rather than discovering: a touch fires the model's save signals and
any lifecycle hooks attached to them. That is the point — it is how a parent-level "something
changed" is observed — but it is not a silent write.

### R13 — Django already has the per-form hook; the shared dictionary is what hides it

FR-021 asks for keyword arguments that differ per form. Django has carried the hook since 1.9:

```python
# django/forms/formsets.py
def get_form_kwargs(self, index):
    """
    Return additional keyword arguments for each individual formset form.

    index will be None if the form being constructed is a new empty form.
    """
    return self.form_kwargs.copy()
```

`_construct_form` calls it per form, so the index identifies which form is being built, and `None`
identifies the blank template form the browser clones to add a row.

django-extra-views declares `get_form_kwargs(self)` with no index and merges the result into
`formset_kwargs["form_kwargs"]`, which is a single dictionary shared by every form
(`extra_views/formsets.py:61-79`). That signature shadows Django's, so a project needing per-form
arguments has to reach around the surface it is using and subclass the formset directly — two
different APIs for one job, on the same page.

Our declaration takes **Django's signature**, index and all. It is one parameter, and it is the
difference between the requirement being reachable and not.

The related requirement, FR-022, is display order. Django's `can_order` is a different feature: it
adds an `ORDER` field to every form so the *user* can reorder rows, and exposes `ordered_forms`
after validation. What FR-022 asks for is the *developer* deciding the sequence forms appear in —
a set that renders in a fixed conceptual order rather than "rows already saved, then blanks". The
two were bundled together and dropped together in an earlier draft, which was a mistake: they are
unrelated options that happened to be adjacent in the same list. `can_order` stays unbuilt until
something asks for it; the display order is FR-022 and is built here.

Because it is display only, it must not touch validation or saving. Reordering the sequence a
formset validates or writes in would change which row is which, and the requirement says so
explicitly.
