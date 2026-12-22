### Changed

- **Breaking:** every page title is drawn in one layout: the heading with the info icon beside it and the page's actions at the end of its row at every width, and the lead across the full width below. It is the layout list pages already drew. Page, form, detail and delete pages, whose actions sat under the lead on a phone, now keep them on the heading's row. A project that wants its titles drawn differently overrides the `page.title` block of a page template, or `templates/cotton/mvp/page/title/index.html` for every page ([ADR 0052](docs/adr/0052-every-page-title-is-drawn-in-one-layout.md)).
- **Breaking:** a project that still sets `MVP_CONFIG["page_title"]["layout"]` gets an `MVPDeprecationWarning` naming the template to override, and the setting has no effect.

### Removed

- **Breaking:** the `default`, `inline`, `centred` and `compact` title layout components under `cotton/mvp/page/title/`, and the `layout` and `inline_actions` attributes of `<c-mvp.page.title>`.
- **Breaking:** `page_title_layout`, `get_page_title_layout()` and `page_type` on the views, and the `title_layout` key of the `page` context.
- **Breaking:** the `title_layout_component` template filter and `mvp.utils.title_layout_component()`, `mvp.utils.TITLE_LAYOUTS`, and the `mvp.E003` system check.
- **Breaking:** `mvp.playground.TITLE_LAYOUTS` and the title layout field of `PageSettings`.
- The layout picker on the demo's Page layout page.
