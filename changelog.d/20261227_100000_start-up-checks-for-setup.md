### Added

- `manage.py check` now reports a project that is missing what django-mvp needs, and each message names the line to add: an app that is not installed (`mvp.E014`: `django_cotton`, `easy_icons`, `flex_menu`, `mvp_layout`), the `mvp_config` and `request` context processors (`mvp.E015`), `EASY_ICONS["default"]` (`mvp.E016`) and `FLEX_MENUS["renderers"]["sidebar"]` (`mvp.E017`). A missing `crispy_forms` or `mvp_forms` (`mvp.W011`) and a crispy template pack that is not `daisyui` (`mvp.W012`) are warnings, because only the pages that draw a form need them, so a project without such pages still passes. Before, each of these passed the check and failed only when a page loaded, or, for a missing `django_cotton`, drew raw `<c-…>` tags with no error.
- A misspelled `MVP_CONFIG` key is now a warning that names the closest known key (`mvp.W008`), and a value of the wrong shape is an error naming its exact path (`mvp.E019`). A section given as text, such as `"sidebar": "icons"`, no longer crashes `manage.py check`. A resolver path that does not import (`mvp.E020`), a navbar widget with no component (`mvp.E021`) and an installable-app setting that is not a dict with a `theme_color` (`mvp.E022`) are errors, and installable-app images that are not in static files are a warning that names `mvp_pwa_icons` (`mvp.W009`).
- A URL pattern that serves a create, update or delete view with no access mixin, on a project without Django's `LoginRequiredMiddleware`, is a warning (`mvp.W010`). A view that is open on purpose takes `@login_not_required`. These views have no access control of their own, like Django's.
- `docs/troubleshooting.md` lists every check ID in one table and has a "First run" section keyed by the error text a new project meets.

### Changed

- The search check for a kind name with nothing registered under it is now `mvp.E013`. It shared `mvp.E004` with the missing `object_preferences` app, so silencing one silenced the other. A project that silenced `mvp.E004` for the search should list `mvp.E013` instead.
- The error for a project still on Django's `auth.User` says that `AUTH_USER_MODEL` is `auth.User` and must be pointed at a user model that includes `PreferencesMixin`, before the first `migrate`.
- The development sign-in page tells people to install django-mvp-accounts, which replaces the archived django-accounts-center.
