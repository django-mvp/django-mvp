### Added

- `<c-mvp.actions.language-switcher>` and `<c-mvp.actions.language-switcher-modal>` take a `heading` attribute, which replaces "Select a language" in the menu's title or the dialog's title and in the trigger's accessible name.
- `<c-mvp.actions.language-switcher.item code="…">` draws one language as a menu entry, with its code, its own name and its English name, checked when it is the current language. Both switchers use it, the dropdown in a small menu and the dialog in a large one.

### Changed

- Both switchers' triggers show the current language's code after the globe, so they are no longer square.

### Fixed

- The dropdown switcher's trigger had no accessible name. Both triggers are now named after the heading and the current language, such as "Select a language: English".
- The dropdown's menu was 30.5rem tall whatever the number of languages. It now fits its languages, up to the height of the window.
- Language names that Django gives in lowercase, such as "español" and "français", now start with a capital letter in both switchers.
- Both switchers were drawn when only one language is available. They now draw nothing.
