# FS-012 decisions

Built from:

- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/004-zero-config-views/research.md

The research for this page (research.md) carries its decisions. This file records only where the
code on `main` no longer matches them.

## Where the code differs

- **The landing page's hero content** (research, question 5). `get_landing_context()` in
  `mvp/views/extra.py` returns the context unchanged; there is no `hero_content` and no
  `MVP_LANDING_PAGE_HERO` setting. Both were dropped when the package's settings were gathered into
  one `MVP_CONFIG` dict (commit `b356669a`). `mvp/templates/mvp/landing.html` still extends
  `page_view.html`, but it overrides the `content` block and offers empty `page.hero`,
  `page.content` and `page.footer` blocks for a project to fill instead of drawing a hero from a
  dict (commit `1c311fcc`, which replaced the old header block with a full page structure).
- **Bootstrap components** (research, question 5). The bundled templates do not use
  `django-cotton-bs5`. The package moved from Bootstrap to Tailwind CSS and daisyUI (commit
  `7fb6bd8d`), and its components are built on `daisy-cotton`.
- **Where the view lives** (research, question 1). `MVPHomeView` is in `mvp/views/extra.py`, not
  `mvp/views/base.py`; it moved there in commit `b356669a`. `MVPTemplateView`, which it extends,
  now defaults `template_name` to `mvp/placeholder_view.html`.
- **The demo's home page** (research, question 7). The demo's home URL uses `DemoHomeView` in
  `demo/views.py`, an `MVPHomeView` subclass that sets `landing_template_name =
  "demo/landing.html"` and `dashboard_template_name = "demo/dashboard.html"` as class attributes.
  `demo/templates/demo/dashboard.html` extends `mvp/dashboard.html` as planned, but
  `demo/templates/demo/landing.html` extends `page_view.html` directly and overrides its `content`
  block with daisy-cotton-ext page blocks, rather than extending `mvp/landing.html`. There is no
  `/about/` route.
