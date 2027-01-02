### Fixed

- A list row's swipe buttons now follow its menu. When a press changes an action in place (its words and icon swap, or an action is added, removed or swapped in by htmx), the row draws its buttons again from the menu, where before they kept the old words and icons until the page reloaded. An open row stays open. There is nothing to call; see "Change an action in place" in `docs/developer/list-rows.md`.
