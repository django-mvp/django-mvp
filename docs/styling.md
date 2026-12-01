# Styling, Tailwind & Extending the CSS

django-mvp is styled with **Tailwind CSS v4** and **DaisyUI 5**. The package
ships a prebuilt stylesheet, so most projects need **no build tooling at all**.
Projects that write their own Tailwind classes rebuild the CSS themselves with
one generated file.

## Which tier am I?

| You... | Tier |
| --- | --- |
| Use the packaged components and configure them via attributes and `MVP_CONFIG` | **Tier 1 — no build** |
| Write your own templates with your own Tailwind utility classes | **Tier 2 — own build** |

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
`mvp_tailwind` imports.

### Repainting the sidebar

`<c-app.sidebar bg="...">` passes the same value to the sidebar's header and
footer, so one attribute repaints the whole rail and its two strips keep
matching it. No CSS is involved, and nothing needs targeting from a stylesheet.

That gives the sidebar one background for every theme. To give it a colour that
changes with the theme, leave `bg` alone and set the colour in the theme; see
[Coloring the header, the dock and the sidebar](theming.md#coloring-the-header-the-dock-and-the-sidebar).

Changing anything else about the header or the footer means overriding that
template in your project, which is the extension point everywhere else in the
package too.

### Following the shell from your own markup

The shell's state is on its markup, so your CSS and script can follow it without a store of
their own: `data-mvpl-state` (`open` or `closed`) and `data-mvpl-mode` (`docked` or `overlay`)
on each sidebar, and the `mvpl:change` event on `#mvp-app`. See
[Following the shell's state](layout.md#following-the-shells-state). A full-page
`<c-mvp.page fill>` is described under [Full-page content](layout.md#full-page-content).

## Column behaviour classes

A django-tables2 column says how it competes for width and treats its text
the same way it says anything else about itself: by naming one or more of
these classes in its `attrs`, not by writing raw CSS.

```python
import django_tables2 as tables


class ProductTable(tables.Table):
    name = tables.Column(attrs={"td": {"class": "mvp-col-grow"}})
    sku = tables.Column(attrs={"td": {"class": "mvp-col-shrink"}})
    description = tables.Column(
        attrs={"td": {"class": "mvp-col-wrap mvp-col-max-md"}}
    )
```

| Class | Effect |
| --- | --- |
| `mvp-col-grow` | Claims whatever width is left over once every other column has taken the width it needs. |
| `mvp-col-shrink` | Takes no more width than the column's own content needs, so a short code or date column never stretches to match a longer neighbour. |
| `mvp-col-wrap` | Lets a cell's text wrap onto more than one line instead of stretching the column to fit it on one. |
| `mvp-col-nowrap` | Keeps a cell's text on a single line rather than wrapping the row taller. On paper the cell wraps anyway, so that the column [stays on the sheet](layout.md#printing). |
| `mvp-col-max-xs` | Stops a column at a `8rem` maximum width once its text is allowed to wrap. |
| `mvp-col-max-sm` | Stops a column at a `12rem` maximum width once its text is allowed to wrap. |
| `mvp-col-max-md` | Stops a column at a `16rem` maximum width once its text is allowed to wrap. |
| `mvp-col-max-lg` | Stops a column at a `24rem` maximum width once its text is allowed to wrap. |
| `mvp-col-max-xl` | Stops a column at a `32rem` maximum width once its text is allowed to wrap. |

Maximum width comes from this fixed set of named classes rather than a
number the table author supplies — nothing here is generated at runtime, so
every class a table can use already exists in the built stylesheet.

Grow and shrink are opposites, and naming both on the same column is a
contradiction the stylesheet does not resolve for you: the later declaration
in the merged class list wins, which is an accident of ordering rather than
a decision either name is allowed to rely on. Choose one.

### Put the width classes on the heading too

A table lays out with `table-layout: auto`, which negotiates each column's
width across every cell in it — heading included. A heading longer than
anything in the body will therefore win the argument, and `mvp-col-shrink`
or `mvp-col-max-md` on the `td` alone comes out looking like it did nothing.
Where a column's heading is the long part, name the class on both:

```python
sku = tables.Column(
    attrs={"td": {"class": "mvp-col-shrink"}, "th": {"class": "mvp-col-shrink"}}
)
```

The wrap classes are the exception, and deliberately: headings wrap whatever
the project-wide default says, so that a column is never widened by its own
title. Only cell text is held to one line, because cell text is
arbitrary-length and keeping one row per record is what makes a long table
scannable. Name `mvp-col-nowrap` on the `th` yourself if a particular
heading must stay on one line.

### The project-wide wrap default

Whether a column wraps at all when it names neither `mvp-col-wrap` nor
`mvp-col-nowrap` itself is a project setting, not a per-column guess:

```python
MVP_CONFIG = {
    "table": {
        "wrap": True,  # every column wraps unless it says mvp-col-nowrap
    },
}
```

The shipped default is `False` — a column stays on one line unless it or the
project says otherwise. Resolution order is the column's own class first,
then this setting, then the package default.

Which columns are row headers, and how a column with no heading behaves, are
in [Integrations](integrations.md#django-tables2) with the rest of the table's
markup. `table-pin-cols` is safelisted in the preset, so it survives both
tiers. `table-pin-rows` needs no safelist, because the packaged table
template writes it.

## Tier 2: build your own stylesheet

Your build must scan your templates, django-mvp's packaged templates and the
templates of the packages that draw components for it, such as daisy-cotton.
django-mvp generates the Tailwind entry file for you:

```bash
# 1. Install build tooling (once)
npm install -D tailwindcss @tailwindcss/cli daisyui@^5.7

# 2. Generate the entry file (re-run after upgrading django-mvp or daisy-cotton)
python manage.py mvp_tailwind > assets/tailwind.css

# 3. Build
npx @tailwindcss/cli -i assets/tailwind.css -o static/css/app.css --minify
```

The generated paths are absolute and specific to the machine that generated
them, pointing into the installed package inside your environment. Re-run
the command after upgrading django-mvp or daisy-cotton, after rebuilding a
virtualenv, and in any new environment. A stale path silently stops the
packaged templates from being scanned, and components lose their classes with
no error.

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

The generated entry file:

- imports Tailwind with `source(none)` and lists sources explicitly, so builds
  are deterministic;
- imports the **django-mvp preset** (`mvp/tailwind/base.css` inside the
  installed package) — the sidebar-state variants (`is-drawer-open:`,
  `is-drawer-close:`, which style a layout sidebar and its contents by whether
  it is open or a rail), the classes daisy-cotton's components build at render time (a
  button's size, for example), and the icon-rail CSS;
- adds a `@source` for django-mvp's packaged templates (absolute path resolved
  from your environment);
- adds a `@source` for the installed django-mvp-forms package, which draws
  every form and writes its classes in its templates and template tags;
- adds a `@source` for daisy-cotton's templates directory, after the form
  pack's, so every class its components write in their templates is
  generated. The prebuilt stylesheet does not scan these templates. It styles
  the same classes through its own build;
- adds `@source "./templates"` as a starting point for your own code — add one
  line per directory that contains Tailwind classes.

Prefer wiring it yourself? `python manage.py mvp_tailwind --paths` prints the
four package paths and nothing else, one per line: the preset CSS, django-mvp's
templates directory, the django-mvp-forms package and daisy-cotton's templates
directory, in that order.

### Why this is necessary

Tailwind generates only the classes it finds in scanned source files. The
prebuilt stylesheet was scanned against django-mvp's templates — your
templates weren't there. Rebuilding with every `@source` line closes the gap.

### What the generated entry doesn't restore

The entry file `mvp_tailwind` writes is not a superset of the packaged
build. It carries the sidebar-state variants, the component-attribute
safelist and the icon-rail CSS, and it registers every daisyUI theme
(`themes: all`) — but it omits the Tailwind typography plugin, the blanket
`@source` scan of daisyUI's own component and utility files, and the
curated utility pack documented in [Utility Classes](utility-classes.md).
Your own templates are scanned now, so anything you write yourself is
emitted, physical utilities and arbitrary values included — but a class
that worked in Tier 1 only because it was safelisted, not because your
templates used it, stops working. Moving to Tier 2 to gain one class can
quietly take away others you already had.

To keep them, add these lines to the generated entry, after the
`@plugin "daisyui"` block. `@source` paths resolve relative to the entry
file, not the project root:

```css
/* assets/tailwind.css — restore what Tier 1 gave you */
@plugin "@tailwindcss/typography";                          /* prose */
@source "../node_modules/daisyui/components/**/*.js";       /* every component */
@source "../node_modules/daisyui/utilities/**/*.js";
@source "../yourapp/tables.py";                              /* classes named in Python */
```

A path at the wrong depth matches nothing and reports nothing —
`./node_modules/...` from `assets/tailwind.css` looks inside `assets/` and
quietly finds no files. For the utility pack itself, either copy the
`@source inline(...)` block from the package's own `assets/tailwind.css`,
or do nothing: Tailwind now emits whatever your own templates use.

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
`MVP_CONFIG["theme"]`, and use `<c-mvp.actions.theme-controller />` (included in the
default navbar config) to let visitors switch between them.

See [Theming](theming.md) for why the palette is yours rather than ours, what that
means for contrast, the full variable reference, why the theme plugin computes
nothing, why your own theme wins regardless of load order, and a worked example of
writing one from scratch.

## For django-mvp developers

- Source of truth: `assets/tailwind.css` (entry) + `mvp/tailwind/base.css`
  (shared preset, shipped in the wheel).
- `assets/tailwind.css` scans `node_modules/daisyui/{components,utilities}`
  (installed via `npm ci`) as content, not just `../mvp`, so that every
  daisyUI class is forced into the build regardless of what mvp's own
  templates use. Removing those two `@source` lines silently shrinks Tier 1
  back down to the components mvp itself renders.
- `assets/tailwind.css` does not scan the templates of daisy-cotton or
  django-mvp-forms, or django-mvp-forms' Python. A plain Tailwind utility
  either package writes is listed there in an `@source inline()` entry. That
  includes the classes django-mvp-forms builds in Python, such as the colour of
  a chosen pill, chip or card, listed for every colour. `tests/test_components/`
  holds a coverage test for each package, which fails and names the class when
  a new release writes one the committed stylesheet has no selector for. Add
  the class to the list and rebuild.
- Build: `invoke build-stylesheet` (runs `npm run build:css:prod` and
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
