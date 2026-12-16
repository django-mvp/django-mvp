# FS-007: Links between a model's pages

**Serves**: G3 (A short path from a Django model to a working set of pages, configured declaratively rather than written by hand)

A model's pages (its list, detail, create, update and delete pages) link to each other without
the developer reversing a URL. Each page works out which model it serves from however the view
was configured, derives the URL names of its sibling pages from a naming pattern, and builds a
`directory` of the links it has been told to offer. The page templates turn that directory into
buttons and breadcrumbs. A user of the site moves from a record to its edit and delete pages and
back to the list through those links, and sees only the links the page offers them.

What each page draws with the links is in its own spec: list pages FS-005, detail FS-008, create
FS-009, update FS-010, delete FS-011.

## User stories

### US-1 — A developer chooses which links a model page offers — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/837

The developer sets `model` (or `queryset`, or a `ModelForm` `form_class`) on a view and, for each
sibling page the page should link to, a `show_<action>_action` flag, either a boolean or a
callable taking the request user. URL names follow `MVP_CONFIG["view_names"]` unless the view
says otherwise, and nested URL patterns are handled by overriding `get_url_kwargs()`.

**Acceptance scenarios**

1. **Given** a view that sets only `model = Product`, **When** it renders, **Then**
   `model_info` in the context holds the model's `verbose_name`, `verbose_name_plural`,
   `app_label` and `model_name`.
2. **Given** a view with no `model` but a `queryset`, or a `ModelForm` `form_class`, or a loaded
   `self.object`, **When** it renders, **Then** the model is found from that, in the order
   `model`, `queryset`, `form_class`, `object`.
3. **Given** a model view with none of those, **When** a request is handled, **Then**
   `ImproperlyConfigured` names the view class and the attributes that would fix it.
4. **Given** a detail view with `show_update_action = True` and a `product-update` URL, **When**
   it renders, **Then** `directory["update_url"]` is that URL reversed with the request's URL
   kwargs.
5. **Given** `show_delete_action` as a callable returning `user.is_staff`, **When** a non-staff
   user loads the page, **Then** `delete_url` is absent from `directory`, and present for a
   staff user.
6. **Given** an action in `directory` whose flag is absent or false, **When** the page renders,
   **Then** that link is left out with no error.
7. **Given** a shown action whose URL name is not registered, **When** the page renders,
   **Then** `NoReverseMatch` is raised rather than the link quietly disappearing.
8. **Given** `get_url_kwargs()` overridden to return `None` for an action, **When** the page
   renders, **Then** that action's link is left out with no error.
9. **Given** a view that still sets `has_delete_permission`, **When** a page shows its links,
   **Then** `ImproperlyConfigured` names the view and says to rename it to `show_delete_action`.
10. **Given** `list_view_title = "All orders"` on an object page, **When** it renders, **Then**
    the first breadcrumb reads "All orders" instead of the model's title-cased plural name.

### US-2 — A user moves between a record's pages — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/837

The user reaches a record's edit and delete pages from buttons on its detail page and returns to
the list through the breadcrumb trail. Links the page does not offer them are not drawn.

**Acceptance scenarios**

1. **Given** a detail page whose view shows the update and delete actions, **When** the user
   opens it, **Then** Edit and Delete buttons in the page header take them to the record's
   update and delete pages.
2. **Given** a detail page whose view does not show the delete action for this user, **When**
   they open it, **Then** no Delete button is drawn.
3. **Given** an object page whose view shows the list action, **When** the user opens it,
   **Then** the first breadcrumb names the model in the plural and links to the list page.
   **Given** the list action is not shown, **Then** the breadcrumb is plain text.
4. **Given** a model with `verbose_name = "order line"`, **When** the user opens any of its
   object pages, **Then** the breadcrumb back to the list reads "Order Lines", never the class
   name.

## Behaviour

### Model resolution — `ModelInfoMixin` (`mvp.views.base`)

| Member | Behaviour |
| --- | --- |
| `get_model_class()` | Returns `self.model`; else `get_queryset().model`; else `form_class._meta.model` (or `get_form_class()`'s); else `type(self.object)`. An exception raised by `get_queryset()` or `get_form_class()` skips that step. A `None` object is skipped. None found: `ImproperlyConfigured`. Override it to choose the model some other way. |
| `get_model_class_or_none()` | The same, returning `None` instead of raising. Used where a model-less page has a fallback (a plain `MVPFormView`). |
| `model_meta` | Cached `get_model_class()._meta`. |
| `get_model_info()` | `{"verbose_name", "verbose_name_plural", "app_label", "model_name"}`. |
| context `model_info` | `get_model_info()`, or `None` when no model resolves. The model class itself is never put in the context. |

### Link directory — `CRUDDirectoryMixin` (`mvp.views.detail`)

| Attribute / method | Default | Behaviour |
| --- | --- | --- |
| `crud_views` | `MVP_CONFIG["view_names"]` | Action → URL name pattern. Patterns take `{model_name}` and `{app_name}` (the app label). |
| `directory` | `[]` | The actions this page builds links for. `MVPDetailView` sets `["update", "delete"]`; `MVPListView` sets `["create"]`. |
| `show_list_action`, `show_detail_action`, `show_create_action`, `show_update_action`, `show_delete_action` | `False` | Whether this page offers a link to that action. Bool, or `callable(user) -> bool`. |
| `show_action(action)` | | Reads `show_<action>_action`; an action with no attribute is not shown. Raises `ImproperlyConfigured` if the view sets the old `has_<action>_permission`. |
| `get_url_kwargs(action)` | `{}` for `list` and `create`; `dict(self.kwargs) or None` for every other action | Kwargs for `reverse()`. `None` suppresses the link. Model form views fall back to `{pk_url_kwarg: self.object.pk}` once the object exists, so a create page can link to the new record. |
| `resolve_crud_url(action)` | | The reversed URL, or `None` when the kwargs are `None` or the action is not shown. A shown action missing from `crud_views` raises `ValueError`; a shown action whose URL name is not registered raises `NoReverseMatch`. |
| `get_directory()` | | `{"<action>_url": url}` for each action in `directory` that resolved. |
| context `directory` | | Always a dict, empty when nothing resolved. |

Default naming, in `MVP_CONFIG`:

```python
"view_names": {
    "list": "{model_name}-list",
    "detail": "{model_name}-detail",
    "create": "{model_name}-create",
    "update": "{model_name}-update",
    "delete": "{model_name}-delete",
}
```

A custom action can be added to `crud_views` and `directory`; it is treated as object-level by
`get_url_kwargs()` and stays hidden until the view sets its `show_<action>_action`.

### Shared object-page parts — `PageObjectMixin` (`mvp.views.detail`)

`PageObjectMixin` combines `CRUDDirectoryMixin` and `PageMixin` (FS-003) for the detail and form
pages.

| Member | Behaviour |
| --- | --- |
| `list_view_title` | Text of the breadcrumb back to the list. Default `""`: the model's `verbose_name_plural.title()`. |
| `get_list_title()` | `list_view_title` or the title-cased plural. |
| `get_breadcrumbs()` | `[{"text": list title, "href": resolve_crud_url("list") or ""}, {"text": page title}]`. On a page with no model, only the page title. Update and delete pages add the record (FS-010, FS-011). |
| `get_page_class()` | Adds `<model_name>-page` to the page's classes, e.g. `mvp-page mvp-detail-page product-page`. Nothing added when no model resolves. |

The same flags drive form redirects: a `success_url` or submit button naming an action
(`"list"`, `"detail"`, `"update"`) resolves through `resolve_crud_url()`. That is FS-004.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **Links are display flags, not access control.** `show_<action>_action` is read on the page
  that draws the link, never on the page it points at. Restricting the target is that view's own
  job, through `LoginRequiredMixin`, `PermissionRequiredMixin`, `UserPassesTestMixin` or an
  object-permission package; django-mvp ships no authorization layer.
- **Every link is off by default.** A page offers nothing until the view opts in, so adding a
  route never exposes a button by surprise.
- **The old `has_<action>_permission` names raise rather than being ignored.** Ignoring one would
  draw a link the project had hidden.
- **A shown link to a missing route raises.** A misconfigured URL name surfaces in development
  instead of a button silently vanishing; `get_url_kwargs()` returning `None` is the deliberate
  way to drop one.

## Code

- `mvp/views/base.py` (`ModelInfoMixin`)
- `mvp/views/detail.py` (`CRUDDirectoryMixin`, `PageObjectMixin`)
- `mvp/config.py` (`view_names`)
- Tests: `tests/test_views/test_base.py`, `tests/test_views/test_detail.py`
- Docs: `docs/views.md` ("Detail pages and CRUD URLs", "Action links are not access control")
