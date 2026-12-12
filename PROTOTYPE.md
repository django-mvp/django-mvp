# Prototype: toolbar filters on one row that scrolls sideways

Branch `prototype-toolbar-row`, cut from `main`. A reference for FS-024, never merged.

## The idea

On a phone the search takes the full width, as it does now, and every other toolbar filter sits on a single row below it that scrolls sideways with no visible scroll bar, never wrapping. On a wide screen the search and the filters share one row; the search stays where it is while the filters scroll. Wrapping can be chosen instead, but is not the default.

## What was built

- `mvp/templates/list_view.html`: the search is drawn first in its own wrapper (`mvp-list-toolbar-search`); every other toolbar field goes in one row (`mvp-list-toolbar-scroll`, `data-mvp-toolbar-scroll`); the sort and the Filters button sit after it (`mvp-list-toolbar-controls`) and never scroll.
- `mvp/templates/cotton/mvp/page/list/toolbar.html`: the styles for the three parts, and a short script that marks which ends of the row have more to scroll to. Those ends fade out, which is the only sign the row scrolls. Each fade is at most 1.25rem and grows with how far there is left to scroll that way; where the browser has scroll-driven animations the fades follow the scroll in the same frame with no script, and elsewhere the script sets them on each scroll. Phone: search on the first row, filters and controls on the second. From 48rem: one row, the search 20rem wide.
- `toolbar_wrap = True` on a list view wraps the filters onto more rows instead of scrolling.
- Demo: the list playground's Filters setting gains "Many in the toolbar", and a "Wrap toolbar filters" toggle.

Screens: `/playground/list/?set-filters=many` at 390 px and 1280 px, scrolled to the start and the end, with `set-toolbar_wrap=on`; `/products/`.

## For the rebuild

- **Faked**: the styles and script are inline in the toolbar component. The rebuild moves them to the package's stylesheet and `list_view.js`, and uses the utilities the prebuilt stylesheet can carry.
- The menus of today's compact choice filters and the toolbar dropdown panels open outside the scrolling row, so nothing is clipped. Checked in a browser for both.
- No tests.
