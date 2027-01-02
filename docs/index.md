# django-mvp Documentation

django-mvp gets a Django project to a polished, production-looking application as fast
as possible: a settings-configurable app layout (DaisyUI 5 + Tailwind CSS v4), a library
of [django-cotton](https://github.com/wrabit/django-cotton) UI components, and enhanced
class-based views with search, ordering and pagination out of the box.

**The overriding design goal: things should just work.** Sensible defaults everywhere,
configuration through Django settings, customization through template overrides.

## Guides

| Guide | What it covers |
| --- | --- |
| [Getting Started](getting-started.md) | Installation, settings, your first page |
| [How it fits together](developer/concepts.md) | What settings, views, components, templates and themes each own, and where to change a behaviour |
| [Configuration](configuration.md) | Every `MVP_CONFIG` key, its default, and how a value resolves |
| [Layout](layout.md) | The app shell — template blocks, breadcrumbs, full-height pages |
| [Components](components.md) | The Cotton component library reference |
| [Navigation](navigation.md) | Sidebar menus via django-flex-menus |
| [Search](developer/search.md) | One search across the kinds of result a site has: registering a kind, choosing which are searched, running a search from Python |
| [Sheets](developer/sheets.md) | A menu, a short form or a few steps in a dialog that rises from the foot of a phone's screen: opening one, switching views, the heights and the grab bar, and every property of its five components |
| [Icons](icons.md) | How a name resolves, what the packaged set defines, and using a different one |
| [Mounted apps](mounted-apps.md) | Running one django-mvp app inside another project: declaring, mounting, the host's menu entry, and what changes on the app's pages |
| [Account Center](account-center.md) | The account area any installed app can add a page to |
| [Views](views.md) | List/form/detail/delete views and mixins |
| [Formsets](formsets.md) | A parent record and its related rows, and the standalone formset case |
| [Reorder a list](reorder.md) | Lists a person puts in their own order: the three ways to keep the result, the on-demand mode, lists in dialogs, and the `save_order` reference |
| [Playgrounds](developer/playground.md) | Settings forms for a Configure panel: the four field kinds, what each can aim at, and `PageSettings` |
| [List rows with actions](developer/list-rows.md) | A list row that offers its actions once, as a menu with a mouse and a sheet on a touch screen: writing an action, its properties, the main action, an action that takes the row out of the list, switching swiping off, and why the menu is the keyboard path |
| [Styling](styling.md) | Tailwind/DaisyUI, the two build tiers, and the shell's class hooks |
| [Theming](theming.md) | Every theme variable, why the theme plugin computes nothing, and writing a custom theme from scratch |
| [Utility Classes](utility-classes.md) | Every Tailwind utility and daisyUI component the packaged stylesheet ships pre-built |
| [Search engines](developer/search-engines.md) | Serving `robots.txt` and `sitemap.xml`: the setting, registering a sitemap, a mounted app's sitemap, and the `Site` domain |
| [Site settings](developer/site-settings.md) | Settings administrators edit in the admin, one record per site: the model, the admin, reading them in templates and Python, and the cache |
| [Installable app](installable-app.md) | Letting people install the project as an app: the setting, the root include, the packaged worker and the warnings |
| [Email](developer/email.md) | Giving an HTML email the project's look: the theme colours and logo it is drawn in, the base template and pieces, overriding a package's email, the tags for the site's address, and checking emails with Mailpit |
| [Preferences](developer/preferences.md) | Adding an app's own group of preferences to the Account Center's preferences page, reading a person's values through the registry, and why never through the attribute name |
| [Testing](developer/testing.md) | Rendering a component or a string of Cotton markup in a test with the package's pytest fixtures, and asserting on the HTML |
| [Integrations](integrations.md) | Working with django-tables2 (through django-mvp-tables), django-filter and htmx |
| [Upgrading](developer/upgrading.md) | Moving a project to a new release: the changelog, the breaking-change marker, the check command and the deprecation warnings |
| [View building blocks](reference/view-building-blocks.md) | The mixins and the delete form the views are assembled from: what each gives a view and the attributes and methods it exposes |
| [Public API](reference/public-api.md) | The names, templates, blocks, tags, settings keys, check IDs and events a project can rely on across releases |
| [Troubleshooting](troubleshooting.md) | Common symptoms, their causes, and the fix |

## Contributing

| Page | What it covers |
| --- | --- |
| [Testing standards](contributing/standards/testing.md) | What gets a test, the test-first cycle, test structure and fixtures, and the coverage floors |
| [Code documentation standards](contributing/standards/code-documentation.md) | Docstrings, component annotations and comments |
| [Django standards](contributing/standards/django.md) | Where code lives, and when a new abstraction is worth adding |

## Design philosophy

1. **Configuration-driven** — layout and behavior are controlled from `settings.MVP_CONFIG`,
   in the spirit of pydata-sphinx-theme's layout configuration.
2. **Basic, consistent components** — components expose a small attribute API. django-mvp
   is deliberately *not* a highly-customizable component framework: if you need more than
   the attributes offer, override the component's template in your project.
3. **Template overrides are the extension point** — drop a template at the same path in
   your project to replace any packaged component.
4. **Optional packages stay optional** — code that builds on an optional third-party
   package imports it only in its own module, as the htmx mixins in `mvp.views.htmx` do, or
   lives in a package of its own, as the django-tables2 table page does in django-mvp-tables.
