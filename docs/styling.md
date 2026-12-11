# Styling, Tailwind & Extending the CSS

django-mvp is styled with **Tailwind CSS v4** and **DaisyUI 5**. The package
ships a prebuilt stylesheet, so most projects need **no build tooling at all**.
Projects that write their own Tailwind classes, or install a package built on
django-mvp that the prebuilt stylesheet does not cover, build the CSS
themselves with `python manage.py mvp_tailwind build`.

## Which tier am I?

| You... | Tier |
| --- | --- |
| Use the packaged components and configure them via attributes and `MVP_CONFIG` | **Tier 1 — no build** |
| Write your own templates with your own Tailwind utility classes, or install a package built on django-mvp beyond daisy-cotton and django-mvp-forms | **Tier 2 — own build** |

## Tier 1: no build step

The packaged stylesheet (`mvp/static/css/django-mvp.css`) contains the
**complete daisyUI 5 component set** — every component, not just the ones
django-mvp's own templates happen to use — plus every daisyUI theme and the
sidebar breakpoint/rail classes. It is loaded automatically by `mvp/base.html`.

It also styles every class that [daisy-cotton](https://pypi.org/project/daisy-cotton/)'s
components can render, including each breakpoint form of the classes they
build from an attribute such as `horizontal="md"`. A project that uses
daisy-cotton's components with this stylesheet needs no build step for them.
The stylesheet is built with daisyUI 5.7.0, the first version that has every
daisyUI class daisy-cotton writes. Classes you pass in yourself, with `class=`,
are outside this and follow the rules below.

The same holds for forms. The stylesheet styles every class the templates of
[django-mvp-forms](https://pypi.org/project/django-mvp-forms/) write, so a form
drawn with it needs no build step either.

The contract that makes this work: **customize through component attributes and
template overrides that reuse packaged components — not raw utility classes**.
A template override that only composes existing components (`<c-card>`,
`<c-button variant="primary">`, a raw `<div class="chat chat-start">`, ...)
needs no CSS rebuild. The stylesheet also carries a curated set of common
Tailwind utility classes — layout, spacing, sizing, typography, colour and
state — so `class="grid grid-cols-3"` works in Tier 1 too. See [Utility
Classes](utility-classes.md) for the full list. The moment you reach for a
utility class outside that list, or an arbitrary value like `w-[37px]`, you're
in Tier 2: those were never scanned from django-mvp's own templates and don't
exist in the prebuilt stylesheet.

Theme changes (colors, radius, borders) do **not** require Tier 2. See
[Theming](#theming) below.

### Headings

A plain `<h1>` to `<h6>` is sized without any classes. The stylesheet gives each
level a size and weight:

| Element | Size | Weight |
| --- | --- | --- |
| `<h1>` | `text-3xl` | bold |
| `<h2>` | `text-2xl` | semibold |
| `<h3>` | `text-xl` | semibold |
| `<h4>` | `text-lg` | semibold |
| `<h5>`, `<h6>` | `text-base` | semibold |

`<h1>` is the size `<c-mvp.page.title>` renders in its default and inline layouts, so a
heading you write in a page matches the page's own title. The sizes are in `rem`, so they scale with the root
font size.

The scale sits in Tailwind's base layer, which every utility class outranks. To
size one heading differently, put the class on it: `<h2 class="text-lg">`.
DaisyUI components that size their own headings, such as `card-title`, keep
their size. Long-form copy inside `.prose` keeps the typography plugin's sizes.

A Tier 2 build gets the same scale, because it comes from the preset that
django-mvp's stylesheet imports.

### Repainting the sidebar

`<c-app.sidebar bg="...">` passes the same value to the sidebar's header and
footer, so one attribute repaints the whole rail and its two strips keep
matching it. No CSS is involved, and nothing needs targeting from a stylesheet.

That gives the sidebar one background for every theme. To give it a colour that
changes with the theme, leave `bg` alone and set the colour in the theme; see
[Coloring the header and the sidebar](theming.md#coloring-the-header-and-the-sidebar).

Changing anything else about the header or the footer means overriding that
template in your project, which is the extension point everywhere else in the
package too.

### Following the shell from your own markup

The shell's state is on its markup, so your CSS and script can follow it without a store of
their own: `data-mvpl-state` (`open` or `closed`) and `data-mvpl-mode` (`docked` or `overlay`)
on each sidebar, and the `mvpl:change` event on `#mvp-app`. See
[Following the shell's state](layout.md#following-the-shells-state). A full-page
`<c-mvp.page fill>` is described under [Full-page content](layout.md#full-page-content).

## Tier 2: build your own stylesheet

Your build must scan your templates, django-mvp's packaged templates and the
templates and code of every package built on django-mvp that you install. Each
installed app that has classes to add names a Tailwind stylesheet on its
AppConfig, and `mvp_tailwind` imports every one of them into your build, so
nothing is listed by hand:

```bash
# 1. Install build tooling (once)
npm install -D tailwindcss @tailwindcss/cli daisyui@^5.7

# 2. Build
python manage.py mvp_tailwind build
```

The command reads your entry stylesheet, `assets/tailwind.css` unless you name
another with `-i`, writes `_apps.css` beside it and runs the Tailwind CLI,
writing `static/css/app.css` unless you name another with `-o`. Your entry
stylesheet is yours to write:

```css
/* assets/tailwind.css */
@import "tailwindcss" source(none);
@plugin "daisyui" {
  themes: all;
}
@plugin "@tailwindcss/typography";

@import "./_apps.css";

/* Your own templates. Paths are relative to this file. */
@source "../templates";
```

`python manage.py mvp_tailwind` on its own lists the installed apps that name a
stylesheet and writes `_apps.css`, without building. `build --minify` minifies
the output, and `watch` rebuilds on every change. To keep the paths out of
every command, set them once:

```python
MVP_TAILWIND = {"input": "assets/tailwind.css", "output": "static/css/app.css"}
```

`_apps.css` holds absolute paths into the installed packages in your
environment, so it is written again whenever the installed apps or their
locations change, left untouched when nothing has, and belongs in
`.gitignore`. Run the build again after upgrading a package, after rebuilding a
virtualenv, and in any new environment.

Your build needs daisyUI 5.7 or later. Some classes that daisy-cotton's
components write, such as `menu-paged`, do not exist in earlier versions.

Then load your stylesheet instead of the packaged one by overriding the
`styles` block of `mvp/base.html` and calling `{{ block.super }}` first to
keep it, or dropping `{{ block.super }}` to replace it outright:

```django
{% extends "mvp/base.html" %}
{% load static %}
{% block styles %}
  <link rel="stylesheet" href="{% static 'css/app.css' %}" />
{% endblock styles %}
```

The `styles` block contains only the packaged stylesheet's `<link>`, which
is what makes it safe to override on its own. Overriding `head` instead
takes the charset, viewport and title tags, both favicon links, the
icon stylesheet's link, and the JavaScript bundle's `<script>` tag
down with it — the page renders unstyled, with no icons and no
interactivity, unless you copy the packaged block's contents forward.

`_apps.css`:

- imports the stylesheet of each installed app that names one, once each. The
  app listed first in `INSTALLED_APPS` is imported last, so its rules win a
  tie, as its templates do;
- includes django-mvp's, which imports the **django-mvp preset**: the
  sidebar-state variants (`is-drawer-open:`, `is-drawer-close:`, which style a
  layout sidebar and its contents by whether it is open or a rail), the
  playground styles, the curated utility pack of [Utility
  Classes](utility-classes.md) and the icon-rail CSS. It scans django-mvp's
  templates and Python, and lists the classes daisy-cotton's components build
  at render time (a button's size, for example);
- includes django-mvp-forms', which scans the installed package, so every
  class its form pack writes is generated;
- scans daisy-cotton's installed templates, so every class its components
  write in their templates is generated.

A command that finds an app naming a file that is not there stops and names
the app, so a mistyped path never drops an app's styles without a word.

### Naming a stylesheet in a package built on django-mvp

A package that writes classes a scan of its installed files cannot see, such as
a class joined together from an attribute, names a Tailwind stylesheet on its
AppConfig, relative to the app's directory:

```python
class TablesConfig(AppConfig):
    name = "mvp_tables"
    tailwind_css = "tailwind/index.css"
```

```css
/* mvp_tables/tailwind/index.css */
@source "..";
@source inline("btn-{primary,secondary}");
```

Tailwind reads an `@source` path from the file that holds it, so `@source ".."`
is the package's own directory wherever it is installed. List classes there and
add CSS of its own if it needs some. Packages never import one another's
stylesheet, because importing the same file twice copies its rules twice: the
command imports each installed app's once.

### Why this is necessary

Tailwind generates only the classes it finds in scanned source files. The
prebuilt stylesheet was scanned against django-mvp's templates, daisy-cotton's
and django-mvp-forms' — your templates and your other packages weren't there.
Building with every installed app's stylesheet closes the gap.

### What your build doesn't restore

The build above carries the sidebar-state variants, the component-attribute
safelist, the icon-rail CSS and the curated utility pack, and your entry
registers every daisyUI theme (`themes: all`). It omits the blanket `@source`
scan of daisyUI's own component and utility files that the prebuilt stylesheet
adds, so a daisyUI component class that no template of yours or of an installed
package writes is not emitted. To keep every component, add these lines to your
entry. `@source` paths resolve relative to the entry file, not the project
root:

```css
/* assets/tailwind.css — every daisyUI component */
@source "../node_modules/daisyui/components/**/*.js";
@source "../node_modules/daisyui/utilities/**/*.js";
@source "../yourapp/tables.py";                              /* classes named in Python */
```

A path at the wrong depth matches nothing and reports nothing —
`./node_modules/...` from `assets/tailwind.css` looks inside `assets/` and
quietly finds no files.

## Bundled JavaScript

`mvp/static/js/django-mvp.js` is a committed bundle of four libraries:
Alpine.js, the `@alpinejs/persist` plugin, htmx and theme-change. `mvp/base.html`
loads it from your own static files with `<script defer>`, so nothing is
fetched from a third party at page load. Two globals are exposed:
`window.Alpine` and `window.htmx`.

Packaged behaviour that depends on them:

| Feature | Needs |
| --- | --- |
| Sidebar collapse state, remembered across page loads | Alpine + `persist` |
| Dismissible alerts and messages, with optional auto-dismiss | Alpine |
| Sticky header picking up a shadow once the page scrolls | Alpine |
| Formset add/remove rows | Alpine (`mvp/static/js/formset.js` reaches for the global, and is loaded through the `head` portal: see [Formsets](formsets.md#the-add-and-remove-script)) |
| Theme toggle and theme dropdown | theme-change |
| Browser toolbar colour following the theme, on an [installable app](installable-app.md) | the bundle's own script |
| `hx-boost` sidebar navigation, when enabled | htmx |

The bundle is not configurable — the packaged components are written
against these versions, so a project can't swap or drop one without
breaking packaged markup. Add your own Alpine plugins or htmx extensions
from your own base template, by extending `{% block head %}` with
`{{ block.super }}`, rather than replacing the bundle. And because htmx and
Alpine are already loaded, don't add a CDN script tag for either — a second
copy double-binds every `hx-*` attribute and fires each request twice.

## Theming

Themes are pure CSS custom properties, so they apply with no build step in either
tier. The package ships no theme of its own: with nothing configured, pages render
in daisyUI's `light` and the packaged toggle switches to `dark`. Set the applied
theme, its dark partner and the switcher's offered set through
`MVP_CONFIG["theme"]`, and use `<c-mvp.actions.theme-cycle />` (included in the default navbar config)
to let visitors switch between them.

See [Theming](theming.md) for why the palette is yours rather than ours, what that
means for contrast, the full variable reference, why the theme plugin computes
nothing, why your own theme wins regardless of load order, and a worked example of
writing one from scratch.

## For django-mvp developers

- Source of truth: `assets/tailwind.css` (entry) and `mvp/tailwind/index.css`
  (django-mvp's own stylesheet, named by `MvpConfig.tailwind_css`, shipped in
  the wheel), which imports the preset `base.css`, `playground.css` and
  `utilities.css`.
- `assets/tailwind.css` scans `node_modules/daisyui/{components,utilities}`
  (installed via `npm ci`) as content, not just django-mvp's own files, so that
  every daisyUI class is forced into the build regardless of what mvp's own
  templates use. Removing those two `@source` lines silently shrinks Tier 1
  back down to the components mvp itself renders.
- The prebuilt stylesheet is built the way a project's is: `mvp_tailwind build`
  imports the stylesheet of each app installed by the demo, django-mvp's and
  django-mvp-forms', and scans daisy-cotton's installed templates. A plain
  Tailwind utility that daisy-cotton writes in an annotation rather than a
  class is listed in `mvp/tailwind/index.css` in an `@source inline()` entry,
  and `tests/test_components/test_daisy_cotton_coverage.py` fails and names the
  class when a new release writes one the committed stylesheet has no selector
  for. Add the class to the list and rebuild. django-mvp-forms lists its own.
- Build: `invoke build-stylesheet` (runs `npm run build:css:prod`, which is
  `mvp_tailwind build --minify` on the demo's installed apps, and
  brotli-compresses the output). Both artifacts are committed.
- CI: `.github/workflows/stylesheet.yml` rebuilds the CSS on every PR and
  fails if it no longer compiles. It cannot check the committed
  `django-mvp.css` against that rebuild, because the Tailwind and daisyUI
  build is not byte-reproducible — an identical toolchain gives different
  bytes on consecutive runs. Keeping the committed artifact current is
  therefore the author's job, not the pipeline's. Never hand-edit the built
  files: rebuild them.
- The rail-mode CSS in the preset is intentionally **unlayered** so it beats
  DaisyUI's `@layer` rules; don't move it into `@layer components`.
