### Added

- A button with `data-mvp-dialog-open="<id>"` opens the dialog with that id, and a button with `data-mvp-dialog-close` closes the dialog it is in, from the bundled script and with no inline handler.

### Fixed

- The close buttons of `<c-modal>`, `<c-modal.header>` and `<c-bottom-sheet>`, a click outside a dialog, the page-info button, the empty list's "Add new" button and the compact pager's page select work on a site whose Content-Security-Policy leaves out `'unsafe-inline'`. None of the package's templates carries an inline event handler any longer.
