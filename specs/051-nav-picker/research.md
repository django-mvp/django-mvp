# Research: Nav picker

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

The site search (`specs/046-site-search/`, `mvp/templates/cotton/mvp/search/`,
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
