### Fixed

- The styled 500 page renders without the project's context processors and falls back to a bare response on any error, so it still appears while the database is down. A context processor that raises no longer turns it into the server's own error page.
- The logo, icon and avatar resolvers handle a mistake the same way. A resolver that raises is logged with its traceback and, with `DEBUG` off, the page draws without the image; with `DEBUG` on the error is raised again. Before, a logo or icon resolver hid every error silently and an avatar resolver broke every page that drew the sidebar's account button.
- The stylesheet is rebuilt from the current templates.
- `npm run build:css` and the other front-end scripts call `uv run python`, so they work on a system with no `python` command.
