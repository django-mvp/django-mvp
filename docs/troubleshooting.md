# Troubleshooting

Symptom first, then the likely cause and the fix. Each row points at the page that
explains the setting or component in full.

## Menus and navigation

| Symptom | Cause | Fix |
| --- | --- | --- |
| A menu item doesn't show up at all. | The app's `menus.py` was never imported, or the item was built with no `parent` and attached to flex-menus' own root instead of `AppMenu`. | Confirm the app is in `INSTALLED_APPS` and the file is named `menus.py` — its own app config already autodiscovers it — or import it yourself from `AppConfig.ready()`. Run `python manage.py render_menu --name AppMenu` to see the registered tree. |
| Every page returns 500 with `ValueError: Renderer 'sidebar' not found in FLEX_MENUS['renderers']`. | `FLEX_MENUS["renderers"]["sidebar"]` is unset, so nothing turns the tree into markup. `manage.py check` reports it as `mvp.E017`. | Register `"sidebar": "mvp.renderers.SidebarRenderer"`. |
| A page raises `ValueError: Renderer 'local' not found in FLEX_MENUS['renderers']`. | The page's view puts a `local_menu` in its context and the `"local"` renderer is not registered. | Register `"local": "mvp.renderers.LocalNavigationRenderer"`. |
| The renderer is registered and the menu is *still* empty. | An item whose `view_name` won't reverse is dropped, and a container left with no visible children hides itself too — so one bad URL name can blank a whole section. | Set `FLEX_MENUS["log_url_failures"] = True` to log each reversal failure, then fix the URL names. |
| A page's sidebar item never highlights, even on that page. | An item built with a `view_name` is active only when the request resolved to that view name, so a detail page does not light its list item. An item built with a `url` is active when its path equals the request's, ignoring the query string, fragment and trailing slash. | Give the item the `view_name` the page is served from, or a `url` with that path. See [Active state](navigation.md#active-state). |
| Two sidebar items light up on one page. | Items with the same `view_name` and different arguments are all active whenever that view matches, because the arguments are never compared. | Give the items a `url` each, so their paths are compared. See [Active state](navigation.md#active-state). |

See [Navigation](navigation.md) for menu classes, and `extra_context` keys.

## Icons

**Icons render as empty boxes, and devtools shows no icon class at all.** The name isn't
registered — [easy-icons](https://github.com/SamuelJennings/django-easy-icons) resolves
nothing for an unknown name. Include `mvp.utils.BS5_ICONS` in `EASY_ICONS["default"]["packs"]`
and add your own names under `"icons"`. See [Configure icons](getting-started.md#configure-icons).

**Icons render as empty boxes, but devtools shows the correct icon class.** The name
resolved fine; the webfont just isn't reachable. `mvp/base.html` links the Bootstrap Icons
webfont from a CDN by default, so offline development, a restrictive content-security policy,
or an air-gapped deployment leaves every glyph missing even though the class is right. Host
the font yourself and point [`icon_stylesheet`](icons.md#where-the-icons-come-from) at your
copy.

## Layout and configuration

**A layout setting in `MVP_CONFIG` appears to do nothing.** Either it's written under
`settings.MVP`, a key the package doesn't read, or `mvp.context_processors.mvp_config` is
missing from `TEMPLATES["OPTIONS"]["context_processors"]`, so the merged config never
reaches a template (`mvp.E015`). Use `settings.MVP_CONFIG` and register the context processor —
the shell also needs `django.template.context_processors.request`. See
[Configuration](configuration.md). A key that is misspelled, or in the wrong place, is
reported as `mvp.W008` with the closest known key; a value of the wrong type as `mvp.E019`.

**Widgets set under `layout.navbar.desktop.end` or `layout.navbar.mobile.end` never show up.**
Those keys are no longer read, and setting one raises an `MVPDeprecationWarning`. The header has two lists, `layout.navbar.end` and `layout.navbar.actions`, each drawn once at every
width. See [Navbar widgets](layout.md#navbar-widgets).

**The navbar is crowded on a phone.** The navbar hides none of its widgets on a narrow window.
List fewer in `layout.navbar.end` or `layout.navbar.actions`, or give a widget's root the `mvp-desktop-only` class so it
shows from the sidebar breakpoint up. See [Navbar widgets](layout.md#navbar-widgets).

**A per-page `breakpoint` or `collapse` has no effect.** The sidebars' breakpoint, behavior and
collapse come from `MVP_CONFIG["layout"]` alone.

## First run

The errors a new project meets, by the text it shows, each with its one-line fix.

**`TemplateDoesNotExist: cotton/layout/toggle.html`.** `mvp_layout` is not in `INSTALLED_APPS`.
Add `"mvp_layout"` directly below `"daisy_cotton"`. `manage.py check` reports it (`mvp.E014`).

**Pages come out full of raw `<c-…>` tags.** `django_cotton` is not in `INSTALLED_APPS`, so
nothing turns the tags into markup, and the page still returns 200. Add `"django_cotton"`
(`mvp.E014`).

**`ImproperlyConfigured: … AUTH_USER_MODEL is auth.User …`, from every management command.** The
project still uses Django's own user model, which cannot carry each person's preferences. Set
`AUTH_USER_MODEL = "accounts.User"` to a model that includes `mvp.models.PreferencesMixin`,
**before the first `migrate`**. See [Your user model](getting-started.md#your-user-model).

**`Site matching query does not exist.` on every page.** `CurrentSiteMiddleware` is in
`MIDDLEWARE` and `SITE_ID` is not set, or names a site the database does not have, on a host
other than `example.com`. Set `SITE_ID = 1`, or remove the middleware and set
`MVP_CONFIG["site_name"]`, which needs neither. See
[The site's name](getting-started.md#the-sites-name).

**The page title ends `| example.com`.** The current site is Django's default, still called
`example.com`. Rename the site in the admin, or set `MVP_CONFIG["site_name"]`.

**`AttributeError: module 'django.conf.global_settings' has no attribute 'CRISPY_TEMPLATE_PACK'`,
or a form page raises.** Set `CRISPY_TEMPLATE_PACK = "daisyui"` and
`CRISPY_ALLOWED_TEMPLATE_PACKS = ["daisyui"]` (`mvp.W012`). A list or form page also fails
when `crispy_forms` or `mvp_forms` is not in `INSTALLED_APPS` (`mvp.W011`).

**`TemplateDoesNotExist` naming a list page's `list_item_template`.** The path set on the view
does not exist. An explicit path has no fallback, so a mistyped one raises rather than drawing
placeholder cards. Fix the path, or leave `list_item_template` unset to use
`<app>/<model>_list_item.html`.

**A list page shows only each record's name, unlinked.** The page has no item template for the
model, so it draws each row with the packaged `mvp/list/item.html`, which links the name only when
the model has `get_absolute_url()`. Write `<app>/<model>_list_item.html`, set
`list_item_template`, or add `get_absolute_url()`. See
[From a model to five pages](getting-started.md#from-a-model-to-five-pages).

**A delete page raises `NoReverseMatch` after a valid POST.** The page redirects to the registered
list URL, `{model_name}-list` by default, and none is registered. Register it, or set
`success_url` on the view. See [Delete flows](views.md#delete-flows).

**The language control and the log-in button are missing, with no error.** The project's URLs
do not include `mvp.urls`, or `django.conf.urls.i18n`. See
[URLs](getting-started.md#urls).

**A visitor to a page behind `LoginRequiredMixin` lands on `/accounts/login/`, which does not
exist.** `LOGIN_URL` is not set. Set `LOGIN_URL = "account_login"`.

**Every page returns 500 with `ImproperlyConfigured` about `EASY_ICONS`.** `EASY_ICONS` has no
`"default"` entry (`mvp.E016`). See [Configure icons](getting-started.md#configure-icons).

**`IconNotFoundError: Icon '…' not found in any configured renderer`, with `DEBUG = False`.** A
name the icon set does not define. With `DEBUG` on, the icon is quietly left out. Use a name
`mvp.utils.BS5_ICONS` defines, or add it under `"icons"`. See [Icons](icons.md).

## Start-up checks

Django runs these when the server starts and when you run `python manage.py check`. Each
message names the line to add or the key to fix.

| ID | Level | Raised when | Fix |
| --- | --- | --- | --- |
| `mvp.E001` | Error | One mounted app is mounted inside another, or two are `main`. | Mount apps side by side and mark at most one `main=True`. See [Mounted apps](mounted-apps.md). |
| `mvp.E002` | Error | `daisy_cotton` is not in `INSTALLED_APPS`. | Add `"daisy_cotton"` directly below `"mvp"`. See [Getting Started](getting-started.md#installation). |
| `mvp.E004` | Error | `object_preferences` is not in `INSTALLED_APPS`. | Add it, and add `mvp.models.PreferencesMixin` to your user model. See [Getting Started](getting-started.md#your-user-model). |
| `mvp.E005` | Error | The search's addresses are mounted and no kind is active. | See [Search](developer/search.md#fix-a-start-up-check-error). |
| `mvp.E006` | Error | A search model kind's model is not indexed. | See [Search](developer/search.md#fix-a-start-up-check-error). |
| `mvp.E007` | Error | A search model has no `FilterField` on its primary key. | See [Search](developer/search.md#fix-a-start-up-check-error). |
| `mvp.E008` | Error | A search model kind is registered and `modelsearch` is not installed. | See [Search](developer/search.md#fix-a-start-up-check-error). |
| `mvp.E009` | Error | `mvp.actions.search` is in the navbar and the search's addresses are not mounted. | See [Search](developer/search.md#fix-a-start-up-check-error). |
| `mvp.E010` | Error | `MVP_CONFIG["layout"]["view"]` is not a layout code. | Fix the code. See [Layout](layout.md). |
| `mvp.E011` | Error | A sidebar `behavior`, `breakpoint` or `collapse` is outside the choices. | Choose one of the values the message lists. |
| `mvp.E012` | Error | An entry of `MVP_CONFIG["theme"]["choices"]` is neither a theme name nor a `(name, label)` pair. | Write `"dracula"` or `("dracula", "Dracula")`. See [`theme.*`](configuration.md#theme). |
| `mvp.E013` | Error | `MVP_CONFIG["search"]["kinds"]` names a kind nothing registers. | Register the kind from `AppConfig.ready`, or remove the name. See [Search](developer/search.md#fix-a-start-up-check-error). |
| `mvp.E014` | Error | One of `django_cotton`, `easy_icons`, `flex_menu` or `mvp_layout` is not in `INSTALLED_APPS`. | Add the line the message names. See [Installation](getting-started.md#installation). |
| `mvp.E015` | Error | `mvp.context_processors.mvp_config` or `django.template.context_processors.request` is not among the Django template engine's context processors. | Add it to `TEMPLATES[...]["OPTIONS"]["context_processors"]`. |
| `mvp.E016` | Error | `EASY_ICONS` is unset or has no `"default"` entry. | See [Configure icons](getting-started.md#configure-icons). |
| `mvp.E017` | Error | `FLEX_MENUS["renderers"]` has no `"sidebar"` entry. | See [Configure menu renderers](getting-started.md#configure-menu-renderers). |
| `mvp.E019` | Error | A `MVP_CONFIG` value has the wrong type: a section that is not a dict, a list that is not a list, a navbar entry that is not a name. | Fix the path the message names. See [Configuration](configuration.md). |
| `mvp.E020` | Error | A `MVP_CONFIG["brand"]` resolver's dotted path does not import or is not callable. | Point it at a function. See [Brand resolvers](configuration.md#brand-resolvers). |
| `mvp.E021` | Error | A name in `layout.navbar.end` or `layout.navbar.actions` has no Cotton component. | Check the spelling. See [Navbar widgets](layout.md#navbar-widgets). |
| `mvp.E022` | Error | `MVP_CONFIG["pwa"]` is set and is not a dict with a `theme_color` string. | `{"theme_color": "#ffffff"}`. See [Installable app](installable-app.md). |
| `mvp.E023` | Error | `MVP_CONFIG["seo"]` is on and `django.contrib.sitemaps` is not in `INSTALLED_APPS`. | Add `"django.contrib.sitemaps"`. See [Search engines](developer/search-engines.md). |
| `mvp.E024` | Error | `MVP_CONFIG["site_settings"]` names no subclass of `SiteSettings`, or `django.contrib.sites` is not installed. | See [Site settings](developer/site-settings.md). |
| `mvp.W001` | Warning | `daisy_cotton` is listed above `mvp`. | Move it directly below `"mvp"`. Both packages ship components such as `button` and `menu`, and the first one listed wins. |
| `mvp.W002` | Warning | A theme in `MVP_CONFIG["theme"]` is defined by no stylesheet, so the email uses the package's colours. | See [Email](developer/email.md). |
| `mvp.W003` | Warning | A theme property is not a colour, so the email uses the package's colour. | See [Email](developer/email.md). |
| `mvp.W004` | Warning | The project has its own logo SVG and the email still shows the package's PNG. | Run `python manage.py mvp_email_logos`. |
| `mvp.W005` | Warning | The email brand could not be read, as when a static file manifest does not exist yet. | See [Email](developer/email.md). |
| `mvp.W006` | Warning | `mvp.middleware.PreferencesMiddleware` is missing from `MIDDLEWARE` or listed before the authentication middleware. | List it directly below `AuthenticationMiddleware`. Without it nothing fails and each person's choices have no effect. |
| `mvp.W007` | Warning | A mounted app's URL module is also included the plain way. | Remove the plain include. See [Mounted apps](mounted-apps.md). |
| `mvp.W008` | Warning | A `MVP_CONFIG` key is one the package does not read. | The message names the closest known key. |
| `mvp.W009` | Warning | `MVP_CONFIG["pwa"]` is set and the four installable-app images are not in static files. | Run `python manage.py mvp_pwa_icons` before `collectstatic`. |
| `mvp.W010` | Warning | A URL pattern serves a create, update or delete view with no access mixin, and `LoginRequiredMiddleware` is not installed. | Add `LoginRequiredMixin` or `PermissionRequiredMixin`. See [Who can reach these pages](views.md#who-can-reach-these-pages). |
| `mvp.W011` | Warning | `crispy_forms` or `mvp_forms` is not in `INSTALLED_APPS`. Only the list, create, update, delete and form pages need them, so a project without those pages passes. | Add the line the message names. See [Installation](getting-started.md#installation). |
| `mvp.W012` | Warning | `CRISPY_TEMPLATE_PACK` is not `"daisyui"`, or `CRISPY_ALLOWED_TEMPLATE_PACKS` does not allow it. The pages that draw a form need both. | See [Configure form rendering](getting-started.md#configure-form-rendering). |

`mvp.E003` and `mvp.E018` are not used. The IDs are never reused: a project that silences one by ID keeps
silencing only that check. To silence one on purpose, list its identifier in
`SILENCED_SYSTEM_CHECKS`, for example `SILENCED_SYSTEM_CHECKS = ["mvp.W001"]`. A test fails
when two checks share an ID.

**`ImproperlyConfigured`: "django-mvp stores each person's preferences on the user model, and
… does not have exactly one."** Raised while apps load by `mvp.preferences.require_preferences_field`,
before any page is served or any command runs. Your user model has no `PreferencesField`. Add
`mvp.models.PreferencesMixin` to it, or a `PreferencesField` under another name if the model
already has an attribute called `preferences`, then run `makemigrations`. See
[Getting Started](getting-started.md#your-user-model).

**A logo or avatar resolver that raises.** The error is logged with its traceback under
`mvp.utils`. With `DEBUG = True` it is raised again, so the project sees its own mistake. With
`DEBUG = False` the page draws without the image. `mvp.E020` reports a path that does not
import.

**The 500 page.** It renders without the project's context processors and falls back to a bare
response on any error, so it still appears while the database is down.

## Templates and styling

**Rewriting the shell's layout inside a page template.** That composition is the shell's
own job. Extend `mvp/base.html` and fill `{% block content %}` — the sidebar, header
and footer render themselves. See [Your first page](getting-started.md#your-first-page).

**A component of your own shows `{% trans "…" %}` on the page instead of the text.** The
component gives a `<c-vars>` attribute a default written with a template tag, and its
`{% load %}` tag is not on the first line. django-cotton 2.7 compiles those defaults at the
top of the template and only sees the libraries loaded by the `{% load %}` tags that lead
it. A comment above the load tag is enough to hide it. Move `{% load i18n %}`, or whichever
library the tag comes from, to the first line of the component.

**A link or attribute comes out as `{% url "…" %}`.** It was passed as a dynamic attribute
holding a quoted string, `:href="'{% url "home" %}'"`. django-cotton 2.7 reads that as a
string literal and does not render the tag inside it. Pass it as a plain attribute instead,
`href="{% url "home" %}"`.

**Overriding `{% block head %}` drops the stylesheet, the icon font, or the scripts.** That
block holds the icon webfont link, the nested `styles` block that loads `django-mvp.css`,
and the bundled front-end runtime (Alpine, htmx, the theme switcher) together. Add your own
stylesheet by overriding the inner `styles` block on its own, or call `{{ block.super }}`
inside a `head` override that needs the rest. See [Styling](styling.md).

**A Tailwind class you wrote doesn't apply, and nothing errors.** The prebuilt stylesheet
carries a curated utility list, not all of Tailwind — anything outside it has no rule and
fails silently. The usual causes: a shadow utility beyond the handful that ship as a
by-product (`shadow-sm`, `shadow-lg`, `shadow-xl`, `shadow-none`), a physical inline-axis
class like `pl-4` or `text-left` where only the logical form (`ps-4`, `text-start`) ships, an
arbitrary value such as `w-[37px]`, or a class assembled at render time from string
fragments. Switch to the logical name, pick something from the
[shipped list](utility-classes.md), or build your own stylesheet with
`python manage.py mvp_tailwind build` — see [Tier 2](styling.md#tier-2-build-your-own-stylesheet).

**A `{# … #}` comment written across two lines shows up as visible text.** Django's template
lexer matches that form on one line at a time, so a comment spanning a line break isn't
recognised as one. Use `{% comment %}…{% endcomment %}` for anything longer than a line.

## Views

**A form view raises `ImproperlyConfigured` as soon as the page renders.** It's failing at
render, not at redirect. `MVPFormView` builds model-aware page chrome — title, breadcrumbs —
and a plain `django.forms.Form` gives `get_model_class()` nothing to resolve a model from.
The message names `model`, `queryset`, a `ModelForm` `form_class`, and `get_model_class()`.
Give the view a `ModelForm`, or override `get_model_class()` to return whichever model the
page belongs to. See [Plain form pages](views.md#plain-form-pages).

**A form view raises `ImproperlyConfigured` after a valid POST.** Nothing produced a
redirect target: no validated `?next=`, and no `success_url`. Set `success_url` — on
`MVPFormView` it must be a literal path or a `reverse_lazy()`, since the CRUD shorthands
(`list`, `detail`, `create`, `update`, `delete`) only resolve on the model form views. See
[Forms: create / update / generic](views.md#forms-create--update--generic).

**A form view raises `ImproperlyConfigured` saying `success_url` is neither a path nor a shorthand.**
A `success_url` with no `/` must be one of `list`, `detail`, `create`, `update` or `delete`.
Write a path (`"/thanks/"`) or use `reverse_lazy()` instead.

**An edit or delete link raises `NoReverseMatch`.** `show_<action>_action` draws the link,
then the view reverses `{model_name}-<action>` from `MVP_CONFIG["view_names"]` — a shown
action whose route isn't registered raises rather than quietly dropping the link, so the
misconfiguration surfaces instead of vanishing. Register the route under the configured
name, drop the action from `directory`, turn its flag off, or return `None` from
`get_url_kwargs()` for that action. See [Detail pages and CRUD URLs](views.md#detail-pages-and-crud-urls).

## Integrations

**Importing `mvp.views.htmx` raises `ImproperlyConfigured`.** The htmx mixins build their
responses with `django-htmx`. Install it with `pip install 'django-mvp[htmx]'`. No middleware is
needed: the mixins read the `HX-Request` header. See [htmx](integrations.md#htmx).

**A list view raises `ImproperlyConfigured` as soon as its module imports.** It declares
one of the removed search or sort settings (`search_fields`, `max_search_words`,
`order_by`, `get_search_fields` or `get_order_by_choices`), or composes django-filter's
`FilterView`. The message names the view and what to do: move the search into a
`SearchFilter` and the sort into a `SortFilter` on the view's filterset, set
`filterset_class`, and drop `FilterView`. See
[Moving search_fields and order_by into a filterset](views.md#moving-search_fields-and-order_by-into-a-filterset).

**`No module named 'mvp.integrations'`, or `TemplateDoesNotExist: table_view.html`.** The
django-tables2 table page moved to its own package,
[django-mvp-tables](https://github.com/django-mvp/django-mvp-tables). See
[Migrating a table page from django-mvp](integrations.md#migrating-a-table-page-from-django-mvp).

**`TemplateDoesNotExist: django_filters/widgets/multiwidget.html` on a list page.** The
filterset has a range filter, whose widget renders from django-filter's own templates.
Add `"django_filters"` to `INSTALLED_APPS`.

**A list of action names prints next to the breadcrumbs or above a table.** A view put a
context key called `actions` there, and a component of your own, or the deprecated
`<c-mvp.toolbar>` before this release, reads a slot of that name without declaring it. A
Cotton slot falls through to the context variable of the same name when the caller fills no
slot, so the list renders its own repr instead of nothing. Name the context key something else;
nothing this package ships puts one there. (`<c-mvp.page.title>` declares an empty default for
every name it takes, so it never reads one from the page around it.)
