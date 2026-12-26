### Fixed

- Sharing a page whose address has two or more query parameters, or whose title contains `&`, `'` or `"`, sends the right address and text. The share menu's default address and title were HTML-escaped before being URL-encoded, so the second parameter arrived as `amp;b`.
