# FS-017 research

Built from:

- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/051-nav-picker/research.md

Research and planning fill this file. Only the checks the specification depends on are here yet.

## Assumptions checked

- **Alpine ships with the package.** `package.json` bundles `alpinejs` 3.16.1 into
  `mvp/static/js/django-mvp.js`, loaded by `mvp/templates/mvp/base.html`. `assets/js/index.js`
  registers the package's other Alpine components (`mvpSheet`, `mvpBreadcrumbs`, `mvpPageSide`),
  and the picker's component joins them there, which keeps goal G14 (FR-006).
- **Nothing on `main` is called nav picker.** No `mvp/templates/cotton/nav_picker/` directory and
  no `nav_picker.js` exist, so the new tags clash with nothing.
- **The places the demo puts the picker exist on `main`.** `c-mvp.dropdown`
  (`mvp/templates/cotton/mvp/dropdown/index.html`), `c-card` with `c-card.header` and
  `c-card.footer`, both offering an `end` slot (`mvp/templates/cotton/card/`), and `c-modal`
  (`mvp/templates/cotton/modal/`).
- **The demo's component pages are routed.** `demo/urls.py` serves `components/<slug:slug>/`
  through `ComponentDocView`, which looks the slug up in `demo/component_docs.py`. The picker's
  page is one more entry, and its search address is routed before the slug pattern.
- **The `search` icon the search box uses is already in use** on `main`, in the site search dialog
  and the list filters.
- **Translation is required of the package.** `CONSTITUTION.md` requires every user-facing string
  in the package to be translatable, and exempts the demo.

## The site search, read for reuse

The site search (`specs/016-site-search/`, `mvp/templates/cotton/mvp/search/`,
`assets/js/search.js`) answers a different need: a site-wide dialog over every registered kind,
whose results the server draws as HTML and htmx swaps in, with a keyboard of its own (Ctrl K and
`/` to open, arrow keys to move a highlight, Enter to open it). The picker asks any address for
JSON and draws its rows in the browser from the developer's template, with no keyboard of its own.

- **Reused:** nothing at the code level. Its server-drawn results cannot render a row template
  the developer writes in Alpine, and its keyboard is one the picker deliberately does without.
- **Kept consistent:** the search box is daisyUI's `input` with the same `search` icon, the box is
  `type="search"` with autocomplete off, and the pause before asking the server is of the same
  order (the site search waits 180 ms, the design reference's script 200 ms).
- **No clash:** `assets/js/search.js` opens the site search on `/` only when the key is pressed
  outside a text field, so typing `/` in the picker's box types it. Its other listeners act only
  inside the site search dialog.
- **Vocabulary:** `CONTEXT.md` uses "Group" for what one kind found in the site search. The
  specification calls the picker's groupings headings to keep the two apart. The picker's
  attribute stays `group`, as agreed.

## What already exists

| Piece the plan needs | Where the search stopped |
| --- | --- |
| The Alpine runtime, the registration point | This repo: `assets/js/index.js` registers every Alpine component. `registerNavPicker(Alpine)` joins them. |
| The search box | An installed package: daisyUI's `input` with the `search` icon, as the site search draws it. |
| The list and its headings | An installed package: daisyUI's `menu` with `menu-title`. No new classes. |
| Show more | An installed package: daisyUI's `btn`. |
| Fetching, URL building, cancelling a stale answer | The browser: `fetch`, `URL` and `URLSearchParams`. A counter drops overtaken answers. No library. |
| The pause before asking | New code, three lines: a timer cleared on each keystroke. Alpine's `x-model.debounce` cannot also cancel a pending search when the box is cleared and re-run the first page, so the script owns the timer. |
| The dropdown, card and modal the demo uses | This repo: `c-mvp.dropdown`, `c-card`, `c-modal`. |
| The demo's search address | New code, demo only: `demo/nav_picker.py`, a hand-written view answering in Django REST framework's shape. Django REST framework is not a dependency of this package and is not added. |
| Translating the package's strings | Django: `{% translate %}` in each template. |
| Testing the script | This repo: Playwright through `tests/conftest.py` (`page`, `live_server`, `wait_for_alpine`, `wait_until_still`). No JavaScript test runner is added. |

## Planning notes, answered

1. **The design reference** (note 1): adopted. Its four items are the five stories.
2. **The look is ported** (notes 2 and 3): adopted. The files are copied to the same paths and
   cleaned to the repository's standards. Only the nav picker's files and wiring are taken.
3. **Shared pieces** (note 4): none, nothing to build for another feature.
4. **Design rules** (notes 5 to 7): adopted. No custom class names, a minimal truncating row,
   settings as data attributes, no template tag.
5. **Existing first** (note 8): answered above, "The site search, read for reuse". The default,
   the reference's own script, stands.
6. **No tests in the reference** (note 9): adopted. Behaviour of the script is tested in the
   browser with the server's answers stubbed, the markup and the demo's address with the test
   client.
7. **Translation** (note 10): adopted. The default placeholder, nothing-found message, failure note
   and Show more label go through `{% translate %}`, and the loading note carries a screen-reader
   label. The demo stays untranslated.
8. **Assistive technology** (note 11): adopted in part. The three notes sit in one
   always-rendered `role="status"` region, which changes no look. A live region that enters the
   page with its text already inside is often not announced, so the region itself is never hidden
   and only the notes inside it toggle with `x-show`.
9. **`CONTEXT.md`** (note 12): adopted. It gains the nav picker and its parts.
