# Upgrading

django-mvp is at 0.x. A minor release (0.54 to 0.55) can change an import path, a setting, a
template or a component's attributes, and a patch release (0.54.0 to 0.54.1) is smaller, usually
fixes. Read the [changelog](https://github.com/django-mvp/django-mvp/blob/main/CHANGELOG.md)
for every release between the one you run and the one you are moving to.

## Upgrade a project

1. Read the changelog entries between your version and the new one. Every change that can
   break a project is marked **Breaking:** and says what to change.
2. Install the new version, with the pins of your other packages as they are:

   ```bash
   pip install --upgrade django-mvp
   ```

3. Run `python manage.py check`. It reports an `MVP_CONFIG` key django-mvp does not read (`mvp.W008`),
   a value of the wrong shape (`mvp.E019`) and anything the package needs that the project
   does not have. Every check ID is listed in
   [Troubleshooting](../troubleshooting.md#start-up-checks).
4. Run the project's tests with deprecation warnings switched on (below), and fix what they
   name.
5. If the project builds its own stylesheet, run `python manage.py mvp_tailwind build` again.
   The packaged components can use classes your last build did not include. See
   [Styling](../styling.md).
6. Run `python manage.py migrate`. django-mvp has no migrations of its own. A package it
   depends on can add one, and the release notes of that package say so.

## Dependencies

The changelog names a new minimum for a package django-mvp builds on when a release needs
one, for example "django-mvp-forms 0.12.0 or later is required". The packages
django-mvp depends on install with it and are pinned only by the minimum version in
`pyproject.toml`. A new release of `daisy-cotton`, `django-mvp-forms`,
`django-mvp-layout`, `django-flex-menus`, `django-easy-icons` or `django-object-preferences`
installs without waiting for a django-mvp release.

## Deprecation warnings

Where django-mvp still accepts something it means to remove, it raises
`mvp.warnings.MVPDeprecationWarning`. Python hides `DeprecationWarning` by default, so switch
this one on. In a pytest project, make it an error:

```toml
# pyproject.toml
[tool.pytest.ini_options]
filterwarnings = ["error::mvp.warnings.MVPDeprecationWarning"]
```

Elsewhere, show it for the session:

```python
import warnings

from mvp.warnings import MVPDeprecationWarning

warnings.simplefilter("always", MVPDeprecationWarning)
```

A name that is deprecated stays for at least one minor release before it is removed. The
warning says what to do instead, and the changelog lists the deprecation under
**Deprecated**. What counts as public is listed in the [public API](../reference/public-api.md).

## What a release does not move

A visitor's choice of theme is stored in the browser, and it is read before the site's
default theme. A new default does not replace it. See [Theming](../theming.md).

## Where each kind of change is recorded

| Heading in the changelog | What it means for a project |
| --- | --- |
| **Added** | Something new. Nothing to change. |
| **Changed** | A behaviour or a default differs. Read it. A change marked **Breaking:** needs an edit. |
| **Deprecated** | Still works, and warns. Move off it before it is removed. |
| **Removed** | Gone. The entry names what replaces it. |
| **Fixed** | A defect corrected. |
| **Security** | A vulnerability closed. Upgrade promptly. |
