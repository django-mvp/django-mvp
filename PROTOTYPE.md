# Prototype: each installed app adds its own styles to the project's Tailwind build

Branch `prototype-tailwind-app-css` in django-mvp, daisy-cotton, django-mvp-forms and
django-mvp-tables. Never merged; it is the reference for the rebuild.

## The idea

Packages built on django-mvp (forms, tables, charts and others) draw their own components, and
their classes have to reach the project's stylesheet. Scanning site-packages alone misses classes
a component puts together from its attributes. django-mvp's own build has been carrying hand-kept
class lists for other packages.

An app names a Tailwind stylesheet on its AppConfig. `python manage.py mvp_tailwind` finds every
installed app that names one, writes their imports into `_apps.css` beside the project's entry
stylesheet, and runs the Tailwind CLI.

## What it's based on

- Tailwind v4 reads every `@source` path from the stylesheet that contains it, including an
  imported one, so `@source ".."` in `<app>/tailwind/index.css` is the app's own directory
  wherever it is installed. Checked against Tailwind 4.3.2, including inside a gitignored `.venv`.
- `@source inline("btn-{primary,secondary}")` emits classes no scan can see.
- Importing the same file twice copies its rules twice, so packages never import each other: the
  command imports each app once.
- Django finds an app's templates, static files and commands from the app itself. Styles follow
  the same model, and the first app in `INSTALLED_APPS` wins a tie, as its templates do.

## What was built

| Repo | Change |
|---|---|
| django-mvp | `mvp_tailwind` rewritten: `apps` (default), `build`, `watch`, `--minify`, `-i`/`-o`, `MVP_TAILWIND` setting for defaults. `MvpConfig.tailwind_css`. `mvp/tailwind/index.css` imports `base.css`, `playground.css` (moved from `assets/`) and `utilities.css` (the utility pack, moved from `assets/tailwind.css`). The daisy-cotton and django-mvp-forms class lists are gone from django-mvp. The prebuilt `django-mvp.css` is built by the same command from the demo's installed apps. |
| daisy-cotton | `DaisyCottonConfig.tailwind_css`. `daisy_cotton/tailwind/index.css`: scans the package and lists the responsive and variation classes the components put together. |
| django-mvp-forms | `MvpFormsConfig.tailwind_css`. `mvp_forms/tailwind/index.css`: scans the package and lists the colour classes the widgets build in Python. |
| django-mvp-tables | `MvpTablesConfig.tailwind_css`. `tables.css` moved to `mvp_tables/tailwind/` and built in, no longer linked from each table. The demo is a host project: `demo/assets/tailwind.css`, `package.json`, `MVP_TAILWIND` setting, `base.html` loads `demo/app.css` only. |

The tables demo serves the prototype on port 8067.

## Checked

- django-mvp's prebuilt stylesheet: every class in the released file is in the new one except
  `w-44`, which the old build only found by scanning its own previous output.
- The tables demo: 75 pages crawled, 402 classes in use. Every class the old two stylesheets
  styled, the new single stylesheet styles. One more is styled than before (`scroll-mt-24`).
- In a browser at 1280 and 390 wide, every demo page loads `app.css` only, the table rules apply,
  and nothing overflows.

## Decided on my own

- The path is relative to the app's directory, not its static directory, so the file is never
  published by `collectstatic` and `@source ".."` reaches the app.
- The first app in `INSTALLED_APPS` is imported last, so its rules win a tie.
- A named file that is missing stops the build with the app's name.
- `_apps.css` holds absolute paths for this machine: rewritten on every run, gitignored, and left
  untouched when nothing changed so `watch` doesn't rebuild for nothing.
- The prebuilt `django-mvp.css` still covers django-mvp, daisy-cotton and django-mvp-forms, the
  packages django-mvp depends on. A project that installs tables, charts or anything else builds.

## Faked or skipped

- No tests. The rebuild needs: the command's discovery, order, missing-file error and unchanged-
  file behaviour; and in each package, a test that renders every variant and fails on a class
  its own stylesheet doesn't emit (replacing django-mvp's tests that check other packages).
- Old `mvp_tailwind` output (printing a whole entry, `--paths`) is gone with no deprecation path.
- django-mvp-forms' `tomselect.css` and `toolbar-dropdown.css` are still linked separately.
- django-mvp-layout, django-mvp-charts, django-mvp-sphinx and the other packages don't name a
  stylesheet yet.
- Docs (`docs/styling.md`, the theming page) still describe the old command.
- The tables demo's environment has the three other branches installed editable.

## What it replaces

- django-mvp: about 50 `@source inline` lines for other packages, the hard-coded imports of
  daisy_cotton and mvp_forms in `mvp_tailwind`, and its daisy-cotton coverage test.
- django-mvp-tables: the `<link>` to `tables.css` in both table templates.
