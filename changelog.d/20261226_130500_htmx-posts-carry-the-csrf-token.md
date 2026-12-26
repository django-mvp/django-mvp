### Fixed

- An htmx request that changes something, such as a list row action with `hx-post` outside a form, is no longer refused with `403 Forbidden (CSRF token missing.)`. `mvp/base.html` writes a `<meta name="csrf-token">`, and the bundled script sends it as `X-CSRFToken` on every non-GET htmx request to the same site. The reorderable list uses the same header instead of its own copy.
