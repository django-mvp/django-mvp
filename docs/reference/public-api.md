# Public API

Everything listed on this page is what a project, or a package built on django-mvp, can rely on
across releases. A change to one of these names, or one of the blocks, settings keys or events
below, is a change to the public API: it is announced in the changelog, and a removal waits one
minor release after the name is deprecated.

A name that is not on this page is internal, whatever its spelling. It can change in any
release, so import it from a package of your own at your own risk. A test imports every Python
name listed here, loads every template and every tag, and looks for every check ID, event and
setting, so a removal fails the build.

## Python names

Each module defines `__all__` with exactly the names listed under it.

### `mvp`

- `__version__`: the installed version of django-mvp.

### `mvp.config`

- `MVP_CONFIG`: the merged configuration, one dict object for the life of the process.
- `packaged_defaults`: returns the packaged defaults, before a project's `MVP_CONFIG` is merged in.
- `get_config`: returns the live configuration. Read it here rather than copying it.
- `reload`: rebuilds the configuration from `packaged_defaults()` and `settings.MVP_CONFIG`.

### `mvp.context_processors`

- `mvp_config`: the context processor that puts the configuration in every template as `mvp_config`.

### `mvp.views`

The concrete views, the values their settings take, and the error handlers.

- `AccountCenterView`
- `InlineFormSet`
- `MVPCreateView`
- `MVPDeleteView`
- `MVPDetailView`
- `MVPFormBase`
- `MVPFormView`
- `MVPHomeView`
- `MVPListView`
- `MVPModelFormBase`
- `MVPTemplateView`
- `MVPUpdateView`
- `PageWidth`
- `bad_request`
- `not_found`
- `permission_denied`
- `server_error`

### `mvp.views.base`

- `BaseTemplateNameMixin`: picks the packaged page template for a view.
- `ModelInfoMixin`: gives a view the model's names and labels.
- `PageMixin`: the page's title, breadcrumbs, width and side panel.
- `PageWidth`: the values a page's width takes.

### `mvp.views.detail`

- `CRUDDirectoryMixin`: the links to a record's list, detail, create, update and delete pages.
- `MVPDetailView`: a record's page.
- `PageObjectMixin`: a page about one object.

### `mvp.views.edit`

- `MVPCreateView`, `MVPUpdateView`, `MVPDeleteView`: the record forms.
- `MVPFormBase`, `MVPModelFormBase`, `MVPFormView`: the bases the forms share, and the form page without a model.
- `NextURLMixin`: where a form sends the person after it is saved.
- `RelatedRecords`: the records a delete would take with it.

### `mvp.views.error`

- `bad_request`, `not_found`, `permission_denied`, `server_error`: the error handlers.

### `mvp.views.extra`

- `MVPHomeView`, `MVPTemplateView`: a home page and a plain template page in the shell.

### `mvp.views.htmx`

Needs `pip install 'django-mvp[htmx]'`.

- `HtmxMixin`, `HtmxFormMixin`: htmx-aware form views.

### `mvp.views.inline`

- `InlineFormSet`: one related set of rows on a record's form.
- `InlinesMixin`: puts those sets on a form view.

### `mvp.views.list`

- `MVPListView`: a list page.
- `MVPListViewMixin`: the list page's behaviour, for composing with another view.
- `FilterContextMixin`: the filter toolbar's state, also in `mvp.filtering`.

### `mvp.views.preferences`

- `AccountPreferencesView`: the Account Center's preferences page.
- `set_language`: the view the language switcher posts to.

### `mvp.views.account`

- `AccountCenterApp`: the account area as a mounted app.
- `AccountCenterView`: the Account Center's first page.
- `account_center`: the Account Center mounted app a project includes.
- `SignInView`, `SignOutView`: the packaged sign-in and sign-out pages.

### `mvp.filtering`

- `FilterContextMixin`: reads a django-filter filterset and its layout and describes the toolbar, the panel and the summary. Needs no list view.
- `FilterPlacement`: where a layout puts every field of a filterset.

### `mvp.filters`

- `SearchFilter`, `SortFilter`: the filters a list view's filterset declares its search and sort with.

### `mvp.fixtures`

Registered as a pytest plugin.

- `beautiful_soup`: returns the `BeautifulSoup` class, or raises with the install command.
- `cotton_render`, `cotton_render_soup`, `cotton_render_string`, `cotton_render_string_soup`: the fixtures that render a component or a string.

### `mvp.forms`

- `DeleteConfirmForm`: the form a delete page posts.

### `mvp.menus`

- `AppMenu`, `AccountCenterMenu`: the sidebar's menu and the Account Center's.
- `AccountMenu`, `MenuCollapse`, `MenuGroup`: the menu classes the shell draws.

### `mvp.middleware`

- `PreferencesMiddleware`: puts a person's preferences on the request.

### `mvp.models`

- `PreferencesMixin`: the mixin a user model takes to hold preferences.

### `mvp.mounted`

- `mount`: declares a mounted app for a project's URLconf.
- `MountedApp`, `MountedShell`: what `mount` takes and what a mounted page's shell is. `MountedApp.sitemap` is the app's sitemap for `sitemap.xml`.

### `mvp.ordering`

- `InvalidOrder`, `save_order`: saving the order a person put a list in.

### `mvp.preferences`

- `LocalePreferences`: the preferences group for language and time zone.

### `mvp.renderers`

- `LocalNavigationRenderer`, `SidebarRenderer`: the renderers the sidebar's menus use.

### `mvp.site_settings`

- `SiteSettings`: the base of a project's site settings, one record per site.
- `SiteSettingsAdmin`: the admin for a subclass of it.
- `get_site_settings`: the current site's record of the model `MVP_CONFIG["site_settings"]` names.

### `mvp.seo`

- `register`, `registry`: add a sitemap to `sitemap.xml`, and the sitemaps added.
- `sitemaps`: every sitemap `sitemap.xml` lists for a request.
- `robots_txt`, `sitemap`: the views that serve `robots.txt` and `sitemap.xml`.

### `mvp.search.kinds`

- `Result`, `Group`: what a search returns.
- `Kind`, `FunctionKind`: a kind of result and the kind built from a function.

### `mvp.search.model_kind`

- `ModelKind`: a kind built from an indexed model.

### `mvp.search.registry`

- `SearchRegistry`: the set of kinds a site searches.
- `default_registry`: the site's registry.
- `register`, `registered`: add a kind to it, and list them.
- `normalise_query`: the cleaned form of a search query.

### `mvp.search.search`

- `search`: runs a search from Python.

### `mvp.utils`

- `app_is_installed`, `model_label`, `reverse_or_none`, `site_name`: helpers for templates and views.
- `action_tags`, `message_action`: give a Django message one action, and read it back.
- `BS5_ICONS`: the packaged icon names, for a project's `EASY_ICONS` packs.

### `mvp.warnings`

- `MVPDeprecationWarning`: the warning for a setting or name that no longer has an effect.

### `mvp.email.brand`

- `EmailBrand`: the colours and logo an HTML email is drawn in.
- `Palette`, `ThemeReader`, `BrandProblem`, `UnresolvedReference`: a theme's colours, the reader that finds them, and the problems it reports.

### `mvp.management.commands.mvp_tailwind`

- `app_stylesheets`, `write_apps_file`: finding the installed apps' stylesheets and writing the file a project's own build reads.

## Templates

A project overrides a template by placing one at the same path. Each template below lists the
blocks a child template may fill.

- `base.html`: the project's own base. Extends `mvp/base.html` and has no blocks of its own.
- `mvp/base.html`: the application shell. Blocks `head`, `head.title`, `title`, `styles`, `announcement`, `app`, `app.header`, `app.navbar`, `app.navbar.start`, `app.breadcrumbs`, `app.navbar.center`, `app.navbar.end`, `app.header.tray`, `app.header.below`, `app.sidebar`, `app.sidebar.header`, `app.sidebar.body`, `app.sidebar.footer`, `app.main`, `content`, `app.messages`, `app.secondary_sidebar`, `app.footer`, `app.dock`, `extra_js`.
- `page_view.html`: every page. Blocks `title`, `content`, `page.header`, `page.content-wrapper`, `page.side`, `page.title`, `page.eyebrow`, `page.heading`, `page.lead`, `page.info`, `page.actions`, `page.content`, `page.footer`.
- `list_view.html`: a list page. Blocks `page.toolbar`, `page.filters`, `page.controls`, `page.refinements`, `page.summary`, `page.results`, `page.empty`, `page.pagination`, `extra_js`, and those of `page_view.html`.
- `detail_view.html`: a record's page. Blocks `page.actions`, `page.content`.
- `form_view.html`: a form page. Blocks `head`, `before_form`, `formset`, `actions`, `after_form`, `extra_js`, and those of `page_view.html`.
- `delete_view.html`: a delete page. Blocks `before_form`, `actions`, `extra_js`.
- `mvp/dashboard.html`: a page of cards. Blocks `page.content`.
- `mvp/landing.html`: a front page. Blocks `page.hero`, `page.content-wrapper`, `page.content`, `page.footer`.
- `mvp/entrance.html`: sign-in and similar pages in the shell. Blocks `content`, `entrance`.
- `mvp/error_base.html`: the base of the error pages. Blocks `head.title`, `title`, `app`, `error_code`, `heading`, `description`, `actions`.
- `mvp/partial.html`: a page body without the shell. Blocks `head.title`, `title`, `content`.
- `mvp/placeholder_view.html`: a page that is not built yet. Blocks `page.content`.
- `400.html`: the bad request page. Blocks `title`, `error_code`, `heading`, `description`.
- `403.html`: the permission denied page. Blocks `title`, `error_code`, `heading`, `description`.
- `404.html`: the not found page. Blocks `title`, `error_code`, `heading`, `description`.
- `500.html`: the server error page. Blocks `title`, `error_code`, `heading`, `description`, `actions`.
- `mvp/seo/robots.txt`: the `robots.txt` file. No blocks; it gets `disallow`, `allow` and `sitemap_url`.

## Components

Every Cotton component under the `mvp.` prefix, and the basic components from daisy-cotton the
shell uses, is public with its name and attributes: [Components](../components.md) lists them. A
component's attributes and slots are its API; its markup is not.

## Template tags and filters

Load a library on its own, or load `mvp`, which carries every tag and filter of the others
except `mvp_email`.

### `{% load mvp %}`

Tags: `breakpoint_px`, `resolve_attr`, `slot_exists`, `in_section`, `without_attrs`.

Filters: `app_is_installed`, `message_action`, `root_attr`, `slot_has_focusable`, `slot_is_empty`, `theme_choices`.

### `{% load mvp_brand %}`

Tags: `avatar_url`, `icon_url`, `logo_url`.

### `{% load mvp_formsets %}`

Filters: `any_multipart`, `as_crispy_cell`, `as_crispy_layout`, `formset_columns`, `formset_grid_style`, `formset_label`, `formset_row_keeps_order`, `formset_row_label`, `formset_rows`.

### `{% load mvp_list %}`

Tags: `page_querystring`, `render_list_item`, `search_kinds`.

Filters: `dialog_attrs`, `single_main_action`.

### `{% load mvp_filtering %}`

Tags: `mvp_filter_layout`.

### `{% load mvp_email %}`

Tags: `email_brand`, `email_inline`, `email_site_name`, `email_url`.

`show_code`, `nrange` and `unescape_html` are in the libraries but are not public: they serve the
demo's documentation pages and the message component.

## Settings keys

Every key of the project's MVP_CONFIG setting, as [Configuration](../configuration.md) describes it.

- `view_names`, `view_names.list`, `view_names.detail`, `view_names.create`, `view_names.update`, `view_names.delete`
- `brand`, `brand.avatar_resolver`, `brand.logo_resolver`, `brand.icon_resolver`
- `theme`, `theme.default`, `theme.dark`, `theme.choices`
- `layout`, `layout.view`, `layout.sidebar`, `layout.secondary_sidebar`, `layout.navbar`
- `search`, `search.kinds`
- `icon_stylesheet`, `site_name`, `short_name`, `pwa`
- `seo`, `site_settings`

## System checks

The IDs the package's checks report: `mvp.E001`, `mvp.E002`, `mvp.E004`, `mvp.E005`, `mvp.E006`, `mvp.E007`, `mvp.E008`, `mvp.E009`, `mvp.E010`, `mvp.E011`, `mvp.E012`, `mvp.E023`, `mvp.E024`, `mvp.W001`, `mvp.W002`, `mvp.W003`, `mvp.W004`, `mvp.W005`, `mvp.W006`, `mvp.W007`.

## JavaScript events and data attributes

Events the bundled script dispatches on `document` or an element, which a project may listen
for: `mvp:installable`, `mvp:installed`, `mvp:reorder-start`, `mvp:reorder-end`.

Data attributes a project's own markup may carry or read: `data-mvp-row-main` (a list row's main action), `data-mvp-toolbar-field` (a field the filter toolbar draws), `data-mvp-reorder` and the `data-mvp-reorder-*` attributes of [Reorder a list](../reorder.md), and the sidebar's `data-mvp-breakpoint` and `data-mvp-collapse`.

## CSS custom properties

- `--mvp-header-height`: the room a header that stays in place takes. It is deprecated: read the layout's `--mvpl-header-h`.
