### Fixed

- A mounted app whose URL module is also included the ordinary way, for example `path("again/", include("pkg.urls"))` beside `mount("mounted/", app)`, served every page under the second prefix with no access check and no warning. `manage.py check` now reports each such include as warning `mvp.W007`, and `docs/mounted-apps.md` says the app's check guards only the mounted route.
- Mounting an app that declares no `menu` made every page of the site that no mount serves fail with `AttributeError: 'NoneType' object has no attribute 'process'`. Such an app now claims no pages, and pages outside it draw the application menu.
