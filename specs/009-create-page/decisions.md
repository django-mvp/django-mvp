# FS-009 decisions

Built from:

- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/011-mvp-create-view/research.md

## Where the code differs

- **The breadcrumbs component.** RQ-002 and RQ-003 rest on the `django-cotton-bs5` `breadcrumbs/item.html` component and its `href|yesno:"a,span"` switch. `django-cotton-bs5` is no longer a dependency. Breadcrumbs render through the package's own `mvp/templates/cotton/mvp/breadcrumbs/item.html`, which draws a link inside `{% if href %}` and plain current-page text otherwise, so an empty or `None` list URL still renders as plain text.
- **The last breadcrumb.** RQ-003 records the second crumb as `{"text": self.get_page_title()}`. `PageObjectMixin.get_breadcrumbs` in `mvp/views/detail.py` now uses `self.get_page_title() or self.get_untitled_crumb()`, which gives "Create" on a create page whose title is hidden (#857).
- **A falsy `page_title`.** RQ-006 decides that `page_title = None / False / ""` is returned as-is. `MVPModelFormBase.get_page_title` in `mvp/views/edit.py`, which `MVPCreateView`, `MVPUpdateView` and `MVPDeleteView` share, returns `""` for any falsy `page_title`. It has done so since the ruff and mypy fixes of commit ea65ab05 (May 2026), which typed the method as returning `str`.
