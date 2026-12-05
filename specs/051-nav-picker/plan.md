# Implementation Plan: Nav picker

**Branch**: `051-nav-picker` · **Spec**: [spec.md](spec.md) · **Research**: [research.md](research.md)

## Summary

Four Cotton components (`c-nav-picker` and its parts `c-nav-picker.search`, `c-nav-picker.menu`
and `c-nav-picker.show-more`), one Alpine component (`mvpNavPicker`) registered from the bundle, a
demo page with a demo search address. The look and the behaviour are agreed on the design reference
branch, so the templates, the script and the demo page are **copied to the same paths and cleaned
to this repository's standards, never redrawn**. The behaviour is rebuilt test-first: each story
starts with tests written against the specification, red until the ported file is in place, then
green.

## Technical context

- Python 3.12+, Django 5.2, 6.0 and 6.1, Cotton, Alpine 3.16.1 (already bundled), daisyUI 5.7.0.
- The script is tested in a browser with Playwright (`*_e2e.py`, the exception Article XIV allows):
  the picker's own address is answered by `page.route` with stubbed JSON, so slow, overtaken,
  failing and renamed-key answers are exact. The markup and the demo's address are tested from
  rendered HTML and the test client.
- A picker under test is served by a test URLconf (`urlconf_of` in `tests/conftest.py`) whose view
  renders its markup inside `mvp/base.html`, as `tests/test_components/test_breadcrumbs_e2e.py`
  does. `page.route` is set before `page.goto`, so the request made on load is stubbed too.
- Front-end artifacts are committed: `npm run build:js:prod` after editing `assets/js/` and
  `invoke build-stylesheet` after editing templates that use new utilities.

## Constitution check

| Article | Applies | How |
|---|---|---|
| I Testing | yes | test-first per task. Wording and layout untested. The data attributes the script reads, the parts present or absent, and every behaviour of the script are tested |
| II Simplicity | yes | one script, four small templates, no template tag, no setting, no Python helper in the package |
| III Anti-abstraction | yes | `fetch`, `URL` and Alpine used as they are |
| V Security | yes | rows are drawn with `x-text` and `:href` from the server's JSON, never `x-html`. A `javascript:` address in a result is the developer's server's answer, as for any link they draw. The picker adds no request but the developer's address and the `next` address it answered with |
| VI Documentation | yes | `docs/components.md`, `CONTEXT.md` and `CHANGELOG.md`, in the story that introduces each name |
| VII Dependencies | yes | none added |
| VIII i18n | yes | `{% translate %}` for the four default strings. The demo is not translated |
| XI Components are the public API | yes | four new components under `mvp/templates/cotton/nav_picker/` |
| XIII Rendered markup is a contract | yes | the `data-` attributes on the root and `x-model` on the search box are tested |
| XV Committed artifacts | yes | the bundle and stylesheet are rebuilt and committed |

## The files, and where each comes from

Ported means copied from the design reference and cleaned. No file is redrawn.

| File | Source | Cleaning |
|---|---|---|
| `mvp/templates/cotton/nav_picker/index.html` | ported | none expected |
| `mvp/templates/cotton/nav_picker/search.html` | ported | the default placeholder through `{% translate %}` |
| `mvp/templates/cotton/nav_picker/menu.html` | ported | the failure note, the default nothing-found message and the loading label through `{% translate %}`. The three notes in one always-rendered `role="status"` region |
| `mvp/templates/cotton/nav_picker/show_more.html` | ported | the default label through `{% translate %}` |
| `assets/js/nav_picker.js` | ported | named constants, no leading-underscore names, line length 88 |
| `assets/js/index.js` | edited | import and `registerNavPicker(Alpine)` |
| `demo/nav_picker.py` | ported | `_WORDS`, `_KINDS` and `_OWNERS` lose their leading underscore, lines fit 88, no `fmt: skip` |
| `demo/templates/demo/components/nav-picker.html` | ported | as it is |
| `demo/urls.py`, `demo/views.py`, `demo/component_docs.py` | edited | the `nav-picker-search` address before the slug pattern, the page's context, the component's entry |
| `mvp/static/js/django-mvp.js`, `mvp/static/css/django-mvp.css` | rebuilt | the repo's build |

## The public surface

### `c-nav-picker`

The root. `url` (the address, required), `param` (default `q`), `results` (default `results`),
`next` (default `next`), `group` (a dotted path), `class`. It carries `x-data="mvpNavPicker"` and
the settings as `data-url`, `data-param`, `data-results`, `data-next` and `data-group`. Its slot is
the parts and the developer's own markup. It draws nothing else.

### Parts

- `c-nav-picker.search`: `placeholder` (also the accessible name), `class`. `x-model="query"`.
- `c-nav-picker.menu`: `empty`, `class`. Its slot is the row template. Without one the default row
  is drawn.
- `c-nav-picker.show-more`: `text`, `class`.

### The script's state

`query`, `items`, `nextPage`, `loading`, `failed` and a counter of requests asked. `sections` groups
`items` by the dotted path. A request whose counter is no longer the latest changes nothing.

## Stories and how each is tested

| Story | Server-side tests | Browser tests |
|---|---|---|
| US1 | the root's data attributes with defaults and with renames, the parts rendered alone, no frame, the search box's accessible name, the empty and Show more props, the demo address's shape and paging | the page asks once on load, fixed parameters kept, renamed parameter and keys, parts apart in a card, two pickers independent, the bundle registers the component (the suite's network guard fails any request to another site) |
| US2 | none | debounce, overtaken answer dropped, loading, empty and failure notes, failure keeps the list, Tab and Enter follow a link, clearing the box returns to the plain list |
| US3 | the demo address's `next` | Show more offered and hidden, appends in order, hidden while waiting, a new search starts again, a failed page keeps the list, Show more is not offered after a new search fails, a Show more answer overtaken by a new search is dropped |
| US4 | none | headings in order of first appearance, later pages join headings, no value under no heading, no `group` no headings |
| US5 | the menu's slot is rendered into the row | the developer's row drawn per result, under headings, after Show more, the default row absent |

## Documentation

- `docs/components.md`: a "Nav picker" section under Navigation with the four components, the
  answer's shape and a worked example, in the story that introduces them (US1). US3, US4 and US5
  add their sentences (`Show more`, `group`, the row template).
- `CONTEXT.md`: the nav picker and its parts, with US1.
- `CHANGELOG.md`: one entry, with US1.

## Departure from the design reference's script

When a new search fails, the script clears the next page's address, so Show more is not offered
for a list that belongs to the earlier search (D11).

## Risks

- The picker's markup is ported: a cleaning edit that changes a class changes the look. Before the
  pull request is marked ready, the demo page is compared with the design reference's at 1280 and
  390 wide. That comparison is also what shows that a long label stays on one line within the list
  (spec US2 scenario 8, FR-011): layout is not asserted by a test (D12).
