# FS-002: Front end, themes and branding

**Serves**: G5 (A polished, modern look and feel out of the box), G6 (No front-end build tooling required to use the package), G8 (Theming and branding without forking templates), G14 (Every asset the shipped components and shell need is shipped and versioned with the package, never fetched from a third party at page load. The icon set is the exception: it stays replaceable, so a project chooses where it comes from)

django-mvp is styled with Tailwind CSS v4 and DaisyUI 5. It ships a prebuilt, committed stylesheet
and a committed JavaScript bundle, so a project installs the package and gets a finished front end
with nothing to build and nothing fetched from a third party except the icon set's stylesheet. Every
prebuilt DaisyUI theme ships in that stylesheet. A developer picks the applied theme, its dark
partner and the themes a visitor may switch between in `MVP_CONFIG["theme"]`, writes a theme of
their own as a plain CSS file, and puts their own logo and icon on the site through resolver
functions. A developer who writes Tailwind classes outside the prebuilt set builds their own
stylesheet with `manage.py mvp_tailwind build`, which brings in the classes of every installed
package that names a Tailwind stylesheet. A package author names that stylesheet on the package's
AppConfig. A user of the site switches theme and keeps their choice.

## User stories

### US-1 — A developer uses the packaged front end, and builds their own stylesheet when they need to — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/840

The developer installs the package and uses its components and templates with no build tooling.
When they write utility classes the prebuilt stylesheet does not carry, or install a package built
on django-mvp that the prebuilt stylesheet does not cover, they build their own stylesheet with
`mvp_tailwind build`.

**Acceptance scenarios**

1. **Given** a project with the package installed and no front-end tooling, **When** any page is
   drawn, **Then** it loads `css/django-mvp.css`, `mvp_layout/layout.css`, `mvp_layout/layout.js`
   and `js/django-mvp.js` from the project's own static files, and every packaged and daisy-cotton
   component is styled.
2. **Given** a template that composes packaged components, raw DaisyUI component classes or
   classes from the curated utility set, **When** it is drawn, **Then** it is styled with no build.
3. **Given** a developer who needs classes outside the prebuilt set, **When** they run
   `python manage.py mvp_tailwind build`, **Then** `_apps.css` beside their entry stylesheet
   imports the stylesheet of every installed app that names one, django-mvp's among them, and
   scans daisy-cotton's installed templates, and Tailwind builds their stylesheet from the entry.
4. **Given** a project that overrides the `styles` block, **When** a page is drawn, **Then** its
   own stylesheet replaces `css/django-mvp.css`.
5. **Given** `MVP_CONFIG["icon_stylesheet"]`, **When** a page is drawn, **Then** a full URL or a
   path starting with `/` is linked as written, any other value as a static file, and `None`
   links nothing.

### US-2 — A developer chooses and writes the site's themes — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/840

The developer names the theme applied by default, its dark partner and, optionally, the list of
themes the switcher offers. Any prebuilt DaisyUI theme works by name. Their own theme is a CSS
block scoped to `[data-theme="<name>"]` in a file they load.

**Acceptance scenarios**

1. **Given** no `theme` settings, **When** a first-time visitor loads a page, **Then** it is drawn
   in DaisyUI's `light`, and the theme control moves between `light` and `dark`.
2. **Given** `theme.default` and `theme.dark` naming any prebuilt theme, **When** a page is drawn,
   **Then** that theme applies before first paint with nothing installed or fetched.
3. **Given** a project stylesheet defining `[data-theme="acme"]` and `theme.default: "acme"`,
   **When** a page is drawn, **Then** the project's theme applies, whatever order the stylesheets
   load in.
4. **Given** `theme.choices` as names or `(name, label)` pairs, **When** the theme controller is
   drawn, **Then** it is a menu listing exactly those themes in order, showing each label.
5. **Given** a `choices` entry that is neither a string nor a pair, **When** the system checks run,
   **Then** error `mvp.E012` names it.
6. **Given** a theme name that matches no theme block, **When** a page is drawn, **Then** the page
   renders in the default theme and nothing reports the name.
7. **Given** a theme that sets properties on `.mvp-header` or `.mvp-sidebar`, **When**
   a page is drawn in that theme, **Then** those regions take them.

### US-3 — A developer puts the project's brand on the site — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/840

The developer places their logo and icon in static files, or points the brand resolvers at
functions of their own, for example one that returns a tenant's logo from the request.

**Acceptance scenarios**

1. **Given** `brand/logo.svg` and `brand/icon.svg` in the project's static files, **When** a page
   is drawn, **Then** the brand components and the favicon links use them in place of the packaged
   ones.
2. **Given** `brand/icon_dark.svg` (or `brand/logo_dark.svg`) as well, **When** a page is drawn,
   **Then** the component draws both images and the one matching the applied theme's
   `color-scheme` shows.
3. **Given** `brand.logo_resolver` or `brand.icon_resolver` naming a function, **When**
   `{% logo_url %}` or `{% icon_url %}` runs, **Then** the function is called with
   `(request, height, theme)` and its URL is used.
4. **Given** a resolver path that cannot be imported, **When** the tag runs, **Then**
   `ImproperlyConfigured` names the setting. **Given** a resolver that raises or returns `None`,
   **Then** the tag returns `""` and the page still renders.
5. **Given** `brand.avatar_resolver` naming a function, **When** an avatar is drawn, **Then** the
   function is called with `(user, size)`; `None` draws the fallback.

### US-4 — A user switches the site's theme — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/840

A visitor changes the theme with the control in the header and finds their choice kept on every
page and every later visit, with no flash of another theme.

**Acceptance scenarios**

1. **Given** the default header, **When** the visitor presses the theme button, **Then** it steps
   from `default` to `dark` to automatic and back. On automatic the page follows the device's light
   or dark setting, and keeps following it while open.
2. **Given** a visitor who chose a theme, **When** they load another page, **Then** it is drawn in
   that theme from the first paint.
3. **Given** a stored theme the project no longer offers in `choices`, **When** the visitor loads a
   page, **Then** the default theme applies and the stored value is rewritten to it.
4. **Given** a project with only one reachable theme, **When** the page is drawn, **Then** the
   theme controller draws nothing.

### US-5 — A package author brings the package's classes into every project that installs it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/840

The author of a package built on django-mvp writes classes that no scan of the installed package
can see, such as a class joined together from an attribute. They name a Tailwind stylesheet on the
package's AppConfig, and a project that installs the package builds those classes with
`python manage.py mvp_tailwind build`.

**Acceptance scenarios**

1. **Given** an installed app whose AppConfig sets `tailwind_css` to a path relative to the app's
   directory, **When** the developer runs `mvp_tailwind`, **Then** the app and its file are listed
   and `_apps.css` beside the entry stylesheet imports the file.
2. **Given** several apps that name a stylesheet, **When** `_apps.css` is written, **Then** each is
   imported once, and the app listed first in `INSTALLED_APPS` is imported last, so its rules win a
   tie as its templates do.
3. **Given** an app that names a file that does not exist, **When** the developer runs
   `mvp_tailwind`, **Then** the command stops with an error that names the app.
4. **Given** `_apps.css` already holds what the installed apps call for, **When** the command runs
   again, **Then** the file is left untouched, so `watch` does not rebuild for nothing.
5. **Given** `build`, `build --minify` or `watch`, **When** the command has written `_apps.css`,
   **Then** it runs the Tailwind CLI on the entry stylesheet, minifying or watching as asked, and
   stops with an error when Tailwind fails or `npx` is missing.

## Behaviour

### Assets

| Asset | What it is |
|---|---|
| `mvp/static/css/django-mvp.css` (+ `.br`) | Prebuilt Tailwind v4 + DaisyUI 5 stylesheet: every DaisyUI component and theme, every class daisy-cotton and django-mvp-forms can write, the curated utility set (docs/utility-classes.md), the shell's responsive and rail rules. Built and minified by `mvp_tailwind build --minify` from `assets/tailwind.css` and the stylesheets of the demo's installed apps; committed |
| `mvp/static/js/django-mvp.js` | Committed bundle of Alpine.js, `@alpinejs/persist`, htmx and theme-change, plus the package's own Alpine components and scripts (breadcrumbs, dropdowns, header height, rail, theme cycle, theme colour and others). Exposes `window.Alpine` and `window.htmx`. Not configurable |
| `mvp_layout/layout.css`, `mvp_layout/layout.js` | django-mvp-layout's stylesheet (loaded first, so its layer sits below the package's) and script |
| `MVP_CONFIG["icon_stylesheet"]` | The icon set's stylesheet, default the Bootstrap Icons CDN URL; the only asset not shipped (docs/adr/0038-the-package-ships-no-icon-set.md) |

`mvp/base.html` blocks: `styles` holds the package stylesheet link; `head` holds the meta tags,
icons, stylesheets and scripts. A project adds its own Alpine plugins or htmx extensions by
extending `head` with `{{ block.super }}`, never by loading a second copy.

`AppConfig.tailwind_css`: the path of a Tailwind stylesheet relative to the app's directory. It
holds what the app adds to a project's build: an `@source` for its own templates and code
(`@source ".."` is the app's directory wherever it is installed), `@source inline(...)` for
classes it puts together at render time, and any CSS of its own. `MvpConfig` names `mvp/tailwind/index.css`, which
imports the preset `base.css`, `playground.css` and `utilities.css`, scans django-mvp and lists
daisy-cotton's classes. django-mvp-forms names its own.

`manage.py mvp_tailwind [apps|build|watch]`: `apps` (the default) lists the installed apps that
name a stylesheet and writes `_apps.css` beside the entry stylesheet. `build` then runs the
Tailwind CLI once and `watch` rebuilds on change; `--minify` minifies. `-i` names the entry
stylesheet and `-o` the built one, defaulting to `assets/tailwind.css` and `static/css/app.css`
or to the `input` and `output` keys of the `MVP_TAILWIND` setting. `_apps.css` imports each app's
stylesheet once, the first app in `INSTALLED_APPS` last, then scans daisy-cotton's installed
templates. It holds absolute paths on this machine, is rewritten only when its content changes
and belongs in `.gitignore`.

### Theme settings (`MVP_CONFIG["theme"]`)

| Key | Default | Meaning |
|---|---|---|
| `default` | `"light"` | Applied when the visitor has stored no choice |
| `dark` | `"dark"` | The other half of the toggle and of the theme-cycle button |
| `choices` | `[]` | Themes the controller offers, each a name or `(name, label)`; empty keeps the two-theme toggle. A label may be a lazy translation |

Applying a theme: an inline, blocking script at the top of `<head>` reads `localStorage.theme`,
checks it against `choices` when set, falls back to `default`, and sets `data-theme` on `<html>`.
A stored empty string is the automatic step: `dark` or `default` from `prefers-color-scheme`, and
`data-theme-mode="auto"`. A second inline script at the end of `<head>` sets `data-color-scheme`
(`dark`/`light`) from the applied theme's `color-scheme`, and again on every `data-theme` change;
`.hide-on-dark-theme` and `.hide-on-light-theme` key off it. Theme names are never validated.

Theme controls:

| Component | Behaviour |
|---|---|
| `<c-mvp.actions.theme-cycle>` | One button stepping `default` → `dark` → automatic. Ignores `choices`. In `layout.navbar.actions` by default |
| `<c-mvp.actions.theme-controller>` | A toggle between `default` and `dark`, or a dropdown of `choices` when set. Renders nothing when one theme is reachable. Props `size`, `valign`, `halign`, `compact` |

A theme is a block of CSS custom properties (the full list is in docs/theming.md, checked by a test
against an installed theme file). The package adds optional properties a theme may set:
`--root-bg` (page background, `base-200` by default), `--color-line`, `--color-primary-text`,
`--color-secondary-text`, `--color-accent-text`, `--font-sans`, `--font-serif`, `--font-mono` and
`--font-heading`. Each base colour keeps one meaning: `base-100` raised, `base-200` the page,
`base-300` sunk (docs/adr/0039-each-base-colour-has-one-meaning.md). The header paints from
`--root-bg` and the sidebar from `--color-base-300`. `layout.navbar.class` replaces the header's
`mvp-header-bg` class (FS-001), after which the header no longer follows the theme.

### Brand

| Setting (`MVP_CONFIG["brand"]`) | Default | Signature |
|---|---|---|
| `logo_resolver` | `"mvp.utils.logo_url"` | `(request, height, theme) -> str | None` |
| `icon_resolver` | `"mvp.utils.icon_url"` | `(request, height, theme) -> str | None` |
| `avatar_resolver` | `"mvp.utils.avatar_url"` | `(user, size) -> str | None` |

- Template tags (`{% load mvp %}`): `{% logo_url height theme="light" %}`,
  `{% icon_url height theme="light" %}`, `{% avatar_url user size %}`. `theme` is the literal
  `"light"` or `"dark"`, never a configured theme name. `height` is advisory.
- The default logo and icon resolvers return `brand/logo.svg` / `brand/icon.svg`, or the `_dark.svg`
  sibling for `"dark"` when it exists in static files. The default avatar resolver returns `None`.
- The logo and icon tags raise `ImproperlyConfigured` for an unimportable path and return `""` when
  the resolver raises or returns `None`. The avatar tag lets both propagate.
- Components: `<c-mvp.brand.icon>` and `<c-mvp.brand.logo>` (props `max-height`, `class`) draw one
  image, or a light and a dark image when the two URLs differ. `<c-mvp.brand.mark>` (FS-001) draws
  the icon with the site's name.
- `mvp/base.html` links two favicons from `{% icon_url "16px" "light" %}` and the dark variant
  scoped to `prefers-color-scheme: dark`.
- `MVP_CONFIG["site_name"]` names the application in the page title suffix and the brand mark;
  `None` takes the current site's name.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- DaisyUI 5 on Tailwind v4 replaced AdminLTE and Bootstrap because it is actively maintained,
  brings dozens of themes as plain CSS custom properties, and needs no SCSS pipeline; its
  component catalogue maps onto the package's Cotton components.
- The stylesheet and the script bundle are built by the package and committed, so a project needs
  no Node tooling and nothing is fetched at page load. The build is not byte-reproducible, so CI
  checks that it compiles and keeping the committed file current is the author's job.
- Every prebuilt DaisyUI theme ships, about 5 KB compressed for the set, rather than a curated
  subset (docs/adr/0010-every-prebuilt-theme-ships-in-the-package.md).
- The package ships no theme of its own: a palette is the project's branding
  (docs/adr/0016-branded-themes-belong-to-the-demo-site.md). Contrast is the theme author's
  concern (docs/adr/0017-colour-contrast-in-a-theme-is-the-projects-concern.md).
- Theme names are not validated: the package cannot see a theme a project defines in its own CSS,
  and an unmatched name falls through to the default harmlessly
  (docs/adr/0011-theme-names-are-not-validated.md).
- The packaged themes sit in `@layer base` and a project's plain theme file is unlayered, so the
  project's theme wins whatever the load order.
- The theme is applied by an inline blocking script so the page never paints in the wrong theme.
- A brand resolver receives the request so a multi-tenant site can return a logo per tenant; the
  logo and icon tags never break a page on a resolver error.
- The icon set is not shipped, so a project chooses where it comes from
  (docs/adr/0038-the-package-ships-no-icon-set.md).

## Out of scope

- Storing a signed-in user's theme on the server: the choice is per browser.
- The shell's regions and their settings: FS-001.
- Branded email: FS-021.

## Code

- `mvp/static/css/django-mvp.css`, `assets/tailwind.css`, `mvp/tailwind/index.css`, `mvp/tailwind/base.css`, `mvp/tailwind/playground.css`, `mvp/tailwind/utilities.css`
- `mvp/static/js/django-mvp.js`, `assets/js/index.js`, `assets/js/theme_cycle.js`, `assets/js/theme_switch.js`, `assets/js/theme_color.js`
- `mvp/management/commands/mvp_tailwind.py`, `mvp/apps.py` (`tailwind_css`)
- `mvp/templates/mvp/base.html` (theme scripts, asset links)
- `mvp/templates/cotton/mvp/actions/theme_cycle.html`, `theme_controller.html`
- `mvp/templates/cotton/mvp/brand/`, `mvp/templatetags/mvp.py` (`logo_url`, `icon_url`, `avatar_url`, `theme_choices`), `mvp/utils.py`
- `mvp/config.py` (`theme`, `brand`, `icon_stylesheet`, `site_name`), `mvp/checks.py` (`theme_choices_messages`)
- Docs: `docs/styling.md`, `docs/theming.md`, `docs/configuration.md`, `docs/utility-classes.md`, `docs/icons.md`
