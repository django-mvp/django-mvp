# Configuration

Everything django-mvp reads from Django settings lives in one dict,
`settings.MVP_CONFIG`. This page lists every key it accepts, its default, and
what it does.

## How a value resolves

The package ships its own defaults in `mvp/config.py`. At import time it deep-merges
`settings.MVP_CONFIG` over them (`mergedeep.merge`, default *replace* strategy):

- Nested dicts recurse. Set only the keys you are changing and every sibling keeps
  its default.
- A list or a scalar replaces the default outright. Setting
  `layout.navbar.end` replaces the whole list rather than extending it.

Register the context processor, or nothing settings-driven reaches a template:

```python
# settings.py
TEMPLATES = [{"OPTIONS": {"context_processors": [
    "django.template.context_processors.request",   # the shell needs it
    "mvp.context_processors.mvp_config",             # exposes the merged dict as `mvp_config`
]}}]
```

Read the merged result in Python with `from mvp.config import get_config`
(`get_config()["layout"]["sidebar"]["breakpoint"]`), and in a template as
`{{ mvp_config.layout.sidebar.breakpoint }}`. `MVP_CONFIG` in `mvp.config` is the
same dict that `get_config()` returns, and `packaged_defaults()` returns the packaged values
before your settings are merged in.

### Changing the configuration in a test

`override_settings(MVP_CONFIG={...})` works for everything read when a page is drawn: the
configuration is rebuilt from
`packaged_defaults()` and your override when the setting changes, and rebuilt again when the
override ends. Outside `override_settings`, call `mvp.config.reload()` to rebuild
it after changing `settings.MVP_CONFIG` yourself. The one thing read when the URLconf
loads is whether `pwa` is on, which decides whether the installable app's routes exist.

```python
from django.test import override_settings


@override_settings(MVP_CONFIG={"site_name": "Acme"})
def test_the_name_is_acme(client):
    ...
```

django-cotton's `COTTON_ISOLATE_BY_DEFAULT = True` is supported and worth switching on: it
stops a view's own context variables reaching the packaged components. See
[Switching on Cotton's context isolation](components.md#switching-on-cottons-context-isolation).

Resolution order is the same everywhere in the package: **component attribute
(per-page) → `MVP_CONFIG` (project) → package default.** A Cotton component
declares the config value as its own default, so an attribute passed at a call
site overrides the project setting for that one tag only.

## Every key

| Key | Accepts | Default | What it does |
| --- | --- | --- | --- |
| `view_names.list` | URL-name template string | `"{model_name}-list"` | Name the CRUD views reverse for the list page |
| `view_names.detail` | URL-name template string | `"{model_name}-detail"` | Same, for the detail page |
| `view_names.create` | URL-name template string | `"{model_name}-create"` | Same, for the create page |
| `view_names.update` | URL-name template string | `"{model_name}-update"` | Same, for the update page |
| `view_names.delete` | URL-name template string | `"{model_name}-delete"` | Same, for the delete page |
| `brand.avatar_resolver` | dotted import path | `"mvp.utils.avatar_url"` | Callable that returns a user's avatar URL |
| `brand.logo_resolver` | dotted import path | `"mvp.utils.logo_url"` | Callable that returns the brand logo URL |
| `brand.icon_resolver` | dotted import path | `"mvp.utils.icon_url"` | Callable that returns the brand mark URL |
| `theme.default` | theme name | `"light"` | Theme applied when the visitor has expressed no preference |
| `theme.dark` | theme name | `"dark"` | The other half of the two-theme toggle |
| `theme.choices` | list of theme names or `(name, label)` pairs | `[]` | Non-empty turns the theme control into a menu of these, showing each label or, for a plain name, the name as written |
| `layout.view` | layout code | `"lHh LpR lff"` | Arranges the shell: where the header, both sidebars, the page and the footer sit, and which stay in place; see [The layout code](layout.md#the-layout-code) |
| `layout.sidebar.behavior` | `"auto"` \| `"docked"` \| `"overlay"` | `"auto"` | Whether the left sidebar sits beside the page from its breakpoint up, or is a drawer at every width |
| `layout.sidebar.breakpoint` | `sm` \| `md` \| `lg` \| `xl` \| `2xl` | `"lg"` | Viewport width at which the left sidebar becomes persistent |
| `layout.sidebar.collapse` | `"offcanvas"` \| `"icons"` \| `"none"` | `"offcanvas"` | How the sidebar collapses when toggled at or above that width, or `"none"` to keep it open there |
| `layout.sidebar.width` | CSS length | `"16.25rem"` | The width of the open left sidebar |
| `layout.sidebar.resizable` | bool | `False` | Let a visitor drag the left sidebar wider or narrower while it sits beside the page; see [The sidebars' settings](layout.md#the-sidebars-settings) |
| `layout.sidebar.title` | string or falsey | `None` | Text beside the brand mark in the sidebar header |
| `layout.sidebar.boost` | bool | `False` | Navigate sidebar links without a full page load |
| `layout.secondary_sidebar` | dict | `{"breakpoint": "xl", "behavior": "auto", "collapse": "offcanvas", "width": "18rem", "resizable": False, "label": "Page details"}` | The right sidebar's options, with the same choices as the left's; `label` names it for assistive technology |
| `layout.navbar.end` | list of component names | `[]` | Widgets at the trailing edge of the header, at every width |
| `layout.navbar.actions` | list of component names | `["mvp.actions.theme-cycle", "mvp.actions.language-switcher-modal"]` | A row of square buttons after them; drawn under the sidebar's brand while the sidebar is a drawer |
| `layout.navbar.mobile.sidebar_toggle` | bool | `True` | Whether the header draws its own sidebar toggle below the sidebar breakpoint; turn it off when a dock of your own carries one |
| `layout.navbar.class` | CSS classes | `"mvp-header-bg"` | The header's background, at every width; see [Header background](layout.md#header-background) |
| `search.kinds` | list of kind names | `[]` | The registered search kinds to search, in the order their groups are shown. Empty searches every registered kind, in registration order; see [Search](developer/search.md#choose-which-kinds-are-searched) |
| `icon_stylesheet` | URL, static file path or `None` | Bootstrap Icons 1.13.1 on jsDelivr | The stylesheet that draws the icon set; see [Where the icons come from](icons.md#where-the-icons-come-from) |
| `site_name` | string or `None` | `None` | The application's name, used for the page title suffix, the brand beside the logo, the sidebar's back link, the search and the installed app's name; `None` takes the current site's name (the request host without the sites framework). It reaches templates as `site_name`, and needs no `CurrentSiteMiddleware` |
| `short_name` | string or `None` | `None` | The installed app's label under its icon; `None` takes the application's name |
| `pwa` | dict or `False` | `False` | Make the project installable as an app. A dict with a `theme_color` turns it on, and the manifest and worker routes in `mvp.urls` exist only while it is set; needs `mvp.urls` mounted, as described in [Installable app](installable-app.md) |
| `pwa.theme_color` | CSS hex colour | none, required | The one key a `pwa` dict takes: the manifest's colours, the launch background, the background of the padded images, and the `theme-color` tag until the page has loaded. After that the tag [follows the theme](installable-app.md#the-toolbar-colour-follows-the-theme) |
| `seo` | dict, `True` or `False` | `False` | Serve `robots.txt` and `sitemap.xml` from `mvp.urls`. Either route exists only while it is on; needs `django.contrib.sitemaps` installed, as described in [Search engines](developer/search-engines.md) |
| `seo.robots` | dict | `{}` | The paths `robots.txt` names, as the lists `allow` and `disallow`; see [robots.txt](developer/search-engines.md#robotstxt) |
| `site_settings` | model label or `None` | `None` | The model holding the settings administrators edit in the admin, as `"app_label.ModelName"`, a subclass of `mvp.site_settings.SiteSettings`. Templates read the current site's record as `site_settings`; see [Site settings](developer/site-settings.md) |

There is no `layout.sidebar.footer` key. The sidebar footer is a fixed
composition rather than a configured widget list — see
[Sidebar footer](layout.md#sidebar-footer) and
[ADR 0023](adr/0023-the-sidebar-footer-is-a-fixed-composition.md). A project
that still sets it gets an `MVPDeprecationWarning` and the key is popped.

There is no `page_title` key. Every page draws its title in one layout, and a
project that wants it drawn differently overrides the title's template: see
[Page title](layout.md#page-title) and
[ADR 0052](adr/0052-every-page-title-is-drawn-in-one-layout.md). A project that
still sets `page_title.layout` gets an `MVPDeprecationWarning` naming that
template, and the key is popped.

A worked override, changing four things and inheriting the rest:

```python
# settings.py
MVP_CONFIG = {
    "theme": {"choices": ["light", "dark", "dracula"]},
    "layout": {
        "sidebar": {"title": "Acme"},
        "navbar": {"end": ["mvp.actions.theme-controller", "mvp.actions.login"]},
    },
}
```

## `view_names`

Each value is a `str.format` template given two names: `model_name` and
`app_name`. `"{app_name}:{model_name}-list"` works for a namespaced URLconf. The
CRUD views read this to build the edit, delete and back links they render, and a
single view class can override the whole mapping by setting `crud_views` on
itself. `crud_views` reads this setting when a view needs it, so a test's
`override_settings` reaches it. Asking for an action outside these five keys raises `ValueError`.

## `brand.*` resolvers

Each value is a dotted path to a callable. The signatures differ:

| Setting | Signature | Returns | Called by |
| --- | --- | --- | --- |
| `avatar_resolver` | `(user, size)` | URL string or `None` | the avatar component |
| `logo_resolver` | `(request, height, theme)` | URL string or `None` | the logo component |
| `icon_resolver` | `(request, height, theme)` | URL string or `None` | the brand-mark component and the favicon links |

`size` is the token the avatar was asked for, such as `"md"`. `height` is
advisory and the packaged resolvers ignore it. `theme` is the literal string
`"light"` or `"dark"` (not one of your configured theme names) and defaults to
`"light"` when the caller passes none.

The brand components and the favicon links ask for both variants. The server
can't know the visitor's theme, so when the two URLs differ the component
renders both images and the browser shows the one matching the applied theme's
`color-scheme` (see [How the theme is applied](theming.md#how-the-theme-is-applied)).
Both images carry the same `alt`. The hidden one leaves the accessibility tree,
so a screen reader hears the name once under any theme.
When the URLs match, or the `"dark"` call returns nothing, one image renders.
A region given a theme of its own in CSS, such as a dark sidebar on a light
theme, still shows the image for the page's theme.

Your own code can use the same handling: `mvp.utils.import_brand_resolver(name, path)`
imports a resolver once and keeps it, and `mvp.utils.call_brand_resolver(name, fallback, *args)`
calls the one `MVP_CONFIG["brand"][name]` names and gives `fallback` when it returns `None` or,
with `DEBUG` off, raises.

All three fail the same way:

- A dotted path that does not import raises `ImproperlyConfigured` naming the setting and
  the path, and `manage.py check` reports it first (`mvp.E020`). The import is done once and
  kept.
- A resolver that raises is logged with its traceback, under `mvp.utils`. With
  `DEBUG = True` the exception is raised again so the mistake shows at once. With
  `DEBUG = False` the page still draws: the logo and icon become an empty source, the avatar
  becomes the fallback.
- Returning `None` is the supported "no image" answer. It makes the logo and icon an empty
  source, and the avatar component falls back to initials, or to a silhouette when it
  has none.

The packaged `logo_resolver` and `icon_resolver` serve `brand/logo.svg` and
`brand/icon.svg` from your static files, preferring a `_dark.svg` sibling
under the dark theme where one exists and falling back to the light asset
otherwise. The packaged `avatar_resolver` returns `None` unconditionally —
point it at your own function to serve real avatars:

```python
# myproject/avatars.py
SIZES = {"sm": 32, "md": 48, "lg": 96}


def avatar_url(user, size):
    if not user.is_authenticated:
        return None
    return f"https://avatars.example.com/{user.pk}?px={SIZES.get(size, 48)}"
```

```python
MVP_CONFIG = {"brand": {"avatar_resolver": "myproject.avatars.avatar_url"}}
```

The second argument is a size token, never a number — `"sm"`, `"md"` and the
like, whatever the avatar component asked for. Map it to pixels yourself if
your source needs a dimension, as above.

## `theme.*`

`default` is applied on a first visit and whenever the visitor has stored no
choice. A blocking script in the document head sets it before first paint, so
there is no flash of the wrong theme.

`dark` drives the theme control **only while `choices` is empty**. With no
choices set, the packaged control is a two-state toggle that moves between
`default` and `dark`, and changing one usually means changing both. The
moment `choices` is non-empty the same control becomes a dropdown listing
exactly those themes in order, and `dark` stops being read by it. The
light, dark and automatic button, `mvp.actions.theme-cycle`, always moves
between `default` and `dark`.

When only one theme is reachable the theme control renders nothing: `dark`
names the same theme as `default` with no `choices`, or `choices` names only
`default`.

Each entry of `choices` is a theme name, or a `(name, label)` pair as Django's own
`choices` are written. The menu shows the label and sets the name, so a theme the
stylesheet calls `open-language-dark` can read "Dark" to visitors. A plain name is shown
as written, and a list may mix the two. A label may be a lazy translation:

```python
from django.utils.translation import gettext_lazy as _

MVP_CONFIG = {
    "theme": {
        "default": "open-language-light",
        "choices": [
            ("open-language-light", _("Light")),
            ("open-language-dark", _("Dark")),
            "dracula",
        ],
    },
}
```

An entry that is neither a name nor a pair of two items stops `manage.py check` with
`mvp.E012`; see [Troubleshooting](troubleshooting.md).

`choices` also gates what a returning visitor may keep. A stored selection
that is no longer offered is rewritten to `default` on the next load.

Theme names are **not validated**. An ADR records this as a deliberate
decision, since the package cannot see a theme a project defines in its own
stylesheet. A typo is therefore silent: the name is written to the document
as given, nothing matches it, and the page renders in the default theme. Every
prebuilt DaisyUI theme ships, so a name like `dracula` needs nothing
installed — see [ADR 0011](adr/0011-theme-names-are-not-validated.md) and
[Theming](theming.md) for the full picture, including the variable table and
a worked example of writing your own theme.

## Widget lists take component names, not template paths

`layout.navbar.end` is a list of **Cotton component names**. Each is rendered dynamically, so the string is
exactly what you would write between `<c-` and `>`. The mapping to a file is
Cotton's own:

1. Dots become directory separators.
2. Hyphens become underscores (Cotton's default naming,
   `COTTON_SNAKE_CASED_NAMES`).
3. The result is looked up under your Cotton directory, `templates/cotton/`
   by default, with `<name>/index.html` tried as a fallback.

The package's own components all sit under `mvp/`, so a packaged widget is
listed by its prefixed name: `"mvp.actions.theme-controller"` is
`<c-mvp.actions.theme-controller />` and resolves to
`templates/cotton/mvp/actions/theme_controller.html`. A name is written in full,
as it would follow `c-` in a tag, and nothing is added to it for your project: a
name without the `mvp.` prefix is looked up as written, so an old
`"actions.theme-controller"` finds nothing and raises `TemplateDoesNotExist`.
A component of your own is listed by its own name and resolves the same way with
no registration: `"billing.credit-meter"` finds
`templates/cotton/billing/credit_meter.html`.

A name in `MVP_CONFIG` carries no attributes. If you need to pass one — a
distinct element id when the same widget appears twice, say — wrap it in a
component of your own and list that name instead.

Bundled widgets:

| Name | Renders |
| --- | --- |
| `mvp.actions.theme-controller` | Toggle, or a dropdown when `theme.choices` is set; renders nothing when only one theme is reachable |
| `mvp.actions.theme-cycle` | One button that steps through `theme.default`, `theme.dark` and automatic, which follows the device |
| `mvp.actions.language-switcher` | Language dropdown; renders nothing without i18n and a `set_language` URL |
| `mvp.actions.language-switcher-modal` | Same choices in a modal grid, better for touch and narrow slots |
| `mvp.actions.login` | Log-in button; renders nothing for an authenticated visitor |
| `mvp.actions.search` | The site search: a search field on a wide screen, a button on a narrow one, and the dialog both open. Ctrl K (⌘ K on a Mac) opens it from anywhere. Needs `path("search/", include("mvp.search.urls"))` mounted; see [Search](developer/search.md) |

## `layout.navbar`

```python
"navbar": {
    "end": [],                  # widgets, drawn at every width
    "actions": [                # square buttons after them
        "mvp.actions.theme-cycle",
        "mvp.actions.language-switcher-modal",
    ],
    "mobile": {
        "sidebar_toggle": False,  # the header's own sidebar toggle, below the breakpoint
    },
    "class": "mvp-header-bg",   # the header's background
}
```

**`end` and `actions` are lists, each drawn once.** The header keeps no separate list for
narrow windows and hides no widget on your behalf. A widget that should give way on a phone
hides itself, or the project lists fewer. While the left sidebar is a drawer the actions are
drawn under the sidebar's brand instead of in the header. See
[Navbar widgets](layout.md#navbar-widgets).

**`mobile.sidebar_toggle`** is whether the header draws its own sidebar toggle
below the breakpoint. It defaults to `True`: the shell draws no dock, so the
header's toggle is the only way to open the sidebar on a phone. A project whose
own [dock](navigation.md#adding-a-dock) carries a sidebar toggle sets
`"sidebar_toggle": False` to leave the header's out. At and above the
breakpoint the header's toggle is unaffected, and under `behavior="overlay"`
it is always drawn.

Whether the header stays in view as the page scrolls is the layout code's:
an upper-case `H` in `layout.view` pins it. See
[Header position](layout.md#header-position).

`class` is the header's background. It defaults to a class that paints the page
background and lets a theme change it; see [Header background](layout.md#header-background).

## `layout.sidebar.breakpoint`

The width at which the sidebar stops being a drawer and becomes a
persistent column.

| Value | Persistent from |
| --- | --- |
| `sm` | 640px |
| `md` | 768px |
| `lg` | 1024px (default) |
| `xl` | 1280px |
| `2xl` | 1536px |

A value outside this list is refused by a system check. To keep the sidebar a drawer at every
width, set `layout.sidebar.behavior` to `"overlay"`.

With the sidebar a drawer at every width, the header's sidebar toggle is
always visible, because an open drawer covers the header behind it. That holds
whatever `layout.navbar.mobile.sidebar_toggle` says: there is no wide layout
for it to apply to.

## `layout.sidebar.collapse`

- `"offcanvas"` (default) — the sidebar slides fully away and the content
  takes the full width.
- `"icons"` — the sidebar narrows to a rail that keeps item icons and hides
  labels, badges and section headings. Collapsible groups become hover
  fly-outs instead of inline lists. In your own sidebar content, mark an
  element `mvpl-rail-hide` to hide it in the rail. `sidebar.title` is hidden
  in the rail.
- `"none"` — the sidebar never collapses at or above the breakpoint. Neither
  the sidebar header nor the header draws a toggle there, and a collapsed
  state the visitor saved on an earlier visit is ignored, so the sidebar is
  always open. Below the breakpoint nothing changes: the sidebar is still an
  drawer, opened from the header's toggle and closed from
  its header. Under `behavior="overlay"` the value has no effect.

See [Sidebar collapse mode](layout.md#sidebar-collapse-mode) for how this
looks and how the open/closed state persists.

## `layout.sidebar.boost`

Enabling it makes every link inside the sidebar — menu items, the brand link
and the footer widgets — navigate by fetching the next page and swapping the
document body, rather than doing a full page load. The mobile overlay closes
on its own as a result, since the swapped-in markup carries its
server-rendered closed state. The sidebar also enables htmx's head-support
extension, so the next page's `<head>` is merged into the current one and a
stylesheet or script that page loads still arrives.

It defaults off deliberately. Swapping the body in place suits an app shell,
but it changes how your own scripts and any third-party widgets see the page:
they are not re-run on navigation the way a full load would re-run them. Opt
in once your pages tolerate being swapped rather than reloaded. See
[Boosted sidebar navigation](layout.md#boosted-sidebar-navigation) for the
full list of what a boosted swap does and does not carry across.
