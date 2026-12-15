# FS-011 decisions

Built from:

- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/013-mvp-delete-view/research.md

## Where the code differs

- **Where the cascade data comes from.** Section 3 records that `collector.data` yields every cascade relation and that `Collector.collect()` raises `ProtectedError` for `PROTECT`. `MVPDeleteView._collect_deletion_data` in `mvp/views/edit.py` also reads `collector.fast_deletes`. Django moves a cascade whose rows have no children and no signal listeners there, so reading only `collector.data` listed nothing for the commonest cascade (commit 98e0c9ea, issue #331). It also catches `RestrictedError` from `on_delete=RESTRICT` relations and treats it like `ProtectedError`. Before that, a RESTRICT relation surfaced as a 500 on both GET and POST (commit a24c23e6).
- **The redirect after deletion.** Section 6 decides on a minimal override that calls `super().get_success_url()` and catches `ImproperlyConfigured` to replace the `object.get_absolute_url()` step. `MVPDeleteView.get_success_url` does not call `super()`. It restates the chain itself (`get_next_url()`, then `success_url` tried as a CRUD shorthand and then as a literal path, then `resolve_crud_url("list")`, then `ImproperlyConfigured`), and it has done so since the first implementation (commit 3cd2c642, May 2026). The history does not say why.
- **The confirmation form.** Section 2 shows `clean_confirmation` checking `if self._confirmation_value and value != ...`. `DeleteConfirmForm.clean_confirmation` in `mvp/forms.py` checks `is not None`, so an empty confirmation value is still enforced. The form also takes a `confirmation_label` keyword, which `MVPDeleteView.get_form_kwargs` passes from the view's `confirmation_label` attribute.
- **Breadcrumb gating.** Section 7 gates the list and detail crumbs on `has_list_permission` and `has_detail_permission`. These are now the display flags `show_list_action` and `show_detail_action` (see FS-007's decisions.md). `MVPDeleteView.get_breadcrumbs` falls back to "Delete" for the last crumb when the page title is empty.
