# Prototype: toolbar filters on one row that scrolls sideways

Branch `prototype-toolbar-row`, cut from `main`. A reference for FS-024, never merged.

## The idea

On a phone the search takes the full width, as it does now, and every other toolbar filter sits on a single row below it that scrolls sideways with no visible scroll bar, never wrapping. On a wide screen the search and the filters share one row; the search stays where it is while the filters scroll. Wrapping can be chosen instead, but is not the default.

## What was built

- **`<c-mvp.scroller>`** (`mvp/templates/cotton/mvp/scroller.html`): a reusable row that scrolls sideways with no scroll bar. The ends with more to scroll to fade out, each by at most 1.25rem, in step with the scroll: on the compositor through scroll-driven animations where the browser has them, by a short script elsewhere. Props: `wrap` (wrap onto more lines instead of scrolling), `gap`, `class`.
- **The toolbar** (`mvp/templates/list_view.html`, `mvp/templates/cotton/mvp/page/list/toolbar.html`):
  - Phone: the first row holds the search, the sort and, when the filter row collapses, the button that shows and hides it. The second row is the filter row, a `<c-mvp.scroller>` of every other toolbar filter.
  - From 48rem: one row. The search (20rem) does not scroll, the filter row takes the room between it and the sort.
  - The filter row's last item is **More**, which opens the filter panel (the drawer on a phone). It is drawn only when the panel has fields, carries the count of applied panel filters, and is hidden while the panel is a column beside the list, as the Filters button was.
- **`toolbar_wrap = True`**: the filter row wraps instead of scrolling.
- **`toolbar_collapsible = True`**: on a phone, the filter button in the first row shows and hides the filter row, which opens and closes with a short height transition (none with reduced motion). The row starts closed unless one of its filters is applied; the button carries the count of applied row filters and `aria-expanded`. From 48rem the row is always shown and the button is hidden.
- Demo: the list playground's Filters setting gains "Many in the toolbar", with "Wrap toolbar filters" and "Collapsible filter row" toggles.

Screens: `/playground/list/?set-filters=many`, with `&set-toolbar_collapsible=on` and `&set-toolbar_wrap=on`, at 390 px and 1280 px; `/products/`.

## For the rebuild

- **Faked**: the styles and script are inline in the toolbar component and in `<c-mvp.scroller>`, which writes its style block once per instance. The rebuild moves them to the package's stylesheet and `list_view.js`, and uses the utilities the prebuilt stylesheet can carry.
- The menus of today's compact choice filters and the toolbar dropdown panels open outside the scrolling row, so nothing is clipped. Checked in a browser for both.
- No tests.
