### Added

- Every page starts with a "Skip to content" link, hidden until a keyboard user tabs to it, that jumps past the header and the sidebar to the page's main area.

### Fixed

- The sign-in, sign-out, entrance and error pages had no `<main>` landmark. The entrance card is now the page's `<main id="mvp-main">`, as `<c-app.main>` is in the shell.
- After a boosted sidebar link, focus stayed on a link that was no longer there. It now moves to the new page's main area.
