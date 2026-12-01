# Getting Started

## Installation

```bash
pip install django-mvp
```

Add the required apps to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    ...
    "your_app",        # your own apps, above "mvp"
    "django.contrib.sites",
    "django_cotton",   # Cotton template components
    "easy_icons",      # Icon system
    "flex_menu",       # Menu system
    "object_preferences",  # Stores each person's preferences, installed with django-mvp
    "mvp",             # django-mvp
    "daisy_cotton",    # basic components, installed with django-mvp, listed below "mvp"
    "mvp_layout",      # the layout the card, dialog and sheet are stacked with, installed with django-mvp
    "crispy_forms",    # Form rendering
    "mvp_forms",       # daisyUI template pack for crispy forms
    ...
]
```

### Why the order matters

Django's app template loader walks `INSTALLED_APPS` top to bottom and uses the first
copy of a template name it finds. **Your own apps go above `mvp`.** An app listed
earlier wins, so this is what lets you replace any template django-mvp ships, from
`base.html` down to a single Cotton component, by putting a file of the same name in
your own app. It is the same rule projects already use to override the Django admin's
templates. The same goes for `mvp_forms`: an app listed above it can replace any one
of the templates a form is drawn with.

`daisy_cotton` goes directly below `mvp`. daisy-cotton is installed with django-mvp and
its components, the button, the alert and the rest of the
[basic components](components.md#basic-components-from-daisy-cotton), are found through
that line. Both packages ship one component under the same name, `icon`. The first app
listed wins, so `mvp` must come first: every daisy-cotton component that draws an icon
then gets the one that looks icons up by name.

When the line is missing or misplaced, Django tells you at start-up: `mvp.E002` is an
error for a missing `daisy_cotton`, and `mvp.W001` is a warning for one listed above
`mvp`. `object_preferences` can go anywhere in the list; `mvp.E004` is an error when it is
missing. See [Troubleshooting](troubleshooting.md#start-up-checks).

Templates in a directory listed under `TEMPLATES` `DIRS` sidestep the question entirely:
that loader runs before any app is consulted, whatever the order.

Add the context processor so layout configuration reaches every template:

```python
TEMPLATES = [
    {
        ...
        "OPTIONS": {
            "context_processors": [
                ...
                "mvp.context_processors.mvp_config",
            ],
        },
    },
]
```

Without `django.template.context_processors.request`, menu rendering raises `KeyError:
'request'` — the sidebar and dock read `request` from the template context directly.
Without `mvp.context_processors.mvp_config`, every settings-driven option resolves to
nothing: no theme applied on first paint, no sidebar breakpoint, empty navbar widget
lists.

## Your user model

django-mvp stores each person's preferences, such as their timezone and language, on your
user model, in a field provided by django-object-preferences. Add the mixin to your user
model:

```python
# accounts/models.py
from django.contrib.auth.models import AbstractUser

from mvp.models import PreferencesMixin


class User(PreferencesMixin, AbstractUser):
    pass
```

Then run `python manage.py makemigrations`. The migration adds one column to your user
table and nothing else.

If your user model already has an attribute called `preferences`, add the field under
another name instead. django-mvp finds it whatever it is called:

```python
from django.contrib.auth.models import AbstractUser
from object_preferences.fields import PreferencesField


class User(AbstractUser):
    options = PreferencesField()
```

Django's own `auth.User` cannot carry the field, so a project that has not set
`AUTH_USER_MODEL` needs a custom user model first. A user model with no field stops
start-up with an `ImproperlyConfigured` error that names the mixin.

## Sites and the site name

The shell prints `request.site.name` in the page `<title>` and the navbar. That
attribute is set by `CurrentSiteMiddleware`, not by `django.contrib.sites` alone, so add
the middleware and the site ID too:

```python
MIDDLEWARE = [
    "django.contrib.sites.middleware.CurrentSiteMiddleware",
    # ... the rest of your middleware
]

SITE_ID = 1
```

Skip either piece and nothing raises — the site name in the title and navbar just
renders empty.

Add the preferences middleware too, below `AuthenticationMiddleware`, so that each
person's choices apply to their requests:

```python
MIDDLEWARE = [
    # ...
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "mvp.middleware.PreferencesMiddleware",
    # ... the rest of your middleware
]
```

Without it nothing fails and the choices have no effect. `mvp.W006` is a warning for a
middleware that is missing or listed above `AuthenticationMiddleware`.

## Configure icons

django-mvp resolves icon names through
[django-easy-icons](https://github.com/SamuelJennings/django-easy-icons). The package
ships a Bootstrap Icons pack (`mvp.utils.BS5_ICONS`) covering every icon its own
components use — include it and add your own names on top:

```python
EASY_ICONS = {
    "default": {
        "renderer": "easy_icons.renderers.ProviderRenderer",
        "config": {"tag": "i"},
        "packs": ["mvp.utils.BS5_ICONS"],
        "icons": {
            # your app's icons
            "dashboard": "bi bi-speedometer2",
            "invoices": "bi bi-receipt",
        },
    },
}
```

`EASY_ICONS` needs a `default` renderer entry — leave the setting unset and the first
icon on the page raises `ImproperlyConfigured`.

The bundled pack registers common icons under several synonyms — `add`, `plus` and
`create` all resolve to the same glyph, as do `delete`/`remove`/`trash`,
`person`/`user`/`account`, `settings`/`gear`/`cog`, and more — so callers can reach for
whichever name reads best. You can do the same in your own `"icons"` block by declaring
comma-separated keys (whitespace is ignored):

```python
"icons": {
    "dashboard, home, overview": "bi bi-speedometer2",
}
```

`mvp/base.html` loads the Bootstrap Icons webfont from a CDN by default. Set
[`icon_stylesheet`](icons.md#where-the-icons-come-from) to host it yourself or to use
another provider.

## Configure menu renderers

The sidebar and mobile dock render menus through
[django-flex-menus](https://github.com/SamuelJennings/django-flex-menus) — register
django-mvp's renderers in settings:

```python
FLEX_MENUS = {
    "renderers": {
        "sidebar": "mvp.renderers.SidebarRenderer",
        "dock": "mvp.renderers.MobileFooterNavRenderer",
        "local": "mvp.renderers.LocalNavigationRenderer",
    },
}
```

None of these keys is checked at startup — `manage.py check` passes without them, and a page
fails only when it tries to render a menu through an unregistered renderer name. The `"local"`
renderer draws a page's [local navigation](navigation.md#local-navigation), so a project whose
pages never set `local_menu` can leave it out.

## Configure form rendering

django-mvp's form pages render through
[django-crispy-forms](https://github.com/django-crispy-forms/django-crispy-forms) with
the `daisyui` template pack from
[django-mvp-forms](https://github.com/django-mvp/django-mvp-forms). Add both settings:

```python
CRISPY_ALLOWED_TEMPLATE_PACKS = ["daisyui"]
CRISPY_TEMPLATE_PACK = "daisyui"
```

Both are needed. django-crispy-forms has no default pack, and it refuses one that is
not in the allowed list.

Installing the two distributions is necessary but not sufficient on its own: Django
resolves `{% load %}` tag libraries only from apps registered in `INSTALLED_APPS`, so
without the `crispy_forms` entry above, `{% load crispy_forms_tags %}` still raises
`TemplateSyntaxError`, and without `mvp_forms` the pack's templates are not found.

## Your first page

Templates extend `mvp/base.html`, which renders the full app shell (sidebar, navbar,
content area, footer, mobile dock):

```html
{% extends "mvp/base.html" %}

{% block content %}
  <c-mvp.container>
    <h1>Hello!</h1>
  </c-mvp.container>
{% endblock %}
```

Fill `block content`. Don't recompose the shell's `<c-layout>` in your own template. The sidebar,
header, main region, footer and dock are assembled by the shell, and hand-composing them
means every layout setting stops reaching the page.

The packaged page templates — `page_view.html` and the list, detail, form, delete and
table pages that build on it — extend the unqualified `base.html` instead. That name is
yours to own: write your own `base.html` and every packaged page renders through it.
Write none and django-mvp's default takes over, forwarding to `mvp/base.html` and
defining nothing of its own. Either way the pages render, which also means a reusable
app can extend `page_view.html` without requiring a template from the project
installing it.

For a complete page with title, breadcrumbs and consistent structure, use an MVP view
instead of a bare `TemplateView` — see [Views](views.md):

```python
from mvp.views import MVPTemplateView


class DashboardView(MVPTemplateView):
    template_name = "dashboard.html"
    page_title = "Dashboard"
```

### Give the page a breadcrumb trail

An MVP view draws the trail in the header from its `breadcrumbs` list. Start the trail at the
first level below home, because the site icon already links there:

```python
class AboutView(MVPTemplateView):
    template_name = "about.html"
    breadcrumbs = [{"text": "Company", "href": "/company/"}, {"text": "About"}]
```

The header folds a trail that does not fit into a "…" menu, so any depth works. See
[Breadcrumbs](layout.md#breadcrumbs) for the layouts and the `icon` option. A good trail follows
these guidelines:

| | Guideline |
|---|---|
| 1 | **Start at the first level below home.** The header's site icon already links home, and one Home link is enough. Don't put a `Home` step in the trail. |
| 2 | **Show where the page sits in the site's hierarchy**, never the visitor's history. |
| 3 | **A page with several parents shows one fixed path**, the same for every visitor. |
| 4 | **End with the current page, as text, not a link.** The component does this for a step with no `href`. |
| 5 | **Every other step is a real page** a visitor can go to. A category that only groups items in a menu has no page, so it has no step. |
| 6 | **Skip breadcrumbs on a site only one or two levels deep**, or one read in a fixed order. |
| 7 | **Breadcrumbs add to the sidebar and menus**, never replace them. |
| 8 | **There is no maximum number of steps.** The trail folds whatever doesn't fit into the "…" menu, keeping the parent and the current page. (Fixed-count libraries default to 8, per MUI and Atlassian. The trail doesn't need one.) |
| 9 | **Keep labels short.** Use the page's own short name. Long labels are cut short on narrow screens. |

Source: Nielsen Norman Group, ["Breadcrumbs: 11 Design Guidelines for Desktop and Mobile"](https://www.nngroup.com/articles/breadcrumbs/), except 8's fixed-count note, which is from the MUI and Atlassian breadcrumb documentation.

## Add menu items

Create `menus.py` in your app and register it in `AppConfig.ready()` — the sidebar
renders the `AppMenu` automatically. See [Navigation](navigation.md).

```python
# myapp/menus.py
from flex_menu import MenuItem
from mvp.menus import AppMenu

AppMenu.extend([
    MenuItem(name="dashboard", view_name="dashboard",
             extra_context={"label": "Dashboard", "icon": "dashboard"}),
])
```

## Configure the layout

Layout behavior is controlled from settings — no template edits required:

```python
MVP_CONFIG = {
    "layout": {
        "sidebar": {"breakpoint": "lg", "collapse": "offcanvas"},
        "navbar": {"end": ["mvp.actions.theme-controller"]},
    },
}
```

See [Layout](layout.md) for every option.

## Error pages

Wire django-mvp's styled error handlers in your root `urls.py` — Django reads
`handler400`, `handler403`, `handler404` and `handler500` only from the module named by
`ROOT_URLCONF`, so setting them in an included app's `urls.py` has no effect:

```python
handler400 = "mvp.views.bad_request"
handler403 = "mvp.views.permission_denied"
handler404 = "mvp.views.not_found"
handler500 = "mvp.views.server_error"
```

Each handler renders an unqualified template name (`400.html`, `403.html`, `404.html`,
`500.html`). The packaged copies extend `mvp/error_base.html`, which replaces the entire
shell — an error page has no sidebar, navbar or dock. Restyle one by putting a template
of the same name in an app listed above `mvp` and extending the same base:

```html
<!-- your_app/templates/404.html -->
{% extends "mvp/error_base.html" %}
{% block error_code %}404{% endblock %}
{% block heading %}Nothing here.{% endblock %}
{% block description %}That page has moved or never existed.{% endblock %}
```

| Block | Default | Notes |
| --- | --- | --- |
| `title` | `"Error"` in the base, per-code in each page | Rendered inside the shared `<title>`. |
| `error_code` | empty | The large numeral. |
| `heading` | empty | The `<h1>`. |
| `description` | empty | Body text under the heading. |
| `actions` | a "Return to site" button to `/` | Use `{{ block.super }}` to keep it and add your own. |

The 500 page adds a `mailto:` support button whenever `settings.DEFAULT_FROM_EMAIL` is
truthy. Django's own global default for that setting is `webmaster@localhost`, so an
unconfigured project ships a 500 page inviting visitors to mail `webmaster@localhost` —
set it to a real address, or to `""` to drop the button. If you override the 500
template, keep it free of database queries: the handler runs while the request that
crashed is already broken.

With `DEBUG = True`, Django serves its own 404 and 500 pages instead of the ones above;
`handler403` still runs in debug, so a `PermissionDenied` always shows the styled 403.

## Verify

```bash
python manage.py check
```

Then load a page and confirm:

- The shell renders: sidebar, header, content area, footer.
- The `<title>` and navbar show your site's name.
- Sidebar items appear, each links to a resolving URL, and the current one is highlighted.
- Every icon draws a glyph, not an empty box.
- A page with a form renders styled fields rather than raising `TemplateSyntaxError`.
- With `DEBUG = False`, an unknown URL returns the styled 404 rather than Django's own.
