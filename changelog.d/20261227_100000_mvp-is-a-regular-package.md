### Fixed

- A project with a folder called `mvp` on its Python path starts again. `mvp` is now a regular package, so Django no longer finds two locations for the app. `mvp.__version__` holds the installed version.
