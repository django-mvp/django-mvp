# FS-010 decisions

Built from:

- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/012-mvp-update-view/research.md

## Where the code differs

- **The breadcrumbs component.** Finding 3 relies on the `django-cotton-bs5` breadcrumbs component and its `href|yesno:"a,span"` switch. `django-cotton-bs5` is no longer a dependency. Breadcrumbs render through the package's own `mvp/templates/cotton/mvp/breadcrumbs/item.html`, which draws a link inside `{% if href %}` and plain text otherwise, so passing `resolve_crud_url("detail")` straight through as `href` still works.
- **A falsy `page_title`.** Finding 4 quotes `MVPModelFormBase.get_page_title()` returning `self.page_title` when it is falsy. In `mvp/views/edit.py` it now returns `""` (commit ea65ab05, May 2026), and `MVPUpdateView.get_breadcrumbs` falls back to "Edit" for the last crumb when the title is empty.
- **Permission names.** Findings 1 and 7 describe `has_detail_permission`, `has_delete_permission` and `has_update_permission`. These are now `show_detail_action`, `show_delete_action` and `show_update_action`, display flags with the same defaults (see FS-007's decisions.md). The reasoning in Finding 7 holds as written: `MVPUpdateView.get_delete_url` builds the back URL with raw `reverse()` because `resolve_crud_url("update")` gates on `show_update_action`, which defaults to `False`.
- **The guard around the back URL.** Finding 7 calls for wrapping the raw `reverse()` in `try/except Exception`. `MVPUpdateView.get_delete_url` catches only `NoReverseMatch`, so any other error is raised.
