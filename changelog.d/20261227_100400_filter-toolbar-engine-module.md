### Changed

- The filter toolbar engine, `FilterContextMixin` and `FilterPlacement`, is in `mvp.filtering`, so a page that is not a list view can use it. `from mvp.views.list import FilterContextMixin` still works; `FilterPlacement` is imported from `mvp.filtering`.
