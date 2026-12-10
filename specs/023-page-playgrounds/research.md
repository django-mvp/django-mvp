# FS-023 research

## Assumptions checked

Checked on 2026-12-10 against `main` at `a9ba08b9` and the prototype branch served locally.

| Assumption | How it was checked | Result |
|---|---|---|
| A list's title falls back to the model's plural name when `page_title` is empty, so an emptied title needs the getter overridden | Read `mvp/views/list.py`, `get_page_title()` | Holds. Edit pages do not: `get_page_title()` in `mvp/views/edit.py` returns an empty string when `page_title` is empty and otherwise applies `%` formatting with the model's `verbose_name`. |
| An unset title layout comes from `MVP_CONFIG["page_title"]["layout"]`, per `page_type` | Read `mvp/views/base.py`, `get_page_title_layout()`, and `mvp/config.py` | Holds. Shipped layouts are `default`, `inline`, `centred` and `compact` (`cotton/mvp/page/title/`). |
| An empty `page_info` draws no info button | Read `mvp/views/base.py`, `get_page_info()` | Holds. |
| `PageWidth` holds `NARROW`, `MEDIUM`, `WIDE` and `FULL` on `main` | Read `mvp/views/base.py` | Holds. Fill comes with issue 848. |
| On `main`, an empty title still draws the title component | Read `mvp/templates/page_view.html` and `cotton/mvp/page/title/index.html` | Holds: no `{% if page.title %}` wrapper yet. Removing the element is issue 850's. |
| The icon pack has `copy`, `link`, `undo` and `close`, and lacks `configure` and `code` | Read `mvp/utils.py` | Holds. This feature adds the two. |
| The bundle is built by esbuild from `assets/js/index.js` with htmx in it, and the stylesheet by Tailwind from `assets/tailwind.css` | Read `package.json`, `assets/js/index.js`, `assets/tailwind.css` | Holds. The panel script and styles join those builds. |
| The demo has session support, so the prototype's session path runs | Read `demo/settings.py` | Holds. |
| The prototype draws a list playground, applies an emptied title, and draws the basic page | Requested `/playground/list/`, `/playground/list/?set-page_title=` and `/playground/page/` on the prototype's server | All 200 with the panel. The emptied title gives no heading there because the prototype also carries issue 850's change. |

## Planning notes, answered

| Note | Result |
|---|---|
| The prototype (screens and recorded decisions) | **Adopted.** Look ported file by file (see `plan.md`, "Look port"). Its Python is rebuilt test-first. |
| Shared pieces 1 to 11 | **Adopted.** Built here. `python_source()` becomes a public module function with a plain name, because the repo allows no leading underscores. |
| Faked or skipped, 12 to 19 | **Adopted.** Tests, build, lazy text and imports in the code, context code that runs, the info switch decision, the guide and the live announcement are tasks T001 to T018. |
| `PAGE_WIDTHS` follows `PageWidth` | **Adopted.** Built from `PageWidth` members, so Fill arrives with issue 848. |
| Issue 846 may drop the title layouts | **Not adopted as work.** If it lands first, the title layout field and `TITLE_LAYOUTS` leave `PageSettings` and their test. Nothing here depends on it. |
| django-mvp-tables' `TableDemoView` is the next user | **Adopted as a constraint.** The public API (fields, targets, badges, `attribute=False`) covers what its session and settings code does. No change in that repository. |

## What already exists

| New piece | Where the search stopped |
|---|---|
| Settings fields | Django forms fields: subclassed, not rewritten |
| Page setting getters | this repo (`mvp/views/`): read, not duplicated |
| Panel dialog | the browser's `<dialog>`: `<c-modal>` and `<c-bottom-sheet>` cannot be a sheet and an end card |
| Live redraw | an installed package (htmx): used |
| Copy to clipboard | the browser (`navigator.clipboard`) |
| Switch, joined buttons, inputs | an installed package (daisyUI classes through Tailwind) |
| Python source for a value | new code: no maintained package writes a view class from values; Django's `MigrationWriter` serialiser writes migrations, not view code |
| The panel, trigger, script, styles, module | new code, from the prototype |
