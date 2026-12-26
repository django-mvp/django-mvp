### Fixed

- After moving between pages with the boosted sidebar, the filter row's button on a phone opens the row on every tap. The list page's script used to be loaded again on each visit and its listeners piled up, so the button flipped the row twice and did nothing on every second visit. It is now part of the bundled script and starts once.
- A list's filter and sort dropdowns keep their top-layer positioning and their `aria-expanded` state after a filter, sort or page change. They were upgraded only on a full page load or a body swap, and the list region's swap replaced them with plain ones.
- Scroller fades are set again for content a swap brings in.

### Changed

- Behaviour bound to the page's own markup starts through `onPage()` (on load and after every body swap) or `onContent()` (for every piece of new content htmx brings in), registered in `assets/js/index.js`, so a new module cannot work on first load and stop after the first sidebar click. `assets/js/dropdown.js` exports `upgradeDropdowns()` in place of `startDropdowns()`, and the row and breadcrumb components no longer upgrade dropdowns themselves.
