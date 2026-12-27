### Added

- `mvp.config.get_config()` returns the merged configuration, `mvp.config.packaged_defaults()` returns the packaged values, and `mvp.config.reload()` rebuilds the configuration from them and `settings.MVP_CONFIG`. `override_settings(MVP_CONFIG=...)` now changes the configuration for the duration of a test and restores it after. `MVP_CONFIG` is still the same dict, so existing imports keep working.

### Changed

- `CRUDDirectoryMixin.crud_views` reads `MVP_CONFIG["view_names"]` when a view needs it, instead of once when the module loads. A view that sets `crud_views` itself is unchanged.
