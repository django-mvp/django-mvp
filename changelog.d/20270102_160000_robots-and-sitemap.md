### Added

- `MVP_CONFIG["seo"]` serves `/robots.txt` and `/sitemap.xml` from `mvp.urls`. Both are off by default, and neither route exists while the setting is off, so a project serving its own files there keeps them. `robots.txt` names the paths in `MVP_CONFIG["seo"]["robots"]["allow"]` and `["disallow"]` and ends with the sitemap's address; a project can override its template, `mvp/seo/robots.txt`. See `docs/developer/search-engines.md`.
- `mvp.seo.register(name, sitemap)` adds a project's `django.contrib.sitemaps` sitemap to `sitemap.xml`, and `MountedApp.sitemap` lets a mounted app add its own, listed under the prefix the host mounted it at. An app whose `check` refuses the request adds nothing.
- `manage.py check` reports `MVP_CONFIG["seo"]` turned on without `django.contrib.sitemaps` in `INSTALLED_APPS` (`mvp.E023`).
