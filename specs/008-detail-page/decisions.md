# FS-008 decisions

Built from:

- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/007-object-page-foundation/research.md

## Where the code differs

- **The demo detail view and the default directory.** Research Question 4 records that `demo/views.py` `ProductDetailView` sets `directory = ["list", "detail", "update", "delete"]` with permission gating. `ProductDetailView` now sets no `directory`. It inherits `MVPDetailView.directory = ["update", "delete"]` from `mvp/views/detail.py`, which leaves the list action out because the breadcrumb trail already links it. The demo sets `show_list_action` and `show_detail_action` to `True` and defines `show_update_action` and `show_delete_action` as methods returning `user.is_staff`. Commit 2ab97d51 (August 2026) made the packaged detail template render the edit and delete links the view resolves, and gave `MVPDetailView` that default so the links appear. The `has_<action>_permission` names became `show_<action>_action` (see FS-007's decisions.md).
- **Breadcrumbs, page classes and title on a page without a model or title.** FR-004 and FR-005 are recorded as a fixed two-item trail and an always-present `<model_name>-page` class. `PageObjectMixin.get_breadcrumbs` now leaves out the list crumb when no model resolves, and its last crumb falls back to `get_untitled_crumb()` (the object's string, or "Create" when there is no object) when the page title is hidden. `PageObjectMixin.get_page_class` adds the model class only when a model resolves. Both came with the model-less `MVPFormView` (commit 530707b3) and with hiding a falsy title (#857). `MVPDetailView.get_page_title` (FR-007) returns `False` instead of `str(self.object)` when `page_title` is `False`.
- **Where `MVPDetailView` is documented.** Research Question 5 decides to document `MVPDetailView` and `PageObjectMixin` in `skills/django-mvp/SKILL.md`. That file no longer documents either. Commit b80e0cfa (August 2026) rewrote it as a short map that points at focused references, because it had drifted a long way from the code. `MVPDetailView` is documented in `docs/views.md`.
