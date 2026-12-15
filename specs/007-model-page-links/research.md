# FS-007 research

Built from:

- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/005-model-resolution-mixin/research.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/006-crud-directory-mixin/research.md

## Model resolution

**Branch**: `005-model-resolution-mixin` | **Date**: 2026-05-03
**Purpose**: Audit the current `ModelInfoMixin` implementation against the spec's requirements; identify gaps; determine what work is required.

---

### Research Question 1: Does the current implementation satisfy FR-001 through FR-011?

**Task**: Verify that `ModelInfoMixin` in `mvp/views/detail.py` satisfies each functional requirement in the spec, excluding FR-013 (module location), which is a known gap addressed separately.

**Findings**:

Reviewing `mvp/views/detail.py` line-by-line:

| Requirement | Status | Notes |
|---|---|---|
| FR-001: Resolve via `model` attribute | ✅ | `if getattr(self, "model", None) is not None: return self.model` |
| FR-002: Resolve via queryset | ✅ | `get_queryset()` called; `queryset.model` extracted |
| FR-003: Resolve via `form_class` / `get_form_class()` | ✅ | Both static attribute and `get_form_class()` tried; `form._meta.model` extracted |
| FR-004: Resolve via `self.object` instance | ✅ | `self.object.__class__` used when object is non-None |
| FR-005: Priority order — model → queryset → form → object | ✅ | Strategies executed in this exact sequence |
| FR-006: `ImproperlyConfigured` with class name + options | ✅ | Error message: `f"{self.__class__.__name__} inherits from \`ModelInfoMixin\` but could not determine a model class. Set \`model\`, \`queryset\`, use a ModelForm \`form_class\` or override the \`get_model_class()\` method."` — names the class and lists all options |
| FR-007: Single override point `get_model_class()` | ✅ | Public method; subclasses can override without touching `model_meta` or `get_context_data` |
| FR-008: `model_info` context key, four fields, no model class | ✅ | `get_context_data` injects `model_info`; `get_model_info()` returns `verbose_name`, `verbose_name_plural`, `app_label`, `model_name` only |
| FR-009: Exception silencing for queryset/form strategies | ✅ | Both `get_queryset()` and `get_form_class()` calls are wrapped in `try/except Exception` |
| FR-010: `None`-valued `object` skipped | ✅ | `getattr(self, "object", None) is not None` guards the object strategy |
| FR-011: All downstream consumers use `get_model_class()` | ✅ | `CRUDDirectoryMixin` and `PageObjectMixin` both inherit `ModelInfoMixin`; all model-derived values flow through `model_meta` → `get_model_class()` |

**Decision**: The current implementation satisfies FR-001 through FR-011. No logic changes are required.

**Alternatives considered**: None — the current code is already correct.

---

### Research Question 2: What does the module move (FR-013) require?

**Task**: Determine the concrete file edits needed to move `ModelInfoMixin` from `mvp.views.detail` to `mvp.views.base` without breaking existing consumers.

**Findings**:

Current callers of `ModelInfoMixin` (confirmed by codebase search):

1. `mvp/views/detail.py` — defines it; also uses it as the base for `CRUDDirectoryMixin` and `PageObjectMixin`
2. `mvp/views/__init__.py` — imports it from `.detail`
3. `mvp/views/edit.py` — imports `PageObjectMixin` from `.detail` (inherits `ModelInfoMixin` transitively; does not reference the name directly)
4. `mvp/views/list.py` — imports `CRUDDirectoryMixin` from `.detail` (transitively; does not reference the name directly)

Required edits:

- **`mvp/views/base.py`**: Add `ModelInfoMixin` class definition (move from `detail.py`). Place after `PageMixin` and before any class that depends on it.
- **`mvp/views/detail.py`**: Remove the `ModelInfoMixin` class body. Add `from .base import ModelInfoMixin` at the top so that existing `from mvp.views.detail import ModelInfoMixin` calls continue to work without modification — backward compatible re-export.
- **`mvp/views/__init__.py`**: Change `from .detail import CRUDDirectoryMixin, ModelInfoMixin, MVPDetailView, PageObjectMixin` to import `ModelInfoMixin` from `.base` instead (or keep it via the re-export from `.detail` — either approach works; importing from canonical source is cleaner).

**Decision**: Move class body to `mvp/views/base.py`. Add re-export in `mvp/views/detail.py` for backward compatibility. Update `mvp/views/__init__.py` to import `ModelInfoMixin` from `.base` as the canonical source.

**Alternatives considered**:

- Skip the backward-compatible re-export — rejected; any downstream project importing `from mvp.views.detail import ModelInfoMixin` directly would break silently.
- Move to a new `mvp/views/mixins.py` — rejected; spec clarification session chose `mvp.views.base` explicitly.

---

### Research Question 3: What test coverage is needed?

**Task**: Inventory what test coverage exists for `ModelInfoMixin` and define the full test scope needed.

**Findings**:

No tests for `ModelInfoMixin` exist anywhere in the test suite. A search across `tests/` found zero references to the class name.

The constitution (Principle I) requires tests for all new or changed Python behavior. Since this is a move (plus adding coverage for previously untested logic), full coverage must be written.

Test cases needed, organized by spec acceptance criteria:

**Resolution strategies (FR-001 – FR-005, US1):**

- `test_resolves_from_model_attribute` — view with only `model` set
- `test_resolves_from_queryset` — view with only `queryset` set, no `model`
- `test_resolves_from_form_class` — view with only a ModelForm `form_class`, no `model` or `queryset`
- `test_resolves_from_object_instance` — view with `object` set at runtime, no static config
- `test_model_priority_over_queryset` — view with both `model` and `queryset` set to different models; `model` wins
- `test_queryset_priority_over_form_class` — view with `queryset` (with model) and `form_class`; queryset wins
- `test_form_class_priority_over_object` — view with form_class and object; form_class wins

**Exception silencing (FR-009):**

- `test_get_queryset_exception_falls_through_to_next_strategy` — `get_queryset()` raises; resolution continues to form_class strategy
- `test_get_form_class_exception_falls_through_to_next_strategy` — `get_form_class()` raises; resolution continues to object strategy

**Edge cases (spec edge cases section):**

- `test_plain_form_class_is_skipped` — form_class is a plain `Form` (not ModelForm); skipped, resolution continues
- `test_none_object_is_skipped` — `self.object = None`; skipped, resolution continues
- `test_proxy_model_returned_not_concrete_parent` — view configured with proxy model; proxy class returned

**Error message (FR-006, US3):**

- `test_raises_improperly_configured_with_no_config` — no model config at all; `ImproperlyConfigured` raised
- `test_error_message_contains_view_class_name` — error message includes `self.__class__.__name__`

**Custom override (FR-007, US2):**

- `test_custom_get_model_class_override` — subclass overrides `get_model_class()` to return a model not reachable via standard strategies; that model is used
- `test_custom_override_exception_propagates` — subclass override raises; exception propagates without being swallowed

**Context shape (FR-008, US4):**

- `test_model_info_context_key_present` — `model_info` key exists in `get_context_data()` result
- `test_model_info_contains_expected_fields` — all four fields present: `verbose_name`, `verbose_name_plural`, `app_label`, `model_name`
- `test_model_info_does_not_contain_model_class` — `model_info` dict does not contain the model class or any non-string value
- `test_custom_verbose_name_in_model_info` — model with `verbose_name = "custom name"` → appears in `model_info`

**Decision**: All cases above must be covered in a `TestModelInfoMixin` class in `tests/test_views/test_base.py`.

**Alternatives considered**: Separate `test_detail.py` file — rejected; constitution mandates test structure mirrors source tree. Since `ModelInfoMixin` moves to `mvp/views/base.py`, its tests belong in `tests/test_views/test_base.py`.

---

### Summary of Gaps

| Gap | Requirement | Work Required |
|---|---|---|
| `ModelInfoMixin` lives in `mvp.views.detail` | FR-013 | Move to `mvp.views.base`; add backward-compat re-export |
| Zero test coverage | Constitution I | Add `TestModelInfoMixin` in `tests/test_views/test_base.py` (~20 test cases) |
| `skills/django-mvp/SKILL.md` canonical path reference | Principle X | Update any reference to `ModelInfoMixin` import path |

No logic changes to the mixin itself are required. The existing implementation is correct and complete.

## CRUD link directory

**Branch**: `006-crud-directory-mixin` | **Date**: 2026-05-03
**Purpose**: Audit the current `CRUDDirectoryMixin` implementation against every functional requirement in the spec; identify all gaps; decide on naming conventions and URL kwargs strategy; determine the full scope of work.

---

### Research Question 1: Does the current implementation satisfy FR-001 through FR-012?

**Task**: Perform a line-by-line review of `CRUDDirectoryMixin` in `mvp/views/detail.py` against every functional requirement. The user explicitly stated: "the implementation was experimental at best."

**Findings**:

| Requirement | Status | Notes |
|---|---|---|
| FR-001: `directory` attribute accepts a list of action names | ✅ | `directory = []` declared; iterated in `get_directory()` |
| FR-002: Each action resolved to URL via `crud_views` name pattern + model name/app label | ✅ | `_get_view_name(action)` calls `crud_views[action].format(model_name=..., app_name=...)` |
| FR-003: Context key `directory` with `{action}_url` entries | ✅ | `get_directory()` returns `{"list_url": ..., "update_url": ...}` etc. |
| FR-004: Exclude URL when `has_{action}_permission` is False, absent, or callable returning False | ⚠️ **GAP** | Works for actions where the permission attribute name matches. However: (1) `has_read_permission` is declared but action key is `"detail"` → code checks `has_detail_permission`, which is never declared → gap is that `has_read_permission` is a dead attribute; (2) `has_list_permission` is never declared — list URL is always excluded from directory unless developer explicitly adds `has_list_permission = True` |
| FR-005: Include URL when `has_{action}_permission` True or callable returning True | ✅ | Logic correct when attribute name matches action |
| FR-006: Default URL kwargs from `self.kwargs` for object-level URLs | ⚠️ **GAP** | `get_lookup_kwargs()` returns `dict(self.kwargs)` and is used for ALL actions, including collection-level ones ("list", "create"). On detail/edit views where `self.kwargs = {"pk": 123}`, reversing a "list" URL with `{"pk": 123}` causes `NoReverseMatch`. This is a latent bug — currently undetected because no demo view sets `"list"` in `directory` while on a detail view. |
| FR-007: Override point for URL kwargs | ✅ | `get_lookup_kwargs()` exists as a public override method |
| FR-008: Object-level actions excluded when kwargs empty | ✅ | `if action in self._OBJECT_ACTIONS and not lookup_kwargs: return None` |
| FR-009: `"list"` and `"create"` actions always use empty kwargs | ❌ **MISSING** | No distinction between object-level and collection-level kwargs (see FR-006 gap). Collection actions use whatever `get_lookup_kwargs()` returns. |
| FR-010: Unknown action in `directory` raises informative error | ✅ | `_get_view_name` raises `ValueError` with action name and valid options |
| FR-011: `directory` key always present in context | ✅ | `get_directory()` returns `{}` when nothing resolves; always injected via `get_context_data()` |
| FR-012: Composable with `ModelInfoMixin` | ✅ | `CRUDDirectoryMixin(ModelInfoMixin)` — already inherits it |

**Summary of gaps**: 3 functional gaps found. Detailed decisions below.

---

### Research Question 2: What permission attributes should be declared on the class?

**Decision**: Rename `has_read_permission` → `has_detail_permission`. Add `has_list_permission = False`.

**Rationale**: The `directory` mechanism is action-name-driven: when `"detail"` is in `directory`, `resolve_crud_url` checks `getattr(self, "has_detail_permission", None)`. The current class declares `has_read_permission`, which is never checked by this mechanism. It is a dead attribute — it neither gates nor enables any directory URL. Renaming it to `has_detail_permission` makes the declared defaults consistent with the resolution logic.

The standard actions in `crud_views` are: `list`, `detail`, `create`, `update`, `delete`. The class should declare a default permission attribute for each:

```python
has_list_permission   = False
has_detail_permission = False  # was: has_read_permission (dead attribute)
has_create_permission = False
has_update_permission = False
has_delete_permission = False
```

**Alternatives considered**:

- Keep `has_read_permission` and map `"detail"` action to it specially — rejected. Would require special-casing one action name, creating a two-tier naming system (action names ≠ permission names). Every convention a developer must memorise is a potential mistake.
- Introduce a separate `permission_map` dict — rejected. Over-engineering for five standard actions. The `has_{action}_permission` pattern is self-documenting and discoverable.

---

### Research Question 3: How should URL kwargs be handled for collection-level vs object-level actions?

**Decision**: Introduce two separate override methods. Rename `get_lookup_kwargs()` → `get_object_url_kwargs()` and add `get_collection_url_kwargs()` returning `{}` by default. The internal `resolve_crud_url` dispatches to the correct getter based on whether the action is in `_OBJECT_ACTIONS`.

> **⚠️ Superseded** (2026-05-03): This two-method design was replaced during clarification by a single `get_url_kwargs(action: str) -> dict | None` method. See spec.md § Clarifications for the final design. The code examples below are retained for historical context only.

**Rationale**: The single `get_lookup_kwargs()` method is ambiguous — its docstring says "URL kwargs for reversing object-level URLs" but the implementation uses it for all actions. This creates the latent `NoReverseMatch` bug described under FR-006 above. Splitting into two named methods is:

1. **Correct by default**: `get_collection_url_kwargs()` returning `{}` means list and create URLs work on both list views and detail views without developer intervention.
2. **Explicit for nested resources**: Developers with nested URL patterns override **both** methods to supply the right kwargs for each action category — no need to decode which action is being resolved inside a single method.
3. **Consistent naming**: `get_object_url_kwargs()` signals "kwargs needed to identify a specific object"; `get_collection_url_kwargs()` signals "kwargs needed to scope a collection (e.g. parent resource in a nested URL)".

**Nested URL example** (standard non-nested):

```python
# No override needed — defaults work
class TaskUpdateView(MVPUpdateView):
    model = Task
    directory = ["list", "detail", "update", "delete"]
    has_list_permission = True
    has_detail_permission = True
    has_update_permission = True
    has_delete_permission = True
```

**Nested URL example** (project → tasks):

```python
class TaskUpdateView(MVPUpdateView):
    model = Task
    directory = ["list", "detail", "update", "delete"]
    # Override to pass only object pk to object-level URLs:
    def get_object_url_kwargs(self):
        return {"pk": self.kwargs["pk"]}
    # Override to pass project_pk to collection-level URLs:
    def get_collection_url_kwargs(self):
        return {"project_pk": self.kwargs["project_pk"]}
```

**Alternatives considered**:

- Keep a single `get_lookup_kwargs(action)` taking an action argument — rejected. Action-aware logic inside the override method adds cognitive burden; developers must inspect which action triggered the call.
- Keep the current single `get_lookup_kwargs()` for object-level only, hard-code `{}` for collection-level, no override point for collection kwargs — rejected. Breaks nested-resource scenarios where collection URLs need parent kwargs.
- Do nothing (document the bug, let developers work around it) — rejected. The user explicitly said the implementation was experimental and wants a clean design.

---

### Research Question 4: Should `_OBJECT_ACTIONS` be a class attribute?

**Decision**: Remove `_OBJECT_ACTIONS = _OBJECT_ACTIONS` from the class body. Reference the module-level `_OBJECT_ACTIONS` frozenset directly in method bodies.

**Rationale**: Class attributes form part of the public API surface. Internal constants used only in method logic should remain module-level private. Exposing `_OBJECT_ACTIONS` on the class invites accidental override (a subclass setting `_OBJECT_ACTIONS = frozenset(...)` would silently change the mixin's behaviour). The module-level frozenset is already accessible within the methods by lexical scope; there is no technical reason to promote it to a class attribute.

**Alternatives considered**: None meaningful. This is a clean-up with no trade-offs.

---

### Research Question 5: What other code interacts with `CRUDDirectoryMixin` and may need updates?

**Task**: Identify all callers and inheritors that would be affected by the changes above.

**Findings**:

| Location | Relationship | Impact |
|---|---|---|
| `mvp/views/detail.py` — `CRUDDirectoryMixin` | Modified directly | All changes land here |
| `mvp/views/detail.py` — `PageObjectMixin` | Inherits `CRUDDirectoryMixin` + `ModelInfoMixin` | `ModelInfoMixin` in explicit bases is redundant (already inherited via `CRUDDirectoryMixin`). Remove it. |
| `mvp/views/edit.py` — `MVPModelFormBase.get_lookup_kwargs()` | Overrides `get_lookup_kwargs()` | Must be renamed to `get_object_url_kwargs()`. Also extends with CreateView fallback (adding `object.pk` after save) — this remains correct. |
| `mvp/views/edit.py` — `MVPUpdateView.get_delete_url()` | Calls `_get_view_name("delete")` directly, ignores `has_delete_permission` | Should call `resolve_crud_url("delete")` to respect permission gating. Currently generates the delete URL unconditionally. The method appends `?back=...&next=...` params (UX logic) — this special logic means it cannot simply be replaced by reading from `get_directory()`, but the permission gate can be applied via `resolve_crud_url`. |
| `mvp/views/list.py` — `MVPListViewMixin` | Inherits `CRUDDirectoryMixin` from `detail.py` | No logic change. Import path unchanged. |
| `demo/views.py` | Uses `MVPCreateView`, `MVPUpdateView`, `MVPDeleteView`, `MVPListViewMixin` | No `directory` or permission attributes set anywhere → currently dormant usage. No code change needed in demo views unless a demo page is added to showcase the feature. |
| `tests/test_views/` | No tests for `CRUDDirectoryMixin` | Full unit test suite must be written. |

---

### Research Question 6: What is the complete test coverage plan?

**Findings**: No tests for `CRUDDirectoryMixin` exist. The following test cases are required, organized by user story:

**US1 — Declarative directory resolution:**

- `test_resolves_list_url_when_list_in_directory_with_list_permission`
- `test_resolves_detail_url_when_detail_in_directory_with_detail_permission`
- `test_resolves_create_url_when_create_in_directory_with_create_permission`
- `test_resolves_update_url_when_update_in_directory_with_update_permission`
- `test_resolves_delete_url_when_delete_in_directory_with_delete_permission`
- `test_empty_directory_produces_empty_dict`
- `test_unknown_action_in_directory_raises_value_error`

**US2 — Permission gating:**

- `test_excludes_url_when_permission_is_false`
- `test_excludes_url_when_permission_attribute_absent`
- `test_includes_url_when_permission_attribute_is_true`
- `test_includes_url_when_permission_is_callable_returning_true`
- `test_excludes_url_when_permission_is_callable_returning_false`

**US3 — URL kwargs override for nested resources:**

- `test_object_url_uses_get_object_url_kwargs`
- `test_collection_url_uses_get_collection_url_kwargs`
- `test_collection_url_uses_empty_kwargs_by_default`
- `test_object_url_excluded_when_object_url_kwargs_is_empty`
- `test_override_get_object_url_kwargs_strips_parent_kwargs`
- `test_override_get_collection_url_kwargs_adds_parent_kwargs`

**US4 — Custom crud_views mapping:**

- `test_custom_crud_views_pattern_used_for_resolution`

**Edge cases:**

- `test_directory_key_always_present_in_context_even_when_empty`
- `test_all_permissions_denied_produces_empty_directory`
- `test_callable_permission_receives_request_user`

---

### Decisions Summary

| Question | Decision |
|---|---|
| Permission attribute names | `has_{action}_permission` must match action names exactly. Rename `has_read_permission` → `has_detail_permission`. Add `has_list_permission = False`. |
| URL kwargs | Two separate override methods: `get_object_url_kwargs()` (was `get_lookup_kwargs()`) and `get_collection_url_kwargs()` returning `{}`. |
| `_OBJECT_ACTIONS` class attr | Remove from class. Keep as module-level frozenset only. |
| `PageObjectMixin` MRO | Remove redundant `ModelInfoMixin` from explicit bases. |
| `MVPModelFormBase.get_lookup_kwargs()` | Rename to `get_object_url_kwargs()`. |
| `MVPUpdateView.get_delete_url()` | Apply `has_delete_permission` gate via `resolve_crud_url`. |
| Test file | `tests/test_views/test_crud_directory_mixin.py` (new file) |
| Demo update | Add a showcase view to the demo app demonstrating `directory` usage. |
