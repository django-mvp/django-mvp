# FS-023 research

## Assumptions checked

Checked on 2026-12-10 against `main` at `a9ba08b9` and the prototype branch served locally.

| Assumption | How it was checked | Result |
|---|---|---|
| A list's title falls back to the model's plural name when `page_title` is empty, so an emptied title needs the getter overridden | Read `mvp/views/list.py`, `get_page_title()` | Holds. Edit pages derive a title from the class name the same way (`mvp/views/edit.py`). |
| An unset title layout comes from `MVP_CONFIG["page_title"]["layout"]`, per `page_type` | Read `mvp/views/base.py`, `get_page_title_layout()`, and `mvp/config.py` | Holds. Shipped layouts are `default`, `inline`, `centred` and `compact` (`cotton/mvp/page/title/`). |
| An empty `page_info` draws no info button | Read `mvp/views/base.py`, `get_page_info()` | Holds. |
| `PageWidth` holds `NARROW`, `MEDIUM`, `WIDE` and `FULL` on `main` | Read `mvp/views/base.py` | Holds. Fill comes with issue 848. |
| On `main`, an empty title still draws the title component | Read `mvp/templates/page_view.html` and `cotton/mvp/page/title/index.html` | Holds: no `{% if page.title %}` wrapper yet. Removing the element is issue 850's. |
| The icon pack has `copy`, `link`, `undo` and `close`, and lacks `configure` and `code` | Read `mvp/utils.py` | Holds. This feature adds the two. |
| The bundle is built by esbuild from `assets/js/index.js` with htmx in it, and the stylesheet by Tailwind from `assets/tailwind.css` | Read `package.json`, `assets/js/index.js`, `assets/tailwind.css` | Holds. The panel script and styles join those builds. |
| The demo has session support, so the prototype's session path runs | Read `demo/settings.py` | Holds. |
| The prototype draws a list playground, applies an emptied title, and draws the basic page | Requested `/playground/list/`, `/playground/list/?set-page_title=` and `/playground/page/` on the prototype's server | All 200 with the panel. The emptied title gives no heading there because the prototype also carries issue 850's change. |
