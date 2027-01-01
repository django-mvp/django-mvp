---
name: django-mvp
description: >-
  Build a Django project on django-mvp: a settings-configurable application shell, a Cotton
  component library, Python-declared menus, icons by name, and enhanced class-based views
  (list search/ordering/pagination, CRUD, delete flows, inline formsets). Use when
  wiring django-mvp into a project, building pages, menus, views or forms with it, styling or
  theming it, or working out why the shell renders the way it does. Covers the current
  settings-driven DaisyUI 5 / Tailwind v4 design, not the removed AdminLTE/Bootstrap era.
---

# django-mvp

django-mvp provides an application shell configured from settings, a library of Cotton UI
components, class-based views that search, order, paginate and run CRUD, menus declared in
Python, and icons referenced by name. The stylesheet and the front-end runtime are
prebuilt and shipped with the package, so a project needs no Node build step.

This file is a map over the package's documentation. Each section below is a summary plus a
pointer; open the page for the topic you are working on rather than reading everything. Every
link is absolute, so the file works copied into a project on its own. The pages live at
`https://github.com/django-mvp/django-mvp/blob/main/docs/<name>.md`.

> **Version note.** The package migrated from AdminLTE 4 / Bootstrap 5 to DaisyUI 5 /
> Tailwind v4. If you see `settings.MVP`, `cotton_bs5`, an `adminlte` renderer, or a
> `<c-app>` composed by hand in a base template, that is the old API and it is gone. The shell is one
> `c-layout` that `mvp/base.html` draws, arranged by `layout.view`.

## Critical decisions

Get these right before writing anything. Each one is a mistake that looks like it worked.

| Concern | Correct | Wrong, removed, or a trap |
|---|---|---|
| Layout configuration | `settings.MVP_CONFIG` plus the `mvp.context_processors.mvp_config` processor | `settings.MVP`; layout attributes on a hand-built shell |
| Navbar widgets | `layout.navbar.end`: one list, drawn at every width. Nothing is hidden on a narrow window for you; a widget that should give way hides itself (`mvp-desktop-only` on its root) or is left off the list. Page-specific extras go in the `app.navbar.end` block | `layout.navbar.mobile.end` and `layout.navbar.desktop.end` — removed, and no longer read; the `app.header.widgets` block — renamed `app.navbar.end` |
| Component names | `<c-mvp.page.list>`, `<c-mvp.grid>`: the package's own components sit under `mvp/templates/cotton/mvp/`; `<c-icon>`, `<c-card>` and `<c-modal>` keep their bare names, since this package replaces daisy-cotton's of those names (ADR 0047), and the app shell's components are `<c-app.…>` (`<c-app.sidebar>`, `<c-app.header>`, `<c-app.navbar>`) under `mvp/templates/cotton/app/`. The sixteen basic components (`<c-button>`, `<c-alert>`, `<c-badge>`, `<c-menu>`, `<c-divider>`, `<c-link>`, the dock, daisy-cotton's own breadcrumbs, the mockups and `<c-avatar.group>`) are daisy-cotton's, not this package's | dropping the `mvp.` prefix from a component the package owns — the bare name resolves to nothing from this package; `<c-mvp.card>` and `<c-mvp.modal>` — removed with no alias, and a call renders nothing, with no error; `<c-mvp.app.…>` — the shell's old names, removed |
| Basic component attributes | look each attribute up in [daisy-cotton's documentation](https://github.com/django-mvp/daisy-cotton) or in the description at the top of its template; add `only` to a call when the page context may hold a variable named after one of its attributes ([`components.md`](https://github.com/django-mvp/django-mvp/blob/main/docs/components.md#isolating-a-call-with-only)), or switch on `COTTON_ISOLATE_BY_DEFAULT`, which the packaged pages support ([`components.md`](https://github.com/django-mvp/django-mvp/blob/main/docs/components.md#switching-on-cottons-context-isolation)) | guessing an attribute from another library; an unknown attribute is not an error, it is written onto the element as an HTML attribute |
| A row you add to the sidebar or to the user menu's slot | `<c-menu.item icon="…" href="…"><span>Label</span></c-menu.item>`, with the label in a `<span>` so the collapsed icon rail can hide it | passing `text` where the rail has to hide the label, which leaves the label showing beside the icon |
| Breadcrumbs | declare them on the view; the app header draws them from `page.breadcrumbs` with `<c-mvp.breadcrumbs>`, which folds what does not fit into a "…" menu. Start at the first level below home (the site icon links home), show the site's hierarchy and never the visitor's history, one fixed path for a page with several parents, end with the current page as text, every other step a real page, no maximum number of steps, short labels (Nielsen Norman Group, "Breadcrumbs: 11 Design Guidelines for Desktop and Mobile"; full list in [layout](https://github.com/django-mvp/django-mvp/blob/main/docs/layout.md#breadcrumbs)). Where the view is another package's, fill the `app.breadcrumbs` block with `<c-mvp.breadcrumbs.item>` steps | a `Home` step; adding a breadcrumb component to a page template, since the header already has one |
| A plain content page | extend `mvp/base.html`, fill `{% block content %}` | re-composing the shell yourself |
| A page behind an MVP view | override the `page.*` blocks | overriding `content`, which the packaged page template has already filled |
| The sidebar footer | override `templates/cotton/app/sidebar/footer.html` | `MVP_CONFIG["layout"]["sidebar"]["footer"]` — no longer read |
| Icons | an `EASY_ICONS` default renderer, the `mvp.utils.BS5_ICONS` pack, your own names on top | assuming a name you have not registered resolves — an unknown name raises unless `EASY_ICONS_FAIL_SILENTLY` |
| Menu renderers | `sidebar` → `SidebarRenderer` | `adminlte` → `AdminLTERenderer` |
| CRUD link visibility | `show_<action>_action` | `has_<action>_permission` — renamed in 0.16, and a view that still sets one raises `ImproperlyConfigured` |
| Authorising a CRUD action | a permission mixin on the target view | the `show_*` flags, which only draw the link |
| Form rendering | crispy-forms with the `daisyui` pack from django-mvp-forms, on every install | a `form_renderer` attribute — no such setting exists |
| Table pages | django-mvp-tables, `MVPTableView` from `mvp_tables.views` | `mvp.integrations` — removed; the table page moved to that package |
| List search and sort | `SearchFilter` and `SortFilter` from `mvp.filters` on the view's filterset | `search_fields`, `order_by` or django-filter's `FilterView` on the view — each raises `ImproperlyConfigured` |
| Menu classes | `AppMenu`, `MenuGroup`, `MenuCollapse` from `mvp.menus` | — |

## Where to look

| Open | When you are |
|---|---|
| [`docs/getting-started.md`](https://github.com/django-mvp/django-mvp/blob/main/docs/getting-started.md) | Installing the package: apps, context processors, form settings, error handlers, first page |
| [`docs/configuration.md`](https://github.com/django-mvp/django-mvp/blob/main/docs/configuration.md) | Setting anything in `MVP_CONFIG` — view names, brand resolvers, theme, sidebar, navbar |
| [`docs/layout.md`](https://github.com/django-mvp/django-mvp/blob/main/docs/layout.md) | Changing the shell: which block wraps what, full-height pages, a side panel beside a page's content, and the page title: its layouts, replacing one of its parts, a title layout of your own ([`Page title`](https://github.com/django-mvp/django-mvp/blob/main/docs/layout.md#page-title)) |
| [`docs/navigation.md`](https://github.com/django-mvp/django-mvp/blob/main/docs/navigation.md) | Declaring the sidebar menu, adding a dock of your own, choosing renderers, or asking why an item is not highlighted |
| [`docs/icons.md`](https://github.com/django-mvp/django-mvp/blob/main/docs/icons.md) | Registering icon names, changing icon set, or an icon is not drawing |
| [`docs/views.md`](https://github.com/django-mvp/django-mvp/blob/main/docs/views.md) | Building template, home, list, detail, create, update or delete views — attributes, hooks, context keys |
| [`docs/formsets.md`](https://github.com/django-mvp/django-mvp/blob/main/docs/formsets.md) | A parent record and its related rows, or a formset with no parent |
| [`docs/developer/sheets.md`](https://github.com/django-mvp/django-mvp/blob/main/docs/developer/sheets.md) | Putting a menu, a short form or a few steps in a sheet: its trigger, views, heights, grab bar and the `mvp-sheet-open` event |
| [`docs/developer/list-rows.md`](https://github.com/django-mvp/django-mvp/blob/main/docs/developer/list-rows.md) | Giving a list row its actions once, as a menu with a mouse and a sheet on a touch screen, with a swipe on touch: the action and row components, the main action, an action that leaves, `mvpRows.off` and `on` |
| [`docs/components.md`](https://github.com/django-mvp/django-mvp/blob/main/docs/components.md) | Choosing a component or checking an attribute — the full catalogue |
| [`docs/styling.md`](https://github.com/django-mvp/django-mvp/blob/main/docs/styling.md) | Writing CSS classes, the two build tiers, or the shell's class hooks |
| [`docs/theming.md`](https://github.com/django-mvp/django-mvp/blob/main/docs/theming.md) | Picking a theme or writing one from scratch |
| [`docs/utility-classes.md`](https://github.com/django-mvp/django-mvp/blob/main/docs/utility-classes.md) | Checking whether a Tailwind class ships in the prebuilt stylesheet |
| [`docs/integrations.md`](https://github.com/django-mvp/django-mvp/blob/main/docs/integrations.md) | Using django-filter or htmx, or finding where table pages went |
| [`docs/mounted-apps.md`](https://github.com/django-mvp/django-mvp/blob/main/docs/mounted-apps.md) | Running a package inside another django-mvp project: declaring a mounted app, mounting it, the host's menu entry, or asking why the sidebar swapped |
| [`docs/account-center.md`](https://github.com/django-mvp/django-mvp/blob/main/docs/account-center.md) | Mounting the account area or contributing a page to it |
| [`docs/troubleshooting.md`](https://github.com/django-mvp/django-mvp/blob/main/docs/troubleshooting.md) | Something renders wrong, silently does nothing, or raises |

## Quickstart

Enough to boot. Every step has a page behind it.

**1. Settings.** This is the short, complete list; [`getting-started.md`](https://github.com/django-mvp/django-mvp/blob/main/docs/getting-started.md)
is the one full list and explains each line. Your own apps go above `mvp` so your templates win.

```python
# settings.py
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "your_app",
    "django_cotton",
    "easy_icons",
    "flex_menu",
    "object_preferences",  # installed with django-mvp; stores each person's preferences
    "mvp",
    "daisy_cotton",     # installed with django-mvp; keep it below "mvp"
    "mvp_layout",       # installed with django-mvp; keep it below "daisy_cotton"
    "crispy_forms",
    "mvp_forms",
    "django_filters",   # a list page's search, sort and filters
]

# Set before the first migrate: changing the user model afterwards is a hard migration.
AUTH_USER_MODEL = "accounts.User"
LOGIN_URL = "account_login"

MIDDLEWARE = [
    # ...
    "django.middleware.locale.LocaleMiddleware",      # between sessions and common
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "mvp.middleware.PreferencesMiddleware",   # below authentication; applies each person's timezone and language
    # ...
]

# accounts/models.py: the user model carries each person's preferences
#   from mvp.models import PreferencesMixin
#   class User(PreferencesMixin, AbstractUser): ...
# (or an object_preferences.fields.PreferencesField under another name)

TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",   # required by the shell
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
        "mvp.context_processors.mvp_config",            # required by the shell
    ]},
}]

CRISPY_TEMPLATE_PACK = "daisyui"
CRISPY_ALLOWED_TEMPLATE_PACKS = ["daisyui"]

FLEX_MENUS = {"renderers": {
    "sidebar": "mvp.renderers.SidebarRenderer",
    "local": "mvp.renderers.LocalNavigationRenderer",
}}

EASY_ICONS = {"default": {
    "renderer": "easy_icons.renderers.ProviderRenderer",
    "config": {"tag": "i"},
    "packs": ["mvp.utils.BS5_ICONS"],
    "icons": {"dashboard, overview": "bi bi-speedometer2"},  # comma keys are aliases
}}

MVP_CONFIG = {"site_name": "Acme Portal"}   # the sites framework is the option for several sites
```

```python
# urls.py
urlpatterns = [
    path("", include("mvp.urls")),                     # log-in button, Account Center
    path("i18n/", include("django.conf.urls.i18n")),   # the header's language control
    # ...
]
```

`python manage.py check` reports a missing app, context processor or setting from this list.

**2. Layout.** `MVP_CONFIG` is deep-merged over the package defaults, so set only what you
change. Resolution order everywhere is component attribute, then `MVP_CONFIG`, then the
package default.

```python
# settings.py
MVP_CONFIG = {
    "layout": {
        "sidebar": {"breakpoint": "lg", "collapse": "icons", "title": "Acme"},
        "navbar": {"end": ["mvp.actions.theme-controller", "mvp.actions.login"]},
    },
    "theme": {"default": "dracula", "choices": ["light", "dark", "dracula"]},
}
```

**3. A menu.** Declared in Python, in an app's `menus.py`. Pass `extra_context` as a
keyword argument.

```python
# your_app/menus.py
from flex_menu import MenuItem
from mvp.menus import AppMenu, MenuGroup

AppMenu.extend([
    MenuItem(name="dashboard", view_name="dashboard",
             extra_context={"label": "Dashboard", "icon": "overview"}),
    MenuGroup(name="admin", extra_context={"label": "Administration"}, children=[
        MenuItem(name="users", view_name="user-list",
                 extra_context={"label": "Users", "icon": "people"}),
    ]),
])
```

**4. A page.** Extend the base template and fill the content block. The sidebar, header,
main region and footer are assembled for you.

```html
<!-- your_app/templates/dashboard.html -->
{% extends "mvp/base.html" %}
{% block content %}
  <c-mvp.container>
    <c-mvp.section title="Dashboard" icon="overview">
      <c-mvp.grid md="2" xl="4">
        <c-card>
          <c-card.header title="Orders" />
          <c-card.body>150 new</c-card.body>
        </c-card>
      </c-mvp.grid>
    </c-mvp.section>
  </c-mvp.container>
{% endblock content %}
```

**5. A list page.** The view supplies pagination, an empty state and the page chrome, and
takes its search, sort and filters from one django-filter filterset. Sort options are
three-tuples of a public key, a label, and the ORM columns. The query-string value is matched
against the public key, never passed to the ORM.

```python
# your_app/views.py
import django_filters

from mvp.filters import SearchFilter, SortFilter
from mvp.views import MVPListView


class ProductFilter(django_filters.FilterSet):
    q = SearchFilter(fields=["name", "description"])
    o = SortFilter(
        options=[("name_asc", "Name (A-Z)", ["name", "pk"]), ("newest", "Newest first", ["-created", "-pk"])]
    )

    class Meta:
        model = Product
        fields = ["status"]


class ProductListView(MVPListView):
    model = Product
    filterset_class = ProductFilter
    grid = {"md": 2, "xl": 3}
```

**6. Error pages.** Django reads these only from the module named by `ROOT_URLCONF`.

```python
# urls.py
handler400 = "mvp.views.bad_request"
handler403 = "mvp.views.permission_denied"
handler404 = "mvp.views.not_found"
handler500 = "mvp.views.server_error"
```

## Rules that are easy to get wrong

- **The `show_<action>_action` flags draw links, nothing more.** The update and delete views
  never see them. Real authorisation goes on those views, through `LoginRequiredMixin`,
  `PermissionRequiredMixin`, `UserPassesTestMixin`, or an object-level permission library.
- **A shown action with no registered route raises `NoReverseMatch`.** The link is not
  quietly dropped.
- **Menu items highlight on exact URL equality with the request path.** A detail page does
  not light up its list item.
- **`{% block content %}` is already consumed** on any page rendered by an MVP view. Override
  the `page.*` blocks instead.
- **Not every Tailwind class ships.** Shadow utilities, physical inline-axis utilities
  (`pl-`, `mr-`, `text-left`), arbitrary values, and classes assembled at render time from
  values outside the shipped safelist are absent from the prebuilt stylesheet and fail
  silently. Use the logical forms (`ps-`, `me-`, `text-start`). Assembly itself is fine
  where the values are safelisted. `<c-mvp.grid md="2" xl="4">` builds `md:grid-cols-2` at
  render time and works, because the grid column counts are on the shipped safelist.
- **htmx, Alpine and the theme switcher are already bundled.** Do not add a CDN tag for any
  of them.
- **A form view built on a plain, non-model `Form` raises `ImproperlyConfigured`.** The page
  machinery resolves the model's metadata. Use a `ModelForm`, or set the model on the view.
- **Component attributes are the supported customisation surface.** Beyond them, override the
  component's template at the same path in your own project (`templates/cotton/mvp/…`
  for a prefixed component) rather than reaching for utility classes.
