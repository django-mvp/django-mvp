# django-mvp

[![Tests](https://github.com/django-mvp/django-mvp/actions/workflows/tests.yml/badge.svg)](https://github.com/django-mvp/django-mvp/actions/workflows/tests.yml)
[![Build](https://github.com/django-mvp/django-mvp/actions/workflows/build.yml/badge.svg)](https://github.com/django-mvp/django-mvp/actions/workflows/build.yml)
[![Publish](https://github.com/django-mvp/django-mvp/actions/workflows/publish.yml/badge.svg)](https://github.com/django-mvp/django-mvp/actions/workflows/publish.yml)
[![Coverage](https://codecov.io/gh/django-mvp/django-mvp/branch/main/graph/badge.svg)](https://codecov.io/gh/django-mvp/django-mvp)
[![PyPI](https://img.shields.io/pypi/v/django-mvp)](https://pypi.org/project/django-mvp/)
[![Development status](https://img.shields.io/pypi/status/django-mvp)](https://pypi.org/project/django-mvp/)
[![Python](https://img.shields.io/pypi/pyversions/django-mvp)](https://pypi.org/project/django-mvp/)
[![Django](https://img.shields.io/pypi/djversions/django-mvp)](https://pypi.org/project/django-mvp/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![Licence](https://img.shields.io/github/license/django-mvp/django-mvp)](https://github.com/django-mvp/django-mvp/blob/main/LICENSE)

A configurable application layout, Cotton components and enhanced class-based views for Django projects.

**Get your Django project to a minimum viable product — fast.** django-mvp gives you a
polished, settings-configurable application layout (DaisyUI 5 + Tailwind CSS v4), a
library of reusable [django-cotton](https://github.com/wrabit/django-cotton) UI
components, and enhanced class-based views with search, ordering and pagination out of
the box. **Things should just work.**

> **Note:** django-mvp is in active development (0.x). Import paths and component APIs
> may change between minor versions — see the [CHANGELOG](https://github.com/django-mvp/django-mvp/blob/main/CHANGELOG.md).

## Contents

- [What you get](#what-you-get)
- [Scope & philosophy](#scope--philosophy)
- [Quick start](#quick-start)
- [Configure the layout from settings](#configure-the-layout-from-settings)
- [Views in one line each](#views-in-one-line-each)
- [Menus in Python](#menus-in-python)
- [Table pages](#table-pages)
- [Styling & Theming](#styling--theming)
- [Related packages](#related-packages)
- [Documentation](#documentation)
- [Requirements](#requirements)
- [Contributing](#contributing)
- [License](#license)
- [Acknowledgments](#acknowledgments)

## What you get

- **A complete app shell** — sidebar, navbar, content area and footer
  navigation, rendered around every page and configured from Django settings
  (pydata-sphinx-theme style): sidebar collapse breakpoint, offcanvas, icon-rail or
  no collapse, and navbar widgets are all `MVP_CONFIG` keys.
- **A Cotton component library** — cards, grids, menu entries, dropdowns, pagination,
  hero sections, reorderable lists and more, with small consistent attribute APIs. The basic components, such
  as the button, the alert and the menu, come from
  [daisy-cotton](https://github.com/django-mvp/daisy-cotton), which is installed with it. Need more control?
  Override the component's template in your project — that's the intended extension
  path, not a bigger API.
- **Sheets** — a dialog that rises from the foot of a phone's screen, with a grab bar to
  drag it taller or shorter, and is centred on a wider one. It holds a menu, a short
  form or a few steps, and its trigger is a real link where scripts do not run.
- **List rows with actions** — write a row's actions once and they are offered by swipe
  on a touch screen and from a menu: a dropdown with a mouse, a sheet on a touch screen.
  A long swipe runs the row's main action, and a keyboard reaches every action through
  the menu.
- **Views that do the boring parts** — list pages with admin-style search, whitelisted
  ordering and pagination; form pages rendered with crispy-forms; delete
  flows with related-object summaries and type-to-confirm; styled error pages.
- **One site search** — a navbar field and dialog, opened with Ctrl K, that searches
  every kind of result a project registers (its models, its pages, a package's
  content) and shows one group per kind. Each kind decides what a visitor may see.
- **Menus in Python** — sidebar navigation via
  [django-flex-menus](https://github.com/django-mvp/django-flex-menus), with active
  states, icons and badges handled for you.
- **Icons by name** — every icon resolves through
  [django-easy-icons](https://github.com/django-mvp/django-easy-icons); swap the
  icon set from settings without touching templates.
- **Installable as an app** — one setting and one URL include give the browser a manifest,
  icons and a service worker, so visitors can add the site to their home screen.
- **Branded HTML email** — one base template and a few pieces give an email your site's logo,
  theme colours, dark scheme and phone-width layout, and a project's own template overrides
  another package's email.
- **No build tooling required** — a prebuilt stylesheet ships with the package and covers
  django-mvp, daisy-cotton and django-mvp-forms. A project that installs any other package
  built on django-mvp, or writes its own Tailwind classes, runs `python manage.py
  mvp_tailwind build`.

## Scope & philosophy

django-mvp is an application UI framework for the Django apps you write yourself. It gives you
the application chrome, a library of components, and views that carry a model through to a
working set of pages, so that reaching a minimum viable product doesn't start with building a
UI layer.

It also fills in where Django stops. Django ships the backend machinery for formsets and leaves
you with nothing to render or drive them with, so this package renders them for you, with the
same look, validation and error placement every other page gets. Closing that kind of gap is
squarely the point of it.

Use it for admin dashboards, data-management tools, research portals, internal apps and SaaS
back-offices: anywhere you want a production-looking, data-centric Django application without
writing the front end first.

**What it deliberately is not:**

- **An admin theme.** It doesn't touch `django.contrib.admin`. django-unfold and django-daisy
  serve that audience well.
- **A component engine.** [django-cotton](https://github.com/wrabit/django-cotton) provides the
  syntax; this package provides components built with it.
- **A project scaffold.** You install it as a dependency and upgrade it, rather than generating
  a starter project you then own outright.
- **An authentication system.** It provides the [Account Center](https://github.com/django-mvp/django-mvp/blob/main/docs/account-center.md), the
  area itself, and development-only sign-in and sign-out pages so a guarded page is reachable
  while you build. Full account management — sign-up, password and multi-factor flows, and
  production-ready sign-in and sign-out — still lives in
  [django-mvp-accounts](https://github.com/django-mvp/django-mvp-accounts), which builds
  on these components.
- **A JavaScript application.** Pages are server-rendered, with Alpine and htmx where
  interaction calls for it. No build step, no single-page frontend.
- **An API layer.** Django REST Framework and django-ninja already cover that ground.
- **Real-time infrastructure.** Websockets and Channels are out of scope.

**Principles, in the order they settle a close call:**

1. **Things should just work.** Sensible defaults, minimum ceremony, MVP first.
2. **Configuration before customization.** Views are configured declaratively, much as Django's
   admin classes are. When the packaged look isn't right, override the Cotton component and
   honour its attributes. Past that, bring your own CSS.
3. **Basic components, not a component framework.** Small attribute APIs and limited variation.
   A component earns its place here by being useful more than once, and a specialized one
   belongs in a package of its own. Cotton finds components in any installed app, so a
   component pack needs no registration.
4. **Integrate, don't reimplement.** Django's third-party ecosystem already covers a great deal
   of this ground, but most of those packages still leave you to adapt their output into your
   own templates before it looks like part of your application. Rather than rewriting
   well-established packages, django-mvp puts a consistent UI around them wherever it can.

Where the package is headed is a separate question, answered in [GOALS.md](https://github.com/django-mvp/django-mvp/blob/main/GOALS.md).

## Quick start

```bash
pip install django-mvp
```

This is the short, complete list. [Getting Started](https://github.com/django-mvp/django-mvp/blob/main/docs/getting-started.md)
explains each line and is the one place that lists everything.

```python
# settings.py
INSTALLED_APPS = [
    ...
    "your_app",         # your apps above "mvp", see below
    "django_cotton",
    "easy_icons",
    "flex_menu",
    "object_preferences",  # stores each person's preferences, installed with django-mvp
    "mvp",
    "daisy_cotton",     # installed with django-mvp, listed below "mvp"
    "mvp_layout",       # installed with django-mvp, listed below "daisy_cotton"
    "crispy_forms",
    "mvp_forms",        # the daisyUI template pack forms are drawn with
    "django_filters",   # a list page's search, sort and filters
]

AUTH_USER_MODEL = "accounts.User"   # set before the first migrate, see below

MIDDLEWARE = [
    ...
    "django.middleware.locale.LocaleMiddleware",   # between sessions and common
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "mvp.middleware.PreferencesMiddleware",   # applies each person's timezone and language
    ...
]

TEMPLATES = [{
    ...
    "OPTIONS": {"context_processors": [
        ...
        "django.template.context_processors.request",
        "mvp.context_processors.mvp_config",
    ]},
}]

EASY_ICONS = {
    "default": {
        "renderer": "easy_icons.renderers.ProviderRenderer",
        "config": {"tag": "i"},
        "packs": ["mvp.utils.BS5_ICONS"],   # icons used by mvp's own components
    },
}

FLEX_MENUS = {
    "renderers": {
        "sidebar": "mvp.renderers.SidebarRenderer",
        "local": "mvp.renderers.LocalNavigationRenderer",
    },
}

CRISPY_ALLOWED_TEMPLATE_PACKS = ["daisyui"]
CRISPY_TEMPLATE_PACK = "daisyui"

LOGIN_URL = "account_login"

MVP_CONFIG = {"site_name": "Acme Portal"}
```

```python
# urls.py
from django.urls import include, path

urlpatterns = [
    path("", include("mvp.urls")),                     # log-in button, Account Center
    path("i18n/", include("django.conf.urls.i18n")),   # the header's language control
    ...
]
```

Order matters here. Django's template loader walks `INSTALLED_APPS` top to bottom and
takes the first copy of a name it finds, so **list your own apps above `mvp`** to
override any template django-mvp ships. This is the same rule projects already use to
override the Django admin's templates. Keep `daisy_cotton` below `mvp` for the same
reason: both ship an `icon` component, and the one in `mvp` must be found first.

`python manage.py check` reports a missing app, context processor or setting from this list
and names the line to add.

django-mvp stores each person's preferences, such as their timezone and language, on your
user model. Add the mixin, point `AUTH_USER_MODEL` at the model, then run
`python manage.py makemigrations`. **Do this before the first `migrate`**: switching a
project that already has migrations to another user model is a hard Django migration
([Django's guide](https://docs.djangoproject.com/en/stable/topics/auth/customizing/#changing-to-a-custom-user-model-mid-project)).

```python
# accounts/models.py
from django.contrib.auth.models import AbstractUser
from mvp.models import PreferencesMixin


class User(PreferencesMixin, AbstractUser):
    pass
```

A user model that already has an attribute called `preferences` can carry an
`object_preferences.fields.PreferencesField` under another name instead.

```html
{# templates/dashboard.html #}
{% extends "mvp/base.html" %}

{% block content %}
  <c-mvp.container>
    <c-mvp.section title="Dashboard" icon="home">
      <c-mvp.grid md="2" xl="4">
        <c-card>
          <c-card.header title="Orders" />
          <c-card.body>150 new</c-card.body>
        </c-card>
        <c-card>
          <c-card.header title="Revenue" />
          <c-card.body>$12,400</c-card.body>
        </c-card>
      </c-mvp.grid>
    </c-mvp.section>
  </c-mvp.container>
{% endblock %}
```

Full walkthrough: [Getting Started](https://github.com/django-mvp/django-mvp/blob/main/docs/getting-started.md).

## Configure the layout from settings

```python
MVP_CONFIG = {
    "layout": {
        "sidebar": {
            "breakpoint": "lg",       # sm|md|lg|xl|2xl — when the sidebar is persistent
            "collapse": "offcanvas",  # "offcanvas" (slide away), "icons" (icon rail) or "none" (always open)
        },
        "navbar": {
            # Cotton component names, rendered at the right end of the navbar
            "end": ["mvp.actions.theme-controller", "mvp.actions.language-switcher"],
        },
    },
}
```

Details: [Layout](https://github.com/django-mvp/django-mvp/blob/main/docs/layout.md).

## Views in one line each

```python
import django_filters

from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin

from mvp.filters import SearchFilter, SortFilter
from mvp.views import MVPListView, MVPCreateView, MVPUpdateView, MVPDeleteView


class ProductFilter(django_filters.FilterSet):
    q = SearchFilter(fields=["name", "description"])      # ?q= multi-word search
    o = SortFilter(options=[("name", "Name (A-Z)", ["name", "pk"])])  # ?o= whitelisted

    class Meta:
        model = Product
        fields = ["status"]


class ProductListView(MVPListView):
    model = Product
    filterset_class = ProductFilter                      # search, sort and filters


class ProductCreateView(LoginRequiredMixin, MVPCreateView):
    model = Product
    fields = ["name", "category", "price"]               # crispy-detected rendering


class ProductUpdateView(LoginRequiredMixin, MVPUpdateView):
    model = Product
    fields = ["name", "category", "price"]


class ProductDeleteView(PermissionRequiredMixin, MVPDeleteView):
    model = Product
    permission_required = "shop.delete_product"
```

The create, update and delete views have no access control of their own, like Django's
generic views: a page built without a mixin accepts changes from anyone, signed in or not.
Put `LoginRequiredMixin` or `PermissionRequiredMixin` first, as above. See
[Who can reach these pages](https://github.com/django-mvp/django-mvp/blob/main/docs/views.md#who-can-reach-these-pages).

Details: [Views](https://github.com/django-mvp/django-mvp/blob/main/docs/views.md).

A page can also get a Configure panel, where a reader changes the view's settings and watches the page redraw. The panel and its Configure button are drawn by `<c-mvp.playground>` and `<c-mvp.playground.trigger>`, and the settings forms and the mixin that applies them are in `mvp.playground`: see [Playgrounds](https://github.com/django-mvp/django-mvp/blob/main/docs/developer/playground.md).

## Menus in Python

```python
# myapp/menus.py
from flex_menu import MenuItem
from mvp.menus import AppMenu

AppMenu.extend([
    MenuItem(name="dashboard", view_name="dashboard",
             extra_context={"label": "Dashboard", "icon": "home"}),
])
```

Details: [Navigation](https://github.com/django-mvp/django-mvp/blob/main/docs/navigation.md).

## Table pages

Table pages built on django-tables2 come from a separate package,
[django-mvp-tables](https://github.com/django-mvp/django-mvp-tables), which builds on this one:

```python
from mvp_tables.views import MVPTableView
```

Details: [Integrations](https://github.com/django-mvp/django-mvp/blob/main/docs/integrations.md).

## Styling & Theming

Django MVP is styled with **Tailwind CSS v4 + DaisyUI 5** and ships a prebuilt
stylesheet with the **complete DaisyUI component set** and every DaisyUI theme.
Most projects need **no build tooling** at all.

Set `MVP_CONFIG["theme"]["default"]` to any DaisyUI theme name (`dracula`,
`synthwave`, ...) and it applies with no build step and nothing fetched from
outside your project. Offer a choice of themes to visitors through
`MVP_CONFIG["theme"]["choices"]`, or write your own theme as a plain CSS file.
See [docs/theming.md](https://github.com/django-mvp/django-mvp/blob/main/docs/theming.md)
for the full variable reference and a worked example.

If your own templates use their own Tailwind utility classes, or you install
another package built on django-mvp, build your own stylesheet. The command
imports the Tailwind stylesheet of every installed app that names one:

```bash
npm install -D tailwindcss@^4.3 @tailwindcss/cli@^4.3 @tailwindcss/typography@^0.5 daisyui@^5.7
python manage.py mvp_tailwind build
```

See [docs/styling.md](https://github.com/django-mvp/django-mvp/blob/main/docs/styling.md) for the full guide (two-tier model,
theming, and the packaged Tailwind preset).

## Related packages

django-mvp keeps its own scope small, and specialised features live in packages of their own. Each
is published on PyPI and maintained alongside django-mvp.

### Installed with django-mvp

These come in as dependencies, so you already have them.

- **[daisy-cotton](https://github.com/django-mvp/daisy-cotton)**: one Cotton component for each
  base daisyUI component, such as the button, the input, the card and the alert. django-mvp's
  basic components come from here.
- **[django-mvp-layout](https://github.com/django-mvp/django-mvp-layout)**: arranges a header,
  two sidebars, a page and a footer from a nine-letter layout code. The sidebars open, close,
  shrink to an icon rail, become drawers on a narrow screen and remember their state.
- **[django-mvp-forms](https://github.com/django-mvp/django-mvp-forms)**: a daisyUI template
  pack for django-crispy-forms, so fields, layout objects and formsets are drawn in the same
  style as the rest of the application.
- **[django-flex-menus](https://github.com/django-mvp/django-flex-menus)**: menus declared once
  in Python, with visibility rules on any part of the tree, and drawn by name in whatever shape
  a template asks for.
- **[django-easy-icons](https://github.com/django-mvp/django-easy-icons)**: one call turns an
  icon name into markup, whether the icon comes from an SVG file, a font library or a sprite
  sheet.
- **[django-object-preferences](https://github.com/django-mvp/django-object-preferences)**:
  settings that belong to one record, such as a person's theme or language or how a project's
  pages behave, declared with an ordinary Django form and stored on the record itself.

### Add-ons for django-mvp projects

Install the ones your project needs. Each is built on django-mvp and fits into its application
shell.

- **[django-mvp-accounts](https://github.com/django-mvp/django-mvp-accounts)**: sign-up,
  sign-in, account management and API access, built on django-allauth.
- **[django-mvp-community](https://github.com/django-mvp/django-mvp-community)**:
  notifications and their preferences, email, activity feeds and badges, built on established
  Django packages where one exists.
- **[django-mvp-compliance](https://github.com/django-mvp/django-mvp-compliance)**: privacy
  policies, terms and cookie notices written and published from the database, with a record of
  who accepted which version and when.
- **[django-mvp-payments](https://github.com/django-mvp/django-mvp-payments)**: pricing,
  checkout and subscription pages as Cotton components, one namespace per payment provider,
  with Stripe supported.
- **[django-mvp-tables](https://github.com/django-mvp/django-mvp-tables)**: django-tables2
  table pages with a toolbar, a filter panel, a sticky heading row and a pager, drawn in
  django-mvp's theme.
- **[django-mvp-charts](https://github.com/django-mvp/django-mvp-charts)**: build a chart in
  Python with pyecharts and place it on a page with one Cotton component.
- **[django-mvp-sphinx](https://github.com/django-mvp/django-mvp-sphinx)**: serves a project's
  Sphinx documentation inside its own application, with the table of contents as the sidebar.

### For any Django project

These work with or without django-mvp.

- **[daisy-cotton-ext](https://github.com/django-mvp/daisy-cotton-ext)**: extended components
  and page blocks for django-cotton and daisyUI, built on daisy-cotton.
- **[django-page-tours](https://github.com/django-mvp/django-page-tours)**: guided tours of a
  page, with the steps declared in Python next to the view and shown with Driver.js. A visitor
  sees each tour once, and again when its version changes.

### Building your own

- **[django-mvp-cookiecutter](https://github.com/django-mvp/django-mvp-cookiecutter)**: a
  cookiecutter template for a package that extends django-mvp. The package it generates
  installs, passes its tests and runs in a browser first time, with CI, a release workflow,
  linting, coverage and a documentation structure already in place.

## Documentation

Start at [docs/index.md](https://github.com/django-mvp/django-mvp/blob/main/docs/index.md):
Getting Started · Configuration · Layout · Components · Navigation · Icons · Views · Formsets · Playgrounds ·
Styling · Integrations · Troubleshooting. Keeping a page current is a condition of merging the
change it describes, so it will not point you at an API that has moved.

### Building with an AI coding assistant

[`skills/django-mvp/SKILL.md`](https://github.com/django-mvp/django-mvp/blob/main/skills/django-mvp/SKILL.md)
is a short map written for coding agents: the decisions to get right first, a quickstart, and a
routing table naming the `docs/` page that answers each kind of question. The documentation it
routes into is the same documentation a person reads, which is what keeps the two from
disagreeing.

[django-mvp-skills](https://github.com/django-mvp/django-mvp-skills) installs it into a project,
with the skills of the other django-mvp packages the project uses, in the folders Claude Code,
Codex and GitHub Copilot read, and `copier update` keeps them current:

```bash
copier copy gh:django-mvp/django-mvp-skills .
copier update -a .copier-answers.django-mvp-skills.yml
```

## Requirements

- Python 3.12+
- Django 5.2+ (currently supported Django releases, tested on 5.2, 6.0 and 6.1)
- django-cotton, daisy-cotton, django-mvp-layout, django-mvp-forms, django-flex-menus,
  django-easy-icons and django-object-preferences (installed automatically)

## Contributing

Read [CONTRIBUTING.md](https://github.com/django-mvp/django-mvp/blob/main/CONTRIBUTING.md) before
you write code: it says which changes are accepted, which need an approved issue first, what a
pull request carries and how to set up. Every change follows the
[testing](https://github.com/django-mvp/django-mvp/blob/main/docs/contributing/standards/testing.md),
[code documentation](https://github.com/django-mvp/django-mvp/blob/main/docs/contributing/standards/code-documentation.md) and
[Django](https://github.com/django-mvp/django-mvp/blob/main/docs/contributing/standards/django.md) standards.

## Changelog

See [CHANGELOG.md](https://github.com/django-mvp/django-mvp/blob/main/CHANGELOG.md).

## License

MIT License — see [LICENSE](https://github.com/django-mvp/django-mvp/blob/main/LICENSE).

## Acknowledgments

Built with [django-cotton](https://github.com/wrabit/django-cotton) by @wrabit,
[DaisyUI](https://daisyui.com/), [Tailwind CSS](https://tailwindcss.com/),
[Alpine.js](https://alpinejs.dev/), [htmx](https://htmx.org/) and
[Bootstrap Icons](https://icons.getbootstrap.com/).
