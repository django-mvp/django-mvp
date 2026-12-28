# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

<!-- scriv-insert-here -->

## [v0.54.0] - 2026-12-28

### Added

- `manage.py check` now reports a project that is missing what django-mvp needs, and each message names the line to add: an app that is not installed (`mvp.E014`: `django_cotton`, `easy_icons`, `flex_menu`, `mvp_layout`), the `mvp_config` and `request` context processors (`mvp.E015`), `EASY_ICONS["default"]` (`mvp.E016`) and `FLEX_MENUS["renderers"]["sidebar"]` (`mvp.E017`). A missing `crispy_forms` or `mvp_forms` (`mvp.W011`) and a crispy template pack that is not `daisyui` (`mvp.W012`) are warnings, because only the pages that draw a form need them, so a project without such pages still passes. Before, each of these passed the check and failed only when a page loaded, or, for a missing `django_cotton`, drew raw `<c-…>` tags with no error.
- A misspelled `MVP_CONFIG` key is now a warning that names the closest known key (`mvp.W008`), and a value of the wrong shape is an error naming its exact path (`mvp.E019`). A section given as text, such as `"sidebar": "icons"`, no longer crashes `manage.py check`. A resolver path that does not import (`mvp.E020`), a navbar widget with no component (`mvp.E021`) and an installable-app setting that is not a dict with a `theme_color` (`mvp.E022`) are errors, and installable-app images that are not in static files are a warning that names `mvp_pwa_icons` (`mvp.W009`).
- A URL pattern that serves a create, update or delete view with no access mixin, on a project without Django's `LoginRequiredMiddleware`, is a warning (`mvp.W010`). A view that is open on purpose takes `@login_not_required`. These views have no access control of their own, like Django's.
- `docs/troubleshooting.md` lists every check ID in one table and has a "First run" section keyed by the error text a new project meets.

- `mvp.config.get_config()` returns the merged configuration, `mvp.config.packaged_defaults()` returns the packaged values, and `mvp.config.reload()` rebuilds the configuration from them and `settings.MVP_CONFIG`. `override_settings(MVP_CONFIG=...)` now changes the configuration for the duration of a test and restores it after. `MVP_CONFIG` is still the same dict, so existing imports keep working.

- `docs/reference/public-api.md` lists what a project, or a package built on django-mvp, can rely on across releases: Python names by module, templates and their blocks, template tags and filters, `MVP_CONFIG` keys, system check IDs, JavaScript events and data attributes. Every public module defines `__all__`, and a test imports each listed name and loads each listed template, so a removal fails the build.

### Changed

- Page titles, breadcrumbs, set headings and the delete page's related-record headings name a model the same way: its `verbose_name` with the first letter capitalised, through the new `mvp.utils.model_label()`. A multi-word name that was title-cased ("Order Lines") now reads "Order lines", and a name whose first word has a capital of its own ("iPhone case") is left as written. The inline row-set heading is capitalised whether the formset filter or `InlineFormSet.get_title()` supplies it.

- Behaviour bound to the page's own markup starts through `onPage()` (on load and after every body swap) or `onContent()` (for every piece of new content htmx brings in), registered in `assets/js/index.js`, so a new module cannot work on first load and stop after the first sidebar click. `assets/js/dropdown.js` exports `upgradeDropdowns()` in place of `startDropdowns()`, and the row and breadcrumb components no longer upgrade dropdowns themselves.

- Typing `/` no longer opens the site search. A single-character shortcut that cannot be turned off fails WCAG 2.2 success criterion 2.1.4, and speech input and a browser's quick find opened the dialog by accident. Ctrl K and ⌘ K still open it.

- A two-finger swipe on a trackpad over a list row only reveals the row's buttons. It no longer runs the row's main action, which could delete a record from a sideways flick with nothing to cancel on, and it no longer blocks the browser's back and forward gesture over a list.

- The search check for a kind name with nothing registered under it is now `mvp.E013`. It shared `mvp.E004` with the missing `object_preferences` app, so silencing one silenced the other. A project that silenced `mvp.E004` for the search should list `mvp.E013` instead.
- The error for a project still on Django's `auth.User` says that `AUTH_USER_MODEL` is `auth.User` and must be pointed at a user model that includes `PreferencesMixin`, before the first `migrate`.
- The development sign-in page tells people to install django-mvp-accounts, which replaces the archived django-accounts-center.

- `CRUDDirectoryMixin.crud_views` reads `MVP_CONFIG["view_names"]` when a view needs it, instead of once when the module loads. A view that sets `crud_views` itself is unchanged.

- The template tags are split by subject. `{% load mvp_brand %}` carries `avatar_url`, `logo_url` and `icon_url`; `{% load mvp_formsets %}` the formset tags and filters; `{% load mvp_list %}` the list-row, paging, search-kind and page-info tags; `{% load mvp_filtering %}` `mvp_filter_layout`; `{% load mvp_docs %}` `show_code` and `nrange`. `{% load mvp %}` still carries all of them, so no template changes. Python code that imported one of these functions from `mvp.templatetags.mvp` imports it from the new module.

- The filter toolbar engine, `FilterContextMixin` and `FilterPlacement`, is in `mvp.filtering`, so a page that is not a list view can use it. `from mvp.views.list import FilterContextMixin` still works; `FilterPlacement` is imported from `mvp.filtering`.

- The header's height is measured by the layout alone. Sticky side panels and anchor scrolling read the layout's `--mvpl-header-h` instead of a second measurement of the same header. `--mvp-header-height` is kept for one minor release as the same value for a header that stays in place and `0px` for one that does not; read `--mvpl-header-h` in new code. Before the layout's script has run the value is `0px`, where it was `4rem`.

- django-htmx is an optional extra, `django-mvp[htmx]`, and importing `mvp.views.htmx` without it raises `ImproperlyConfigured` that names `pip install 'django-mvp[htmx]'`. The htmx view mixins tell an htmx request by its `HX-Request` header, as the list page does, so `django_htmx.middleware.HtmxMiddleware` is no longer needed for them.

- `mvp.fixtures.beautiful_soup` is the public name of the helper that returns the `BeautifulSoup` class. It was `_beautiful_soup`, which still works but warns and is removed in the next minor release.

- Tested with daisy-cotton 0.4.1, django-easy-icons 0.7.1, django-flex-menus 0.4.8, django-mvp-layout 0.4.2 and django-object-preferences 0.3.3.

### Removed

- **Breaking:** the `layout.sidebar.subtitle` setting and the `subtitle` slot of the sidebar header, added in v0.53.0. A project that needs more in the sidebar header than the site's mark, the collapse toggle and the header's actions overrides `templates/cotton/app/sidebar/header.html`.

- The `responsive` and `variation` template tags no longer come from `{% load mvp %}`. `{% load daisy_cotton %}` provides tags with the same names and the same arguments, so a template that used them from `mvp` changes only its load line. `responsive` there accepts only the breakpoint names (`sm`, `md`, `lg`, `xl`, `2xl`) where the removed one accepted any text.

### Fixed

- In a mail client using a dark colour scheme, branded email no longer shows the django-mvp logo once a project has added its own. The package's dark logo is used only when the project supplies a dark logo or its light logo is also the package's.
- `mvp_email_logos` no longer draws the package's dark logo into a project that has only its own light logo, and `mvp.W004` now also warns when a project's own `brand/logo_dark.svg` has no dark email PNG of its own.

- A mounted app whose URL module is also included the ordinary way, for example `path("again/", include("pkg.urls"))` beside `mount("mounted/", app)`, served every page under the second prefix with no access check and no warning. `manage.py check` now reports each such include as warning `mvp.W007`, and `docs/mounted-apps.md` says the app's check guards only the mounted route.
- Mounting an app that declares no `menu` made every page of the site that no mount serves fail with `AttributeError: 'NoneType' object has no attribute 'process'`. Such an app now claims no pages, and pages outside it draw the application menu.

- Opening a delete page no longer loads every record a delete would remove. Without `show_related_objects` it loads none of them, and with it the page counts each group and loads only the rows it lists. A blocked delete's POST collects the cascade once instead of twice.

- A `success_url` of `"list"`, `"detail"` or another shorthand now redirects to that page on every create, update and delete view, whether or not `show_list_action` or its siblings are set. Before, with the flags at their defaults, an update view redirected to the bare word `list` (a 404) and a delete view failed with an error instead of returning to the list. A shorthand whose URL is not registered raises `NoReverseMatch` naming the URL to register, and a `success_url` with no `/` that is not a shorthand now raises `ImproperlyConfigured` instead of redirecting to the bare word.
- A `success_url` path such as `"/products/{id}/"` is filled in from the record's fields, as Django does, instead of redirecting to `/products/%7Bid%7D/`.
- "Save & continue" goes to the list and "Save & continue editing" to the edit page whether or not the view draws the matching links. A form with no model draws a single save button instead of two that did the same thing.

- The `next` and `back` return addresses are now checked by one rule. Before, `?back=list` was accepted as a relative path while `?next=list` was refused. A view can allow a second host with Django's `success_url_allowed_hosts`, and a refused address is logged at debug level whether or not `DEBUG` is on.

- The "Add" dialog on a list page returns to the list, with its search, filters and page, after the record is saved. Before, it took the visitor to the new record's page, or failed with a server error when the model has no `get_absolute_url()`.
- A list page whose address names a page that does not exist (past the last page, `0`, or not a number) shows the nearest page instead of a "not found" error.
- A list declared with `queryset` and no `model` renders instead of raising `AttributeError`.
- A list item template can read `request`, `user` and `{% csrf_token %}`, and anything a context processor adds. Before, all of them were empty.

- The list page's "Add" dialog title is translatable as `Add %(verbose_name)s`.

- After moving between pages with the boosted sidebar, the filter row's button on a phone opens the row on every tap. The list page's script used to be loaded again on each visit and its listeners piled up, so the button flipped the row twice and did nothing on every second visit. It is now part of the bundled script and starts once.
- A list's filter and sort dropdowns keep their top-layer positioning and their `aria-expanded` state after a filter, sort or page change. They were upgraded only on a full page load or a body swap, and the list region's swap replaced them with plain ones.
- Scroller fades are set again for content a swap brings in.

- An htmx request that changes something, such as a list row action with `hx-post` outside a form, is no longer refused with `403 Forbidden (CSRF token missing.)`. `mvp/base.html` writes a `<meta name="csrf-token">`, and the bundled script sends it as `X-CSRFToken` on every non-GET htmx request to the same site. The reorderable list uses the same header instead of its own copy.

- `<c-mvp.scroller>` whose items cannot take focus (plain chips or text) is now a tab stop with `role="region"` and an accessible name (a translatable default, or the `aria-label` you give it), so a keyboard user can scroll it, as ADR 0013 asks of every scrollable region. A row of buttons or links is unchanged.

- Page titles no longer end in a bare `|`, and the brand, the sidebar's back link, the search field and the installed app's title name the site, when `django.contrib.sites.middleware.CurrentSiteMiddleware` is not installed. The context processor now provides `site_name`: `MVP_CONFIG["site_name"]`, else the current site's name, else the request's host.

- A screen reader or voice-control user hears the site's name on the logo link, not "Home", and hears a sidebar entry's badge (such as "3 new") with its label. The header and sidebar logo links and the sidebar entries no longer set an `aria-label` over their content, the brand icon's text alternative is empty beside the site name, the icon rail hides labels out of sight with a style rule instead of `display: none`, and the account button is named "Account menu for" the person's name.

- Sharing a page whose address has two or more query parameters, or whose title contains `&`, `'` or `"`, sends the right address and text. The share menu's default address and title were HTML-escaped before being URL-encoded, so the second parameter arrived as `amp;b`.

- A project with a folder called `mvp` on its Python path starts again. `mvp` is now a regular package, so Django no longer finds two locations for the app. `mvp.__version__` holds the installed version.

- The styled 500 page renders without the project's context processors and falls back to a bare response on any error, so it still appears while the database is down. A context processor that raises no longer turns it into the server's own error page.
- The logo, icon and avatar resolvers handle a mistake the same way. A resolver that raises is logged with its traceback and, with `DEBUG` off, the page draws without the image; with `DEBUG` on the error is raised again. Before, a logo or icon resolver hid every error silently and an avatar resolver broke every page that drew the sidebar's account button.
- The stylesheet is rebuilt from the current templates.

- A formset row whose form helper sets a layout shows each field's error message and red border again, and its own error summary once, above its fields. Before, a person who submitted such a row with a mistake got it back with no message and no sign of which field was wrong.

### Security

- Links and logos in branded email now use the domain of the `Site` that `SITE_ID` names, instead of the host of the request being answered. An email sent while answering a request with a forged `Host` header, such as an invitation or a sign-in code, no longer links to that host. The request's host is used only when the project has no `Site` with a domain.

- The delete page names the records that block a delete, and the ones a delete would remove, only for models the person has the `view` permission on. For every other model it shows how many there are. Override `can_view_related()`, `filter_related_objects()` and `get_protected_display()` on `MVPDeleteView` to follow your own scoping, such as the owner of a record. These lists do not follow the view's `get_queryset()`.

- A model kind in the site search now matches the query only against the fields named in its new `search_fields` attribute, which defaults to every field the model indexes. Before, a visitor could find out what a field they are never shown contains by searching for a guess. `docs/developer/search.md` explains that every listed field is matched, so a field a kind's audience must not probe has to be left out of it.
- A model kind whose `get_queryset()` returns records of a different model now raises `ImproperlyConfigured`, instead of showing the records of its own model whose primary keys match. A proxy of the model is accepted.

### Documentation

- `CONTRIBUTING.md` has a "What we accept" section. It says which changes are welcome straight away, which need an issue with the `ready` label before any code is written, what the package configures and what a project does itself, and when an issue or pull request is closed.

## [v0.53.0] - 2026-12-22

### Added

- The sidebar header draws a control under the site's name, outside the link home. Name a Cotton component in `layout.sidebar.subtitle`, or fill the header's `subtitle` slot, so a project no longer copies the header template to put a menu button there. With neither, nothing extra is drawn.

### Changed

- CI no longer runs on draft pull requests, and a change that only touches documentation skips the test suite. The required checks keep their names and report as passed. A failing test run on `main` opens a "Tests failing on main" issue, and changes are recorded as files in `changelog.d/`.

- **Breaking:** every page title is drawn in one layout: the heading with the info icon beside it and the page's actions at the end of its row at every width, and the lead across the full width below. It is the layout list pages already drew. Page, form, detail and delete pages, whose actions sat under the lead on a phone, now keep them on the heading's row. A project that wants its titles drawn differently overrides the `page.title` block of a page template, or `templates/cotton/mvp/page/title/index.html` for every page ([ADR 0052](docs/adr/0052-every-page-title-is-drawn-in-one-layout.md)).
- **Breaking:** a project that still sets `MVP_CONFIG["page_title"]["layout"]` gets an `MVPDeprecationWarning` naming the template to override, and the setting has no effect.

### Removed

- **Breaking:** the `default`, `inline`, `centred` and `compact` title layout components under `cotton/mvp/page/title/`, and the `layout` and `inline_actions` attributes of `<c-mvp.page.title>`.
- **Breaking:** `page_title_layout`, `get_page_title_layout()` and `page_type` on the views, and the `title_layout` key of the `page` context.
- **Breaking:** the `title_layout_component` template filter and `mvp.utils.title_layout_component()`, `mvp.utils.TITLE_LAYOUTS`, and the `mvp.E003` system check.
- **Breaking:** `mvp.playground.TITLE_LAYOUTS` and the title layout field of `PageSettings`.
- The layout picker on the demo's Page layout page.

## [v0.52.1] - 2026-12-21

### Fixed

- A page reached from a boosted sidebar (`MVP_CONFIG["layout"]["sidebar"]["boost"]`) now gets the stylesheets, scripts and meta tags in its own `<head>`. htmx's head-support extension is bundled in `django-mvp.js`, and the sidebar enables it whenever it is boosted, so the new page's head is merged into the current one rather than dropped. A site that boosts other links can enable it with `hx-ext="head-support"` beside its own `hx-boost` without shipping a copy. A boosted or htmx request from anywhere that does not enable it leaves the head alone, as before.
- The default 404 page now reads "The page you were looking for isn't here." in place of a sentence that sent every visitor to a dashboard and a search the site may not have.
- A filter change on a list page no longer scrolls the page away from the list. A toolbar pick, Apply or Clear in the filter panel, Clear all or changing page keeps the toolbar and the result count in view, bringing them back under the header if the visitor had scrolled past them. The list region now says `hx-swap="outerHTML show:none"` once and every control inside it inherits it, so a control of your own in an overridden block no longer needs an `hx-swap` to swap the region. htmx of your own inside the region that swaps something else, with no `hx-swap` of its own, now inherits `outerHTML show:none` too; give it its own `hx-swap`.

## [v0.52.0] - 2026-12-14

### Changed

- daisy-cotton 0.4 and django-easy-icons 0.7 are allowed.
- The list page no longer draws a chip under the toolbar for each applied search and filter. The count row holds the count, the chosen sort and "Clear all", which is now shown whenever a search or a filter is applied rather than from two. `<c-mvp.page.list.refinements>` is still shipped: a project that wants the chips adds it in the `page.refinements` block, as "Adding the chips back" in the list page docs shows.
- On a phone the filter button shows a dot on its corner while any filter in its row is set, as a toolbar dropdown's button does, in place of a count. A screen reader hears "Filters, some set".
- From 48rem the toolbar's search is 18rem wide and narrows to 12rem before the filter row has to scroll.
- **Breaking:** the development sign-in and sign-out pages at `account_login` and `account_logout` now stand down when [django-mvp-accounts](https://github.com/django-mvp/django-mvp-accounts) (`mvp_accounts`) is installed, rather than when django-allauth's `allauth.account` is. A project that installs django-allauth without django-mvp-accounts now gets both packages' pages under the same two names, and `reverse()` and the request can reach different ones. Install django-mvp-accounts, or leave `mvp.urls` out of the project's URLconf.
- django-allauth is no longer a development dependency, and the test suite no longer installs it.

## [v0.51.0] - 2026-12-13

### Added

- A list page takes where every filter goes from the crispy layout of its filterset's form. A top-level `ToolbarInline` or `ToolbarDropdown` is a toolbar item; everything else in the layout is the filter panel's, arranged as the layout arranges it, followed by every field the layout never names. The search and the sort keep their places. A view whose filterset has no form of its own sets `filter_layout`, and `toolbar_collapsible` and `toolbar_wrap` shape the filter row. A field the layout holds twice, or the filterset lacks, raises `ImproperlyConfigured`.
- `{% mvp_filter_layout layout form %}` draws a layout, or one object of it, against the filter form, for a template that overrides `page.filters`. `<c-mvp.page.list.filters.panel>` takes `layout` and `form` to draw a layout in the panel.
- A choice, toggle, checkbox or radio in a `ToolbarInline` applies the filters when it changes, and a text field there applies on Enter.
- `<c-mvp.scroller>`: a row that stays on one line and scrolls sideways with no scroll bar, fading the end or ends that have more to show. `gap` sets the space between its items, `1` to `4`.

### Changed

- The list toolbar is laid out in rows. On a phone the search, the sort and a filter button share the first row, and the filters sit on a second row that scrolls sideways, closed until the button opens it unless one of its filters is applied. From 48rem it is one row: the search, the filters, then the sort. **More** ends the filter row and opens the filter panel, in place of the Filters button; a list whose filters all go in the panel keeps a Filters button that opens it. `toolbar_collapsible` and `toolbar_wrap` shape the row.
- django-mvp-forms 0.12.0 or later is required (`>=0.12.0,<0.13`), the first release with `ToolbarInline`.
- **Breaking:** `page_info` is a dictionary, and `get_page_info()` returns one. `text` is the explanation, and every other key is passed on to the info dialog's `<c-modal>`: `size` for its width, `placement`, `class`, and so on. `title` replaces the dialog's heading and `id` replaces `pageInfoModal`; the info button opens whichever id the dialog has. The default is `{}`, and a dictionary with no `text` draws no info button. A view that set `page_info` to a string must wrap it, `page_info = {"text": "..."}`, and raises `ImproperlyConfigured` until it does. `<c-mvp.page.info>` takes `info`, the dictionary, in place of `text`.
- **Breaking:** `MVPListView.get_breadcrumbs()` returns the view's `breadcrumbs`, empty by default, so a list page draws no one-step trail that only repeats its title. A project that relied on the one-step trail declares `breadcrumbs` or overrides `get_breadcrumbs()`.
- `<c-mvp.addons.share-dropdown>` opens its choices in a bottom sheet instead of a dropdown, rising from the foot of the screen on a phone and centred on a wider one. Copy link says "Link copied" for two seconds, in the row and to screen readers. Each share sheet gets an id of its own, and `id` sets it.
- A tabular formset row whose form helper sets a layout keeps the column grid from `sm` up, with the remove control in its trailing column.
- The menu dividers in the sidebar and the user menu are daisy-cotton's `<c-menu.divider>`, which assistive technology skips.
- The demo's Layout and theme pages are one group, Look & Feel: App layout, Page layout and Theme. Theme Customization is removed.

### Deprecated

- `toolbar_filters` on a list view. It still works when the filter form has no layout, and warns with `MVPDeprecationWarning`; with a layout it is ignored. Use `ToolbarInline` and `ToolbarDropdown` in the filter form's layout.

### Fixed

- `<c-bottom-sheet>` puts any attribute it does not declare on its `<dialog>`: a `data-` hook, an `x-ref` or an `aria-` attribute written on the component reaches the dialog. The sheet's own `data-mvp-sheet` hooks, `x-data`, `aria-labelledby` and `aria-describedby` always win over a passed one. A new `lang` property puts the language on the title and on the line under it.
- A formset on a page reached by a boosted link can add and remove rows. Its two Alpine components, `mvpFormset` and `mvpFormsetRow`, are built into the bundle, and `mvp/static/js/formset.js` is gone.

### Documentation

- Putting filters in toolbar dropdowns is documented under "Choosing which filters go in the toolbar".
- The list-trail guideline "A page at the top of the site's navigation has no trail" is in the guidelines for a good trail.

### Removed

- The Leaflet stand-ins from the browser tests' setup.

## [v0.50.0] - 2026-12-11

### Added

- An app names a Tailwind stylesheet on its AppConfig with `tailwind_css`, a path relative to the app's directory. `python manage.py mvp_tailwind build` imports the stylesheet of every installed app that names one into the project's build, each once, with the first app in `INSTALLED_APPS` imported last so its rules win a tie. `MvpConfig` names `mvp/tailwind/index.css`, which imports the preset, the playground styles and the utility pack.
- `mvp_tailwind apps` (the default) lists the installed apps that name a stylesheet and writes `_apps.css` beside the entry stylesheet; `build` then runs the Tailwind CLI once and `watch` rebuilds on change. `--minify`, `-i` and `-o` are accepted, and the `MVP_TAILWIND` setting holds the defaults for `input` and `output`. `_apps.css` is rewritten only when its content changes and belongs in `.gitignore`. A named stylesheet that does not exist stops the build and names the app.

### Changed

- **Breaking:** `python manage.py mvp_tailwind` no longer prints a Tailwind entry file, and `--paths` is gone. Write your own entry stylesheet, import `./_apps.css` from it, and run `python manage.py mvp_tailwind build`. The `docs/styling.md` Tier 2 section shows the entry.
- The prebuilt `django-mvp.css` is built by `mvp_tailwind build --minify` from the demo's installed apps. It styles every class the 0.49.0 file styled except `w-44`, which no template, script or installed package writes any more.
- django-mvp-forms 0.11.5 or later is required: it names its own stylesheet, so django-mvp's build no longer lists the classes that package writes.

### Removed

- The hard-coded django-mvp-forms import and class list in the build, and the test that checked them.

## [v0.49.0] - 2026-12-11

### Added

- `mvp.playground` gives a view a settings form for a Configure panel: the fields `Choice`, `Toggle`, `Text` and `Number`, each aimed at one setting of the view, `PlaygroundForm` to group them under headings, and `PageSettings`, a ready-made form with the title settings and the page size. `TITLE_LAYOUTS` and `PAGE_WIDTHS` list the choices for the title layout and the size. See the [playgrounds guide](docs/developer/playground.md).
- `PlaygroundMixin` applies the values a reader sends to a view before it reads its settings, works out where each setting starts, and keeps the changes in the address and the session. `get_playground_badges()` puts a badge on a choice.
- A view with `PlaygroundMixin` and a `playground_form_class` is drawn with a Configure button and a panel, from `mvp/base.html`, as the Cotton components `<c-mvp.playground.trigger>` and `<c-mvp.playground>`. The page is wrapped in `#mvp-playground-stage`. A view without them is drawn as before.
- The Configure panel redraws the page in place on every change, loads the page in full when a setting needs a script or stylesheet it lacks, closes on Escape, a click outside and its close button (and by a drag down on a phone), and stays open across reloads in the same tab. Its script is in the bundled `django-mvp.js` and its styles in `django-mvp.css`.
- The Configure panel's "In your view" code is the view's class as it runs when pasted: text in double quotes, each setting written once with the value the page uses (a changed value replaces the line of the setting the class declares), and every setting before any method.
- The icon names `configure` and `code`.
- A Configure panel's redraw puts the configuration in the address bar as `set-<field>` values, only those that differ from the view's own, and **Copy link** copies it. A link opened in a new browser draws that configuration. The panel shows the Python for the view as configured, with its imports, and **Copy** copies exactly that. `playground_class_name` names the class, and `mvp.playground.source.python_source()` writes one value. A page title typed into a model form or delete playground keeps its `%`.
- `PageWidth.FILL`, a fifth page size after `NARROW`, `MEDIUM`, `WIDE` and `FULL`. A view with `page_width = PageWidth.FILL` and the default template stretches its content to the bottom of the screen, with no template of its own. It cannot be combined with another size, because it sets the height as well. `PageMixin` puts `page.fill` in the context, `<c-mvp.container>` takes `width="fill"`, and a filling container lays its content out as a column. The demo's Full-page Map page uses it.
- `page_title = False` draws no title at all: no heading, eyebrow, lead, info button or actions, and the browser tab's title draws nothing for it. A list, detail, form, update or delete page's breadcrumb trail still ends with a step, named for the model's plural name, the object, "Edit" or "Delete".

### Changed

- A list filter with a widget of the developer's own is drawn in the panel of django-mvp-forms' toolbar dropdown instead of inline at a fixed width: a button the size of the toolbar's other buttons, a dot on it while a value is set, Clear and Apply in the panel, and a sheet across the foot of the screen on a phone. It applies on Apply, or when the panel closes with a changed value. `django-mvp-forms` is required at `>=0.11.4`.
- **Breaking for templates:** the Add button on a list page is drawn at the end of the title's row, in the title's `actions` slot, and no longer in the toolbar. A template that fills the `page.actions` block of `list_view.html` now fills the title's actions, and a list with no filters or toolbar still has Add. The empty state still offers to add a record.
- The page lead runs to 80 characters (`max-w-[80ch]`) in the default, inline and centred title layouts, instead of 65.
- The demo is rebuilt on page playgrounds: one page each for a basic page, a list, a form, a detail page and a delete page, every configuration drawn from its Configure panel. The sidebar has a "Basic Pages" group (Basic page, List page, Form page, Delete page) and a "Built-in Pages" group (Install this app, Error Pages). The detail playground has no sidebar item and stays at `/playground/detail/`. The Page Title page's links to the other page types open the playgrounds at the chosen layout.
- In the demo, clicking anywhere on a product card, or on View, opens that product's page, and the card's delete button still works.

### Removed

- The demo's Full-page Map page, and the list, form and delete pages the playgrounds replace: the toolbar-filters-only, panel-only, many-pages, empty and plain product lists, Multiple Row Sets and Complex Form. The demo's `?title_layout=` query is gone with them. Use `?set-page_title_layout=` on a playground.

### Fixed

- The prebuilt stylesheet carries every utility the django-mvp-forms toolbar dropdown's templates use (`open:flex`, `max-sm:block`, `max-sm:min-h-11`, `max-sm:px-5`, `*:last:mb-0`, `[&_fieldset:last-of-type]:mb-0`, `h-1.5`, `w-10`, `rounded-[999px]`, `text-[.875rem]`), so a project linking only `django-mvp.css` gets the panel's layout. A test fails by name when a class that package's templates write has no selector in the stylesheet.
- The demo's product card showed placeholder text for a product with a description, and the description for one without.

## [v0.48.0] - 2026-12-09

### Added

- A `MenuCollapse` given a `view_name` or `url` is a link to a page of its own, with a toggle in the same row that shows or hides the pages under it. The toggle is a button with `aria-expanded` and `aria-controls`. The section is open on its own page and on any page under it, and its row is highlighted only on its own page. Pressing the toggle never turns the row the colour of the current page. Sections nest to any depth, and on the icon rail a linked section's icon opens its page and its pages show in a fly-out. See Sections that link to a page in the navigation guide.
- `<c-app.sidebar.label>` draws an entry's icon and label in the sidebar menu, for linked and unlinked sections alike.
- `AccountCenterMenu` keeps its entries in an order of sections: the landing page first, then `personal` with no heading, then `access` ("Access"), `integrations` ("Integrations") and `account` ("Account"). Name the section when you add an entry, as in `AccountCenterMenu.append(entry, section="access")`, and it goes at the end of that section, under its heading, whatever else is installed. `append`, `extend`, `insert` and `insert_after` all take `section`. An entry added without one goes in `personal`. The "Preferences" entry is in `personal`. A project adds sections of its own with `AccountCenterMenu.add_section("subscription", "Subscription")`, which goes in front of `account` unless given `before=` or `after=`. See Where the entry appears in the Account Center guide.
- The demo's Account Center has placeholder pages in every section of its menu, so the sections can be seen in the sidebar.
- `MountedApp` takes an optional `description`: one short, translatable sentence saying what the app is for, set as a class attribute or passed when the instance is created, like `name`. Anything that lists or describes mounted apps can show it. It is empty by default, and an app that leaves it unset behaves as before. See the attribute table in the mounted apps guide.

### Removed

- **Breaking:** the mobile dock is gone. `MobileFooterMenu`, `DockMenu`, `MobileFooterNavRenderer`, the `"dock"` entry in `FLEX_MENUS["renderers"]`, `cotton/app/dock.html`, the `menus/dock/` templates, `<c-mvp.dock.item>`, `layout.dock` in `MVP_CONFIG` and the `mvp-dock-bg` class are removed. The shell draws no dock, and `{% block app.dock %}` is empty for a project to fill with daisy-cotton's `<c-dock>`. See Adding a dock in the navigation guide. A project that listed the `"dock"` renderer or appended to `MobileFooterMenu` should drop both and declare its dock in that block.

### Changed

- django-flex-menus 0.4.7 or later is required. It allows a menu item to have a link and children, which a linked `MenuCollapse` needs.
- The demo's Layout and Components headings link to their own pages, so their "App" and "Overview" entries are gone.
- `layout.navbar.mobile.sidebar_toggle` now defaults to `True`: the header's toggle is the only way to open the sidebar below the breakpoint now that the shell draws no dock. A project whose own dock carries a sidebar toggle sets it to `False`.

### Fixed

- On the icon rail, a section's fly-out no longer closes while the pointer moves onto it across the sidebar's resize handle. The sidebar is drawn above the handle while a fly-out shows.
- A list row's actions menu uses normal-size items in the mouse dropdown. It uses large items only when it sits in the bottom sheet on a touch screen.

## [v0.47.0] - 2026-12-08

### Added

- `{% block app.header.below %}` in the base template: an empty block that fills the header's `below` slot, so a page can put a full-width strip under the navbar without restating the whole `app.header` block. The navbar keeps its padding. See A strip under the navbar in the layout guide.

## [v0.46.0] - 2026-12-05

### Added

- `<c-nav-picker>`: a search over links that a server finds, built from three parts you place yourself: `<c-nav-picker.search>`, `<c-nav-picker.menu>` and `<c-nav-picker.show-more>`. It asks its `url` as the person types, and once with no words when the page loads, and lists the answer. The parts work apart inside it, for example in the end slot, body and footer of a card. See Nav picker in the components guide.
- `<c-title>`: an icon, the title and anything after it, such as a badge. The card's and the dialog's headers and the bottom sheet's head draw their titles with it, so they look the same. A dialog's and a bottom sheet's title are now semibold at the card title's size.
- `<c-toolbar>`: a row with one group at the start and one at the end, for anything. See Toolbars in the components guide.

### Changed

- The header's default actions are now `mvp.actions.theme-cycle`, one button that steps through light, dark and automatic, and `mvp.actions.language-switcher-modal`, a globe button that opens a dialog of languages. They replace `mvp.actions.theme-controller` and `mvp.actions.language-switcher`, which stay available: list them in `layout.navbar.actions` to keep the toggle or dropdown.
- **Breaking:** the card's and the dialog's headers and footers are built on a new `<c-toolbar>`, a row with a group at the start and an `end` slot. On `<c-card.header>` and `<c-modal.header>` the `actions` slot is renamed `end`, and the `badges` slot is removed: put its content in the default slot, which draws after the title. The headers and footers are `<div>` elements rather than `<header>` and `<footer>`. `<c-mvp.box.header>` and `<c-mvp.box.footer>` are removed. The headers no longer draw sidebar toggles in a card or dialog with a `view`: a project that wants them writes its own header component.
- A closable dialog's close button is the last thing in its header's end group, after anything you put there, instead of floating in the box's corner. A closable dialog with no header keeps it in the corner.
- The dialog's template moved from `cotton/modal.html` to `cotton/modal/index.html`, beside its parts. django-mvp now requires daisy-cotton 0.3.1 or later, which made the same move.
- **Breaking:** a card that is a link takes `href` and `label` on `<c-card>` instead of `href` on `<c-card.header>`. The card draws one link over its whole surface, named by `label`, and the header's title is plain text. Move `href` from the header to the card and add `label`, usually the title.
- **Breaking:** the card and the dialog are styled with utility classes in their templates. The `mvp-card-*`, `mvp-modal-*` and `mvp-box-layout` classes are removed, and a closable dialog carries a `data-closable` attribute instead of a class. A stylesheet that targeted those classes should target `.mvpl-header`, `.mvpl-body` and `.mvpl-footer`, or pass classes to the parts.
- The language dialog no longer scrolls its grid inside the dialog's body. The body scrolls, so the scrollbar sits at the dialog's edge and the header stays in view.

## [v0.45.5] - 2026-12-04

## [v0.45.4] - 2026-12-03

## [v0.45.3] - 2026-12-03

### Added

- `mvp/base.html` has a `body` portal, `<c-portal name="body" />`, after the `extra_js` block and outside every block. A component sends a dialog there with `<c-portal to="body">` and the page draws it once, at the end of `<body>`. A base template of your own that doesn't extend `mvp/base.html` needs `<c-portal name="body" />` before `</body>`, or those dialogs are dropped.

### Fixed

- The language switcher modal and the site search dialog no longer appear twice when the header's actions list them. The shell draws those actions in the header and under the sidebar's brand, which gave the page two dialogs with one id, so the globe threw `languageModal.showModal is not a function` and opened nothing. Both dialogs now go to the `body` portal, and both buttons open the one dialog. Instances of the language switcher on one page share the first one's dialog and `id`.

## [v0.45.2] - 2026-12-02

### Fixed

- The copy of the header's actions under the sidebar's brand draws its icons at 0.94rem like the header's. A small button there used to take the sidebar's text size instead, so on a phone the icons came out larger than the header's.

## [v0.45.1] - 2026-12-02

### Changed

- The header's action buttons draw their icons larger, at 0.94rem instead of 0.75rem, and have 0.25rem between them instead of none. A square button listed in `layout.navbar.end`, such as a notifications bell, or the search button on a phone, draws its icon at the same size so the row stays even.

## [v0.45.0] - 2026-12-02

### Added

- A project can let its visitors drag a sidebar wider or narrower. Set `resizable` to `True` in
  `MVP_CONFIG["layout"]["sidebar"]` or `["secondary_sidebar"]`. The sidebar then has a handle on
  the edge facing the page and can be dragged between 12rem and 32rem. The chosen width is
  remembered and drawn by the server on the next page. Both default to `False`, so nothing changes
  until a project turns it on.

### Changed

- Requires django-mvp-layout 0.4. Nothing changes for a site: sidebars stay as they were unless a project turns on the new `resizable` setting.

### Fixed

- Switching theme no longer lags. The background used to change at once while link colours, button colours and card borders caught up about 0.2 seconds later, because daisyUI transitions those and not the page text. Transitions are now switched off for the swap itself, whichever control changes the theme, and work as before afterwards.

## [v0.44.0] - 2026-12-02

### Added

- `MVP_CONFIG["theme"]["choices"]` also takes `(name, label)` pairs, the way Django's own `choices` do, so the theme menu can show "Evening" while the page is themed `open-language-dark`. A plain name is still shown as written, a list may mix the two, and a label may be a lazy translation. An entry that is neither a name nor a pair of two items is reported as `mvp.E012` when the project starts. See [`theme.*`](docs/configuration.md#theme).

## [v0.43.0] - 2026-12-02

### Removed

- **Breaking:** the django-tables2 table page is removed. It now lives in its own package, [django-mvp-tables](https://github.com/django-mvp/django-mvp-tables), which builds on this one. `mvp.integrations` is gone with it, along with `table_view.html`, the `django_tables2/bootstrap5-mvp.html` template, the `table_cell_attrs`, `column_alignment_class` and `row_header_columns` template tags, the `mvp-col-*` column classes and the table region and table print styles. To keep a table page:
  1. `pip install django-mvp-tables`.
  2. Import `MVPTableView` (or `MVPTableViewMixin`) from `mvp_tables.views` instead of `mvp.integrations.django_tables.views`, and write `{% load mvp_tables %}` in any template that uses the table template tags.
  3. Add `"mvp_tables"` to `INSTALLED_APPS`, above `"mvp"`, with `"django_tables2"` if it is not there already.

  Two components are renamed: `<c-mvp.addons.django-table>` is now `<c-mvp-tables.django-table>`, and `<c-mvp.page.table.toolbar>` is now `<c-mvp-tables.toolbar>`. A project's `MVP_CONFIG["table"]` setting keeps working unchanged, and the `"table"` page type and its `compact` title layout stay in this package. See [Migrating a table page from django-mvp](docs/integrations.md#migrating-a-table-page-from-django-mvp).

## [v0.42.1] - 2026-12-02

### Fixed

- A formset row whose form has a form helper with a `layout` is now drawn through that layout, so a prefixed input in a row looks the same as on a form of its own. A form with no layout is drawn as before. See [What you get either way](docs/formsets.md#what-you-get-either-way).

## [v0.42.0] - 2026-12-01

### Changed

- The shell is one django-mvp-layout layout arranged by `layout.view`, a layout code (default `lHh LpR lff`): the header, the left sidebar, the page and the footer. See [The layout code](docs/layout.md#the-layout-code) and ADR 0048.
- `layout.sidebar` takes `behavior` (`auto`, `docked` or `overlay`) and `width`, `layout.secondary_sidebar` takes the same options for the right sidebar, and `layout.navbar.actions` lists the header's square buttons (the theme control and the language switcher by default). `layout.navbar.end` is empty by default.
- A sidebar's open state is remembered in a cookie the server reads, so a page is drawn open or closed from its first paint.
- The brand title falls back to `layout.sidebar.title`, then the project's `site_name`, then the current site's name.
- **Breaking:** `layout.navbar.sticky` is removed. Use an upper-case `H` (pinned) or a lower-case `h` (scrolls away) in the layout code.
- **Breaking:** `layout.navbar.mobile.site_name` is removed. The brand mark draws the name wherever it draws the icon; override `cotton/mvp/brand/mark.html` to change it.
- **Breaking:** the `never` sidebar breakpoint is removed. Set `layout.sidebar.behavior` to `"overlay"` to keep the sidebar a drawer at every width.
- **Breaking:** `<c-app>` and `<c-mvp.layout.sidebar>` are removed. `mvp/base.html` draws the layout, and a project that rewrote the shell uses `<c-layout>` with `<c-layout.sidebar>`.
- **Breaking:** the `mvp-app-toggle` checkbox is removed. A button opens or closes the sidebar with `data-mvpl-toggle="left"` and `data-mvpl-layout="mvp-app"`, and a dock item's `toggle` is now a flag.
- **Breaking:** `mvp.layout`, `LayoutConfig` and the `sidebar_has_breakpoint`, `sidebar_breakpoint_class` and `resolve_layout_config` template tags are removed. `BREAKPOINT_WIDTHS` and `breakpoint_px` stay in `mvp.templatetags.mvp`.
- **Breaking:** the Alpine `mvp` layout store and its local storage key, `mvp-app-drawer-open`, are removed, with the `/layout/store/` demo page. Read the layout's `data-mvpl-*` attributes and its `mvpl:change` event instead.
- **Breaking:** a page's `breakpoint` and `collapse` context variables are no longer read.
- **Breaking:** a template that restates the `app.header` or `app.footer` block now draws the layout's area itself, with `<c-layout.header class="mvp-header …">` or `<c-layout.footer>` around the header or footer. `<c-app.header>`'s `sticky` attribute is removed (use the layout code), and its `class` no longer defaults to `layout.navbar.class`, which goes on the layout's header area.
- **Breaking:** the `--mvp-sidebar-width` custom property is removed. Set `layout.sidebar.width`. `--mvp-sidebar-text` and `--mvp-sidebar-target` stay.
- **Breaking:** the `mvp-rail-hide` and `mvp-rail-only` classes are replaced by django-mvp-layout's `mvpl-rail-hide` and `mvpl-rail-only`.
- The sidebar-state variants `is-drawer-open:` and `is-drawer-close:` now follow the layout's sidebar (open, or a rail) instead of a drawer's checkbox.
- The Account Center's landing-page cards are links as a whole. The preferences card is an icon, a title and a short description, and the whole card opens the preferences page. It no longer has an "Open preferences" button. The documented example of a contributed card is written the same way, with `href` on the card's header.
- Account Center pages are an 896px column instead of 672px, and the landing page lists its cards in one column instead of two.

## [v0.41.1] - 2026-11-29

## [v0.41.0] - 2026-11-28

### Changed

- **Breaking:** the card, the dialog and the sheet are built from header, body and footer parts, stacked by django-mvp-layout. Add `django-mvp-layout` 0.3 (`"mvp_layout"` in `INSTALLED_APPS`, below `daisy_cotton`) and the stacking classes come with it.
- **Breaking:** `<c-card>` replaces `<c-mvp.card>` and `<c-mvp.card.wrapper>`, and overrides daisy-cotton's card. The caller writes the parts it wants: `<c-card.header>` (`title`, `icon`, `href`, slots `badges` and `actions`), `<c-card.body>` (`tight`) and `<c-card.footer>` (a start group and an `end` slot). With no parts the content sits straight on the card's surface. `body_class` is the body part's own `class`, and the `footer` and `footer_end` slots are the footer part's start group and `end` slot. A card takes a `view`, a layout code, and django-mvp-layout's `<c-layout.sidebar>` and `<c-layout.page>` between its header and footer, with an optional `height`.
- **Breaking:** `<c-modal>` replaces `<c-mvp.modal>`, overrides daisy-cotton's modal and is built from `<c-modal.header>` (`title`, `icon`, slot `actions`), `<c-modal.body>` and `<c-modal.footer>`. It keeps `size`, `closable`, `open`, `content_class` and `class`, and `position` is daisy-cotton's `placement`. The header's title names the dialog. A dialog takes a `view` like a card, and Escape closes an open drawer before the dialog.
- **Breaking:** `<c-mvp.sheet>` is renamed `<c-bottom-sheet>`, and so are `<c-mvp.sheet.view>` and `<c-mvp.sheet.trigger>`. Its grab bar, head and description are the header of a stack, then the body and the foot.
- The card and the dialog override daisy-cotton's components of the same name. See ADR 0047.

## [v0.40.0] - 2026-11-26

### Changed

- **Breaking:** requires daisy-cotton 0.3, up from 0.2. daisy-cotton 0.3 requires django-cotton
  2.9 and puts a caller's classes straight after a component's base class and before the classes
  its attributes add, so `<c-badge variant="primary" class="ml-2">` gets `badge ml-2
  badge-primary`. The classes on each element are otherwise unchanged. A test or a stylesheet
  that matches the whole `class` string may need its order updated.
- The formset component loads `formset.js` once per page, in the `<head>`, instead of writing a
  script tag after every set. It sends the tag to django-cotton's `head` portal, which
  `mvp/base.html` now holds after `{% block head %}`. A base template of your own that doesn't
  extend `mvp/base.html` needs `<c-portal name="head" />` in its `<head>`, or the add and remove
  controls do nothing. See [The add and remove script](docs/formsets.md#the-add-and-remove-script).

## [v0.39.3] - 2026-11-26

### Added

- `c-mvp.list.row` takes an `art` slot and draws it in the head of the sheet its actions open, before the title, as `c-mvp.sheet` does for its own `art` slot.
- `c-mvp.sheet` always draws the line under its title, in an element with the id `{id}-lead`, hidden while it has no text. The title already has the id `{id}-title`. An htmx answer can now replace the title and the line together with out-of-band swaps.
- `c-mvp.reorder` takes `hide_buttons`, which draws no up and down buttons. Buttons stay on by default.

### Changed

- The drag handle of `c-mvp.reorder` is a button that Tab reaches. While it has focus the up and down arrows move its row one place and Home and End move it to the top or the bottom, keeping focus on the handle and announcing the new position. A page that tabs through a list now stops on each handle after the row's buttons.

## [v0.39.2] - 2026-11-26

### Changed

- Requires daisy-cotton 0.2.1 and django-mvp-forms 0.11.1 or later.

## [v0.39.1] - 2026-11-26

## [v0.39.0] - 2026-11-25

### Changed

- `c-mvp.sheet` no longer draws a worded Close button in its foot. A centred dialog on a wide screen shows an icon-only close button, named "Close", at the right of its head. A phone shows none: the grab bar, dragging down, tapping outside and Escape close it. Buttons passed in the `actions` slot are unchanged.
- The grab bar of a sheet sits outside the column that spaces the sheet's parts, so no gap separates it from the title.
- A sheet is drawn from utility classes. The `mvp-sheet-grab`, `-head`, `-art`, `-names`, `-title`, `-lead`, `-description`, `-body`, `-close`, `-foot`, `-menu`, `-item` and `-wide` classes are gone, and only the rules that depend on the sheet's own custom properties stay in the stylesheet.

### Removed

- **Breaking:** `c-mvp.sheet.menu` and `c-mvp.sheet.menu.item` are removed, as they added nothing to daisy-cotton's menu. Write a sheet's actions as `<c-menu class="menu-lg w-full p-0">` holding `c-menu.item` rows, with `class="text-error"` on a destructive row. `menu-lg` is the large item size and `w-full p-0` makes the list fill the sheet's width. A project that uses either component must change its templates, and a project that styled `mvp-sheet-item`, `mvp-sheet-menu` or `data-mvp-sheet-danger` must style the plain menu instead. `c-mvp.list.row.action` is unchanged for its callers.

### Fixed

- A sheet closed by dragging it down no longer flashes back up before it slides out. The box stays where the drag left it while the dialog fades, and goes back to its resting height when the sheet next opens. A drag that went past the screen's edge also no longer slides back up to the edge.
- The menu in a sheet fills the width of the sheet body, so each action row and its hover and focus background span the sheet. It was only as wide as its longest label.

## [v0.38.0] - 2026-11-25

### Added

- `c-mvp.dock.item` takes `section`, the URL namespaces and view names the item holds, separated by spaces. The item is current on a page whose view is named in it or sits in a namespace named in it, so an item for a list stays current on every page of a record, its tabs included. `active` still marks an item current for anything a section cannot express. It draws daisy-cotton's `c-dock.item`, which is unchanged.
- `c-mvp.dock.item` takes `current-icon`, an icon drawn in place of `icon` while the item is current, such as a filled version of it.
- The stylesheet draws the current dock item in the primary colour with a heavier label and a bar above the icon, sizes the dock's icons up from the body text, and leaves room at the bottom of the page for the dock below the sidebar's breakpoint, so the page footer scrolls clear of it. A page that fills the screen needs no room.
- `MVP_CONFIG["layout"]["navbar"]["mobile"]["site_name"]` shows the site's name, the one the sidebar header shows (`layout.sidebar.title`), beside the header's icon wherever the header shows the icon. It is `False` by default, so nothing changes until it is set.
- `docs/navigation.md` shows a dock declared in a template, with an item that toggles the sidebar.

### Deprecated

- The menu-driven dock. `MobileFooterMenu`, `MobileFooterNavRenderer` and the menu path of `app/dock.html` raise an `MVPDeprecationWarning` naming the template way: override `cotton/app/dock.html` and declare the dock with `c-dock` and `c-mvp.dock.item`. Nothing is removed yet.

### Fixed

- The search results page places its icon over the field whatever element the icon is. It only did for an `<svg>`, so an icon set that renders `<i>` elements, such as Bootstrap Icons, drew its icon beside the field.

## [v0.37.0] - 2026-11-24

### Added

- `c-mvp.breadcrumbs` and `c-mvp.breadcrumbs.item`: a breadcrumb trail that measures the box it sits in, so it fits the header, a card, a sidebar or a panel. Steps that do not fit fold, from the middle outwards, into a "…" menu that lists them in order, while the first step, the parent and the current page stay. The current page is never folded. The menu opens through the dropdown upgrade, takes focus and closes on Escape, and its labels are translatable. Without JavaScript every step shows. See `docs/layout.md`.
- A step of the trail takes an `icon`. On a narrow trail the first step shrinks to its icon before it folds into the menu.
- Under 36rem of header width the trail takes its own row below the site icon and the buttons, so a phone has room to name the current page.
- `docs/layout.md`, `docs/views.md` and `docs/getting-started.md` carry nine guidelines for a good trail, from Nielsen Norman Group's breadcrumb research.

### Changed

- Default trails no longer start with `Home`. `MVPListViewMixin.get_breadcrumbs` returns the page title alone, because the header's site icon already links home. A project that wants a `Home` step overrides `get_breadcrumbs`.
- The header draws its trail with `c-mvp.breadcrumbs` instead of daisy-cotton's `c-breadcrumbs`. A view's `breadcrumbs` list and its steps work unchanged. The trail's `<nav>` carries `mvp-crumbs` in place of daisyUI's `breadcrumbs` class, and its steps sit in an `<ol>`. A page that fills the `app.breadcrumbs` block with `<c-breadcrumbs.item>` steps should use `<c-mvp.breadcrumbs.item>` instead.
- A trail that does not fit no longer shrinks every step and scrolls sideways. It folds steps into the "…" menu.
- The demo's pages start their trails at the first level below home, since the header's site icon already links home.

### Fixed

- The header's search field is a fixed width, `clamp(12rem, 24vw, 20rem)`. It was `100%` of the header's trailing region, which spilled leftwards over a long breadcrumb trail.

## [v0.36.1] - 2026-11-23

### Fixed

- The prebuilt stylesheet styles the classes django-mvp-forms builds in Python. A chosen card now shows its coloured edge and tint, and a chosen pill or chip its colour, in every colour the form can state. The pills' heights and the chip's checkmark are styled too.

## [v0.36.0] - 2026-11-23

### Added

- The timezone on the preferences page is django-timezone-field's `TimeZoneFormField`, drawn by django-mvp-forms' searchable `TimeZoneSelect`. django-mvp now requires `django-mvp-forms[timezone]>=0.11.0` and `django-object-preferences>=0.3.1`, and a person's timezone preference reads as a `zoneinfo.ZoneInfo`.
- A preferences page for signed-in people at `/account/preferences/` (URL name `account-preferences`), reached from the Account Center menu and landing page. It shows every group of preferences registered for the user model, each as a fieldset with one Save button that saves them together. Any installed app adds a group by registering a form for the user model in its own `preferences.py`, and reads a person's values with `registry.get_preferences`. See `docs/developer/preferences.md`.
- A `locale` group of preferences holding a person's timezone and language, declared by django-mvp as `mvp.preferences.LocalePreferences`. The language switcher saves a signed-in person's choice to it through the `mvp-set-language` URL.
- `mvp.middleware.PreferencesMiddleware` shows a signed-in person times in their timezone and pages in their language. List it directly below `AuthenticationMiddleware`.
- `mvp.models.PreferencesMixin` adds the field that stores a person's preferences to a user model.

### Changed

- **Breaking:** a project's user model now needs `mvp.models.PreferencesMixin`, or a `PreferencesField` under another name if it already has an attribute called `preferences`, followed by `makemigrations`. Add `"object_preferences"` to `INSTALLED_APPS` and `"mvp.middleware.PreferencesMiddleware"` below `AuthenticationMiddleware` in `MIDDLEWARE`. Without the field, startup stops with `ImproperlyConfigured` saying what to add.

## [v0.35.3] - 2026-11-23

### Added

- `c-mvp.sheet`, with `c-mvp.sheet.view`, `c-mvp.sheet.trigger`, `c-mvp.sheet.menu` and `c-mvp.sheet.menu.item`: a dialog that rises from the foot of a phone's screen and is centred on a wider one, for a menu of actions, a short form or a few steps. On a phone it has a grab bar and can be dragged between its resting and full heights or down to close it. A trigger inside a sheet that names no `returns` gives focus back to the element that opened that sheet. See `docs/developer/sheets.md`.
- `c-mvp.card` takes an `href`. The title becomes the card's one link, stretched over the whole card, so a click or tap anywhere on it opens the address while buttons, menus and links inside the card keep working. A keyboard user reaches one link, named by the title. See `docs/components.md`.
- A message can carry one action, a link or a button that posts, given with `mvp.utils.action_tags` as the message's `extra_tags`. A message with an action stays until it is used or dismissed, and one without keeps today's auto-dismiss. `c-mvp.messages` takes `oob="true"` so an htmx response can carry the list and have it replace the one in the page, and its toast now has the id `mvp-messages`. See `docs/components.md`.
- `<c-mvp.reorder>` and `<c-mvp.reorder.row>` draw a list whose rows a person puts in their own order, by dragging a handle or pressing up and down buttons, with touch, keyboard and screen reader support. The order can go to a surrounding form, be posted to an address on every change (a refused post puts the rows back), or only be announced through the `mvp:reorder-start` and `mvp:reorder-end` events. `mode="on-demand"` shows the controls only after a button starts the mode, and a list in a dialog returns to its order when the dialog is closed without submitting.
- A formset built with `can_order` now reorders its rows with the same controls, and writes the `ORDER` values itself. Without scripts the typed `ORDER` fields appear instead.
- `mvp.ordering.save_order` saves an order received from a list into an integer position field in one transaction, and refuses an order that names a record twice, names one outside the queryset or leaves one out.
- `<c-mvp.list.row>` and `<c-mvp.list.row.action>` draw a list row that offers its actions once. A touch screen reaches them by swiping the row towards the start of the line, and a long swipe runs the row's `main` action. A mouse or a keyboard reaches them from a "more" control that opens a dropdown, and a touch screen can open the same menu in a sheet. An action marked `leaves` folds its row away and puts it back when its htmx request fails. `window.mvpRows` switches the swiping of a list off and on and shuts the open row, rows pause while a `c-mvp.reorder` list is being reordered, and rows that arrive by htmx work with no further code. See `docs/developer/list-rows.md`.
- The `ellipsis` icon name, drawn as the "more" control of a row.
- The demo site has a List row page showing each kind of action. See `docs/developer/list-rows.md`.
- The demo site has a Reorder page showing a row set, a list in a form, a list that posts as it changes and an on-demand list. See `docs/reorder.md`.

### Changed

- `c-mvp.modal` draws its heading, body and actions directly on daisyUI's modal box, where it drew a card inside a transparent box. Its props and slots do the same as before, and a tall body now scrolls inside the box while the heading and the actions stay in view. `class` goes on the modal box instead of the card, and the dialog no longer contains a `.card` element.
- django-mvp-forms 0.11.0 is the minimum. The shipped stylesheet now styles its choice widgets drawn as a scale, pills, chips or cards, and the characters-left count under a text field.

### Fixed

- Every page declares the language it is shown in. The page layout wrote `lang="en"` whatever the active language was, so a German page was read by a screen reader with English pronunciation and offered for translation by the browser. It now writes the active language, and `dir="rtl"` for a right-to-left language, as the email layout already did for the language alone and now does for the direction too.

## [v0.35.2] - 2026-11-13

### Added

- A sidebar `MenuGroup` can leave out the divider line above its heading with `"divider": False` in its `extra_context`, for a sidebar whose headings already set the groups apart. A group that does not set it keeps the line. See `docs/navigation.md`.

## [v0.35.1] - 2026-11-13

### Fixed

- The site search's results page fits a phone screen when the kind it is narrowed to has several pages of results. It drew the full row of numbered page links at every width, which pushed the page wider than a 390px screen. It now ends with the same pager as a list page: the numbered links from medium width, and Previous, the page count and Next below it.

## [v0.35.0] - 2026-11-13

### Added

- A site search. Register the kinds of result a project has, with `mvp.search.register` from `AppConfig.ready`, as a function, a `Kind` subclass or a `ModelKind` over a model indexed with `modelsearch`, then mount `path("search/", include("mvp.search.urls"))`. `mvp.actions.search` puts a search field and a dialog in the navbar, opened with Ctrl K, and a results page lists one group per kind. Each kind decides from the request what a visitor may see, and `MVP_CONFIG["search"]["kinds"]` chooses and orders the kinds searched. `manage.py check` reports a mistaken setup as `mvp.E004` to `mvp.E009`. The package now depends on `modelsearch`. See `docs/developer/search.md`.
- The demo searches its products, its articles and its component pages, and shows draft articles only to staff.

### Changed

- **Breaking:** `c-mvp.actions.search` opens the site search instead of drawing an input wired to nothing, and needs `path("search/", include("mvp.search.urls"))` mounted. A project that lists `mvp.actions.search` in `layout.navbar.end` without mounting the pages gets the system check `mvp.E009`. Mount the pages, or remove the widget.

## [v0.34.3] - 2026-11-13

### Fixed

- The theme control, `c-mvp.actions.theme-controller`, renders nothing when only one theme is reachable: `MVP_CONFIG["theme"]["dark"]` names the same theme as `default` and `choices` is empty, or `choices` names only `default`. Before, the sidebar footer and the navbar showed a toggle that switched the page to the theme it was already on.

## [v0.34.2] - 2026-11-09

### Fixed

- The log-in button, `c-mvp.actions.login`, returns a signed-out visitor to the page they pressed it on. Its link carries the current page as `next`, which allauth and the package's development sign-in both follow after signing in. On the sign-in and sign-out pages, and on allauth's sign-up page, the link carries no `next` (#661).

## [v0.34.1] - 2026-11-09

### Fixed

- The branded email reads a theme whose colours are given through `var()`, such as a palette of the project's own custom properties with the theme's colours mapped onto them, across several rules for the same theme. A reference takes the value set for that property in any rule naming the theme, follows a chain of references, and uses the `var()` fallback when the theme gives the property no value. Before, such a colour was skipped and the email used the package's colours, while `mvp.W002` said the theme was not defined by any stylesheet. `mvp.W002` now names only a theme no rule names, and a reference that cannot be resolved is reported under `mvp.W003`, naming the property it refers to.
- A printed table shows all of its columns. Its cells wrap and its text gets smaller until it fits the paper, instead of losing the columns past the right edge, and a row header is no longer cut short with an ellipsis. To leave a column off the printout, name `print:hidden` on its cells (#633).

## [v0.34.0] - 2026-11-06

### Added

- With `MVP_CONFIG["pwa"]` set, `mvp.urls` serves a page at `/install/` (URL name `mvp-pwa-install`) that tells a visitor how to install the site as an app. It shows the steps for the device it is open on first, offers the browser's own install button in Chrome and Edge, and keeps every other device's steps on the page. The package adds no menu entry for it: `docs/installable-app.md` shows the menu item to add.
- A branded HTML email layout. An email extends `mvp/email/base.html` to carry the site's logo, name and theme colours with a dark scheme and a phone-width layout that hold in mail clients. The pieces `c-mvp.email.text`, `c-mvp.email.button`, `c-mvp.email.note`, `c-mvp.email.divider` and `c-mvp.email.code` write the message, and the tags `email_url`, `email_site_name`, `email_brand` and `email_inline` from `mvp_email` fill in the site's address, name, colours and inlined styles. A project's own template at the same path overrides another package's email, such as allauth's, without changing the package. Colours come from the themes in `MVP_CONFIG["theme"]`, with system checks `mvp.W002` to `mvp.W005` naming what the email cannot use, and the `mvp_email_logos` command draws the project's logo to the PNGs the email shows. See `docs/developer/email.md`.
- Icon names `install`, `install.share`, `install.add` and `install.menu` in the packaged Bootstrap Icons set.

## [v0.33.2] - 2026-11-04

### Fixed

- Copy link in `c-mvp.addons.share-dropdown` copies the `url` the component was given, like every other choice in the menu, instead of the address of the page it is on. Without a `url` it still copies the current page's address (#638).

## [v0.33.1] - 2026-11-04

### Added

- `c-mvp.pagination`, `c-mvp.pagination.compact`, `c-mvp.pagination.link` and `c-mvp.page.list.footer` take `param`, the query parameter their links set, so a page with several paged tables can page each on its own. It defaults to `page`.

### Fixed

- A table page prints every row of the page being viewed, across as many sheets as it needs, instead of cutting the rows off at the height of the window. Any other full-page view, such as a map, still prints as one sheet (#630).

## [v0.33.0] - 2026-11-02

### Added

- `MVP_CONFIG["icon_stylesheet"]` names the stylesheet that draws the icon set: a URL, a static file path, or `None` for a renderer that needs none. A project can host Bootstrap Icons itself or use another provider without overriding the `head` block. The default is still Bootstrap Icons 1.13.1 from jsDelivr.
- A theme can set `--color-line`, a colour that shows on all three surfaces. The default button and alert fill from it and `border-line` and `bg-line` draw it. Left unset, it is worked out from `base-300` and `base-content` where it is read, so a region with its own surfaces gets a line that suits them.

### Changed

- **Breaking:** every project on a prebuilt theme changes appearance. The three base colours now have one meaning each: `base-100` is raised (cards, inputs, modals, dropdowns, tables), `base-200` is the page (with the header and the dock) and `base-300` is sunk (the sidebar, wells, stripes). The page moves from `base-100` to `base-200`, so cards now stand above it, and the sidebar moves from `base-200` to `base-300`.

  To keep the old look, set the page and the sidebar back in the theme. `docs/theming.md` has this under "Keeping the page on another surface":

  ```css
  [data-theme="light"] {
    --root-bg: var(--color-base-100);
  }

  [data-theme="light"] .mvp-sidebar {
    --color-base-300: var(--color-base-200);
  }
  ```

- **Breaking:** a theme or a region block that recolours the sidebar through `--color-base-200` must now set `--color-base-300`, which is what the sidebar reads.
- The sidebar has an edge, the default button and the default alert show on all three surfaces, and borders drawn by the package use the line colour, where they used `border-base-300` and vanished on `base-300`. A filter panel's foot follows what it sits on, in the page's colour as a column or a stacked block and raised in a drawer. The placeholder card, the code areas of `<c-mvp.documentation>` and the hover on a filter option are sunk, the rail's fly-outs are raised, and a blank avatar draws its disc in the line colour.
- The icon stylesheet's link no longer carries `crossorigin="anonymous"`, so a stylesheet on a host that sends no CORS headers still loads.

### Removed

- The demo's `mvp-raised` theme, since every theme now puts its page on `base-200`.

### Fixed

- Printing a page no longer lays the sidebar over the content. The sidebar and dock are left off, the content takes the full paper width, and the page prints in black on white in every theme (#621).

## [v0.32.3] - 2026-11-02

### Added

- A theme can give `primary`, `secondary` and `accent` a separate text value through
  `--color-primary-text`, `--color-secondary-text` and `--color-accent-text`, read by `text-*`,
  `link-*`, the text of outline, dash, soft, ghost and link buttons, and the text of outline, dash
  and soft badges. Fills keep the brand colour, and a theme that sets none renders as before.
- A theme can set its fonts. `--font-sans`, `--font-serif` and `--font-mono` are documented as theme
  properties, and `--font-heading` sets the font of headings and component titles in one place,
  following the body font when unset. `docs/theming.md` covers serving the font files locally.

### Fixed

- The dark brand icon and logo now have their alternative text. They had an empty `alt`, so under a dark colour scheme the only image a screen reader could reach had no name, including the logo on the error pages.

## [v0.32.2] - 2026-11-02

### Added

- The demo site has a Theme Preview page at `/theme/preview/`, drawing every component a theme paints on one page, so a theme can be judged as a whole while it is being written.

### Fixed

- The brand icon and logo now follow the theme. When a dark asset exists both images are rendered and the applied theme's `color-scheme` decides which one shows, for the configured pair and for any other name in `choices`. `<html>` now carries `data-color-scheme`, and `.hide-on-dark-theme` and `.hide-on-light-theme` key off it rather than off the configured theme names.

## [v0.32.1] - 2026-11-01

### Fixed

- The text in a page's info dialog now spans the dialog. It was held to a reading width that left a strip of empty space beside it.

## [v0.32.0] - 2026-10-28

### Changed

- **Breaking:** `page_subtitle` and `get_page_subtitle()` are renamed `page_lead` and
  `get_page_lead()`, and `page.subtitle` in the template context is gone. The old name is
  not deprecated: a view that still sets `page_subtitle` draws no lead. The component's
  `subtitle` attribute is renamed `lead` the same way.
- **Breaking:** a project's override of `cotton/mvp/page/title.html` now receives the
  `eyebrow`, `heading`, `lead`, `info_trigger` and `actions` slots and `layout`, in place of
  `title`, `subtitle` and `info`.
- **Breaking:** on a table page, `page.summary` is no longer inside `page.title`: the result
  summary stays in the toolbar's bar and the title is drawn from the toolbar's `heading` slot.

### Added

- A view sets a page's eyebrow, lead and actions with `page_eyebrow`, `page_lead` and
  `page_actions`, each with a `get_*()` method, and `get_page_title_args()` gathers them with
  the title and the info into the one group the page templates read as `page.title_args`.
- Four title layouts, `default`, `inline`, `centred` and `compact`, chosen for the whole site
  or for each page type with `MVP_CONFIG["page_title"]["layout"]`, and on a view with
  `page_title_layout` or `get_page_title_layout()`. Each view has a `page_type` that picks its
  layout from the setting. The defaults keep every page's current look. A layout can also be
  a Cotton component of the project's own.
- The `page.eyebrow`, `page.heading`, `page.lead` and `page.info` blocks, beside the existing
  `page.actions`, each replace one part of the title.
- System check `mvp.E003` reports a layout name in the setting that names no layout.
- `<c-mvp.page.title>` takes `layout` and `eyebrow`, the `heading` and `info_trigger` slots,
  and `actions` as a list of button dicts as well as a slot.
- `<c-mvp.page.table.toolbar>` takes a `heading` slot and `heading_above`.
- The `title_layout_component` template filter and `mvp.utils.title_layout_component()`.
- `<c-mvp.actions.theme-cycle>`, one button that steps through the light theme, the dark theme
  and automatic, which follows the device's setting. List `"mvp.actions.theme-cycle"` in
  `layout.navbar.end` to use it. A visitor who has never chosen still gets `theme.default`.

## [v0.31.0] - 2026-10-22

### Changed

- **Breaking:** a table page's toolbar is laid out with the list page's blocks. The add
  button moves out of the bar to the end of the row under it, after the Filters button, as
  on a list page, and the Filters button moves out of the filter form beside it. The button
  now closes only the filter form and the applied filters, and the controls move up into
  the bar while it is closed. On both pages `page.actions` holds the add button, at the end of the
  toolbar row; on a list page it moves there from the title row. A project that filled
  `page.actions` sees its buttons move, and loses the add button unless it writes
  `{{ block.super }}`. A list with no records and nothing applied draws no toolbar, so it
  draws no `page.actions` either. A table page that overrode `page.panel`
  now gets the Filters button outside its override (#579).
- `<c-mvp.page.table.toolbar>` has a `controls` slot, drawn at the end of the panel's row,
  and in the bar while the panel is closed.
- On a phone, below `sm`, the toolbar's sort, Filters and add buttons are drawn as their
  icons alone, the Filters button keeping its count, and the list toolbar's controls sit
  closer together, so two filters, the sort and the add button
  share the row under the search (#560).
- A toolbar choice filter's empty item follows the filter's own `empty_label`: its words
  in place of "Any", and no empty item at all for `empty_label=None`. The default dashes
  still read "Any". A `get_toolbar_field()` override that returns its own `choice` dict
  needs an `empty_label` key to keep the empty item (#559).
- django-mvp-forms 0.8.0 or later is required. Fieldsets and the forms of a formset are
  drawn as panels, which can collapse and carry a description, and a Join can hold text
  between its fields. The packaged stylesheet has the classes the new templates write.

### Added

- Two template blocks inside `page.toolbar`, on list and table pages alike: `page.filters`,
  the filter form, and `page.controls`, the end of the row with sort (on a list page), the
  Filters button and `page.actions`. A project adds a toolbar action by filling
  `page.actions` and places the add button with `{{ block.super }}`, before or after its
  own actions. See "Replacing part of the page" in `docs/views.md`.
- A `size` attribute on `<c-mvp.page.list.filters.field>`, `<c-mvp.page.side.toggle>` and
  `<c-mvp.page.list.actions.create>`, so the denser toolbar v0.29.0 described can be drawn:
  the three took no size before. `<c-mvp.page.side.toggle>` and
  `<c-mvp.page.list.actions.create>` also take `compact` (#560).
- `table_sort` in a table page's context: the order the column headings chose, or `""`.

### Fixed

- In the icon rail, a menu group that was left collapsed in the open sidebar opens its
  fly-out on hover and focus, as an expanded one does. It showed nothing before, so its
  items could only be reached by opening the sidebar (#582).
- In the icon rail, a fly-out's items line up at the start, as they do in the open sidebar.
  They were centred.
- Searching or filtering a table page keeps the order a column heading chose. The filter
  form submitted only its own fields and the order went back to the table's default (#558).
- With `collapse: icons`, a collapsed icon rail taller than the window no longer makes the
  page scroll. The rail scrolls on its own, and its tooltips and group fly-outs are drawn
  beside their item wherever it is scrolled to (#563).

## [v0.30.1] - 2026-10-21

### Fixed

- A side panel's drawer now closes when the reader follows a link in it to a place on the same
  page, and focus moves to that place. Before, the drawer and the dimmed page stayed over it. See
  "On a narrow screen" in `docs/layout.md`.

## [v0.30.0] - 2026-10-21

### Added

- A page can have a side panel beside its title and content. Fill the new `page.side` block of
  `page_view.html` with `<c-mvp.page.side label="…">`. From its breakpoint (`xl` by default) the
  panel is a column that sticks under the header, at the end or the start, level with the title
  or with the content, in one of three widths. Below the breakpoint it is a drawer or a block
  stacked with the content. A panel taller than the space under the header has no scrollbar of
  its own: it moves with the page in the direction the reader scrolls until its foot, or its top,
  is in view, and holds there. A page that leaves the block empty is drawn as before.
  `<c-mvp.page.layout>` does the arranging and can be called from a template that does not extend
  the page template. See "Side panel" in `docs/layout.md`.
- `<c-mvp.page.side.toggle for="…" text="…">` opens a side panel's drawer on a narrow screen. The
  drawer opens from the panel's own edge, dims the page and makes everything outside it `inert`,
  moves focus to its close button and keeps Tab inside it. Escape, the close button and a click on
  the dimmed page close it and return focus to the button. The button reports `aria-expanded`
  and is hidden from the panel's breakpoint up. See "On a narrow screen" in `docs/layout.md`.
- New template filter `root_attr`, which returns one attribute of the first element of an HTML
  string.
- The app header's height is published as `--mvp-header-height` on `:root` and kept current as
  the header changes size (`0px` for a header that does not stick or a page with none). The
  document's `scroll-padding-top` follows it, so a link to an anchor or a field focused by
  keyboard no longer lands under the sticky header. See "Header height" in `docs/layout.md`.
- `layout.sidebar.collapse` accepts `"none"`: at and above the sidebar breakpoint the
  sidebar is always open, neither the sidebar header nor the navbar draws a toggle, and a
  collapsed state saved on an earlier visit is ignored. Below the breakpoint nothing
  changes, and under a breakpoint of `"never"` the value has no effect. See "Sidebar
  collapse mode" in `docs/layout.md`.

### Changed

- **Breaking:** the filter modal is removed. The filterset fields a list or table view does not
  name in `toolbar_filters` are drawn in a filter panel, a side panel beside the results: a
  column at the end of the page from the `xl` breakpoint, and below it a drawer opened by the
  Filters button where the Filter button was. Its fields join the toolbar's form through the HTML
  `form` attribute, which the view sets on each widget, so they reach a range, a multiple choice
  and a widget of your own. Every update to the list refreshes the panel along with it. The
  context keys `modal_fields`, `modal_applied_count` and `clear_modal_url` are now
  `panel_fields`, `panel_applied_count` and `clear_panel_url`, with no aliases. A view sets the
  panel's `<c-mvp.page.side>` attributes with `filter_panel_attrs` (default `{"position":
  "end"}`; the panel is level with the content at the end and with the title at the start unless
  `align` is set) and its id with `filter_panel_id` (default `"filters"`).
  `c-mvp.page.list.filters.modal` is replaced by `c-mvp.page.list.filters.panel`, and
  `c-mvp.page.list.empty` takes a `panel` attribute beside `region`. A project template that
  overrides `page.toolbar` or `page.panel` replaces the Filter button and the modal with the
  `c-mvp.page.side.toggle` and the `page.side` block. Closing the panel no longer puts its
  fields back as the page drew them. See "The filter panel" in `docs/views.md`.
- A list or table page updates in place when a filter is applied or removed, the sort
  changes, a column heading is clicked or the reader moves to another page. Each control
  fetches the list with htmx and swaps the `#mvp-list` region, and the address bar follows.
  A request for the region is answered without the app shell, and responses vary on
  `HX-Target`. New on the list view: `list_region_id`, `partial_base_template` and
  `is_region_request()`. `page_view.html` extends `page_base_template` when the context
  sets it, and `c-mvp.page.list.empty` takes `region`. No django-htmx is needed. See
  "Updating in place" in `docs/views.md`.
- django-mvp-forms 0.6.0 or later is required, so a Tom Select field in the filter form
  starts once after each swap.
- The table page's pager is drawn at DaisyUI's default size instead of the small one, so
  it matches the toolbar above it and the list page's pager. A project that wants the
  smaller pager overrides `page.footer` and passes `size="sm"` to
  `<c-mvp.page.list.footer>` (#547).

### Fixed

- A collapsed sidebar no longer makes the page taller than the window. With the default
  collapse, a sidebar given any width when hidden, such as a border, made the page as tall
  as its menu and gave it a scrollbar (#562).
- The shell's drawer styles no longer reach a daisyUI drawer of your own, inside a page or
  around the whole shell. `is-drawer-open:` and `is-drawer-close:` follow the drawer an
  element sits in, as daisyUI's own variants of the same names do, so an element inside two
  drawers can no longer be open and closed at once. A drawer around a `fill` page no longer
  takes the viewport's height, and a drawer around the shell no longer holds the shell's
  collapsed sidebar at full width while it is open.

## [v0.29.0] - 2026-10-19

### Changed

- **Breaking:** django-filter is a dependency of the package rather than an optional
  integration, because every list page's search, sort and filters now come from a
  filterset. Add `"django_filters"` to `INSTALLED_APPS`; its range widgets render from
  its own templates. See ADR 0033.
- **Breaking:** a list view takes every search, sort and filter from one django-filter
  filterset, set as `filterset_class` (or generated from `filterset_fields`). Declare the
  search with the new `mvp.filters.SearchFilter` and the sort with the new
  `mvp.filters.SortFilter`. `search_fields`, `max_search_words`, `order_by`,
  `get_search_fields()` and `get_order_by_choices()` are removed, with `SearchMixin`,
  `OrderMixin`, `SearchOrderMixin` and `mvp.integrations.django_filters`
  (`MVPFilteredListView`). A view that still declares one of them, or composes
  django-filter's `FilterView`, raises `ImproperlyConfigured` when its module is imported,
  naming the view, the setting and what replaces it. See "Moving search_fields and
  order_by into a filterset" in `docs/views.md`.
- **Breaking:** the search is an applied filter like any other: its refinement has
  `kind` `"filter"` and the filter's own label, and the context no longer carries
  `search_query` or `is_searchable`. The sort is never an applied filter, and neither
  clear action removes it; `sort_label` names the chosen option. A list or table that
  matches nothing says "Try other words or fewer filters." over a "Clear all" button,
  whatever is applied, and `c-mvp.page.list.empty` and `c-mvp.addons.django-table` no
  longer take `search_query` or `applied_filters`.
- **Breaking:** `c-mvp.page.list.actions.search`, `.sort` and `.filter` are removed, and
  `c-mvp.page.list.actions` defaults to `['create']` and no longer draws a stand-in
  `#filterForm`. The list page has one toolbar: the filter form, the Filter button and
  Add, and the count moves to the row above the results with the chosen sort and the
  applied filters. Its `page.search` and `page.controls` blocks are gone; `page.summary`
  is inside `page.refinements`. The new `c-mvp.page.list.filters.modal` draws the Filter
  button and the filter modal, and `c-mvp.page.list.toolbar` gains `bare`.
- A list view's `toolbar_filters` names the filterset fields drawn in the toolbar, in
  that order, with the sort at the end of the row by the Filter and add buttons; the rest
  stay in the filter modal, and naming them all leaves no Filter button and no modal. A
  search, a sort, choices, several choices, a yes-or-no switch and text each have a
  compact form, and a filter with a widget of the developer's own is drawn by that widget,
  with no asset loaded by the package. Naming a field the filterset lacks, or one the
  toolbar cannot draw such as a `RangeFilter`, raises `ImproperlyConfigured` naming the
  view and the field. `get_toolbar_field()` is the hook for drawing another kind. The new
  `c-mvp.page.list.filters.field` draws one toolbar field.
- A list page's toolbar choices, sort and toggle apply when picked, and the filter modal's
  fields with its Apply button; closing the modal without applying puts its fields back.
  The Filter button's badge counts the modal's filters (`modal_applied_count`), and the
  modal's clear link (`clear_modal_url`) keeps the toolbar's filters, the search and the
  sort. The address leaves out every field that is not set. The page's script is the new
  static file `js/list_view.js`.
- A yes-or-no filter set to "No" is an applied filter: it gets a chip, counts on the
  Filter button when it is in the modal, and goes with "Clear all".
- A toolbar filter of several values opens a list of checkboxes with the chosen ones
  ticked, and applies once, when focus leaves it with a changed choice; its button is the
  same whatever is chosen. A widget of the developer's own applies the same way, through
  the same script, which names no widget library.
- **Breaking:** daisy-cotton is pinned to `>=0.2,<0.3`. Its alert no longer picks an icon
  from its variant, so every alert the package draws passes its icon itself; a project
  alert that relied on the variant's icon passes `icon` too. On the delete page,
  `related_objects_attrs` may name an `icon`; otherwise the alert takes its variant's.
- `c-mvp.modal` is drawn inside daisy-cotton's `c-modal`. It holds no form of its own and
  its close controls are `type="button"`, so it works inside a form, and its `title`
  names the dialog.
- **Breaking:** a table view takes its filters from the same filterset as a list view.
  A `SortFilter` on it is dropped without an error, wherever `toolbar_filters` places it,
  because the table's column headers sort; the same filterset still sorts on a list view.
  The table's collapsible panel holds the filter form with the toolbar fields, the
  Filter button and the applied filters, and the bar keeps the count and Add. Its
  `page.search` and `page.controls` blocks are gone.
- **Breaking:** the add button on a list page is the last control in the toolbar, after
  sort and filter, and its create dialog moves with it. The title row keeps the title,
  the subtitle and the info button. `page.actions` is still in the title row, empty, so a
  page that fills it keeps its content there. A page whose `page.actions` used
  `{{ block.super }}` to sit next to the add button no longer gets the add button there:
  it is in the toolbar, and that page shows it once. On a table page the add button moves
  out of the panel to the end of the bar, so it stays when the panel is closed, and
  `page.controls` holds the filter button alone. A table page that put
  `<c-mvp.page.list.actions.create />` in its own `page.controls` now shows two add
  buttons; take it out. A list with no records and nothing applied still draws no
  toolbar, and its empty state draws the add button and the create dialog itself. A
  project that draws `<c-mvp.page.list.empty>` itself, with a create form, sets the new
  `create_modal` attribute to get the dialog (#541).
- The list toolbar's search box and button, the sort, filter and add buttons, and the
  table toolbar's open-and-close button are drawn at DaisyUI's default size instead of
  the small one. A project that wants the denser toolbar overrides `page.toolbar` or
  `page.controls` and passes `size="sm"` (#535).
- A heading with no classes now renders as a heading. The stylesheet and the Tailwind
  preset size `<h1>` at `text-3xl` bold, to match `<c-mvp.page.title>`, and step each
  level below it down one size in semibold, to `text-base` at `<h5>` and `<h6>`. Before,
  every heading rendered at body size and weight. A class on a heading still wins, so
  a heading you have sized yourself is unchanged. A heading that had no size class and
  relied on rendering as body text grows: give it `text-base` to keep it. See
  [Headings](docs/styling.md#headings) (#359).

- django-mvp requires django-cotton 2.8.0, up from 2.6.1. django-cotton 2.7 compiles the
  defaults in a component's `<c-vars>` at the top of the template, and only the
  `{% load %}` tags that lead the template count there. A component of your own with a
  default such as `label="{% trans "Search" %}"` and a comment above its `{% load i18n %}`
  now shows the tag itself on the page. Move the load tag to the first line. The
  components django-mvp ships have been changed the same way. A dynamic attribute
  holding a quoted string with a tag inside it, such as `:href="'{% url "home" %}'"`, is
  no longer rendered either. Write it as a plain attribute, `href="{% url "home" %}"`.
  django-cotton 2.8 renames the context isolation setting to `COTTON_ISOLATE_BY_DEFAULT`;
  `COTTON_ENABLE_CONTEXT_ISOLATION` still works and warns that it is deprecated.
- The packaged templates put `only` on their calls to the package's components that read
  nothing beyond their attributes and slots, such as `c-mvp.page.title`, `c-mvp.card`,
  `c-mvp.modal` and the list page's search box and summary
  ([full list](docs/components.md#isolating-a-call-with-only)). A project override of one
  of those templates now sees only what the call passes, not the page's variables or the
  request.
- The `cotton_render_string` and `cotton_render_string_soup` test fixtures build their
  context the way a view does, so the context processors' values (`user`, `mvp_config`,
  `messages`) are there as they are on a page, and a test of a component under Cotton's
  context isolation sees the request.

### Fixed

- The packaged pages work with django-cotton's `COTTON_ISOLATE_BY_DEFAULT` switched on. The
  list and table pages used to lose their search box, sort and filter controls, add button,
  summary and empty state, the pager raised an error, and the header lost its breadcrumb
  trail, because those components read the view's values from the page instead of being
  passed them. They are now passed on each call, and each component declares the names it
  reads, so a template of your own that calls one bare still works with the setting off.
  Switching the setting on keeps a view's own variables, such as `variant` or `size`, out
  of the navbar's log-in button, language switcher and share menu
  ([#485](https://github.com/django-mvp/django-mvp/issues/485)).
- The sort button on a list page loads the translation tags it uses for its text.
- A multiple-choice filter left empty is no longer counted as applied. It used to add a
  blank chip under the toolbar and raise the active-filter count whenever another filter
  was set. A number filter set to `0` now counts as applied, where it used to be dropped.

## [v0.28.2] - 2026-10-13

### Fixed

- The packaged stylesheet has Tailwind's `text-wrap` utility. django-mvp-forms writes
  it on help text, on a checkbox's label, on the options of a radio or checkbox group
  and on a file field's removal checkbox, so that long text wraps. The stylesheet had
  no rule for it, so in a project without its own Tailwind build a sentence of help
  text stayed on one line and the form was wider than a phone screen.

## [v0.28.1] - 2026-10-09

### Added

- `mvp-table-page` on a table page and `mvp-table-pager` on its pager, and
  `mvp-table-over-top` and `mvp-table-over-side` on the table's scroll region while it
  is scrolled, for a stylesheet to select on.

### Changed

- On an installable app, the browser toolbar follows the applied theme. Once a page has
  loaded, the `theme-color` tag takes the colour of the application header, and takes it
  again whenever the visitor changes theme, where it held `pwa.theme_color` in every
  theme. `pwa.theme_color` is still the manifest and launch-screen colour, and the tag's
  value until the page has loaded. See
  [The toolbar colour follows the theme](docs/installable-app.md#the-toolbar-colour-follows-the-theme).
- A formset row's heading sits closer to its first field. The space between them was
  as wide as the space between two fields, so the heading did not read as belonging to
  the row under it.
- A rows-only page with one row set no longer draws that set's heading and divider. The
  page title already names the rows, and there are no parent fields to separate them
  from. A set that follows parent fields, and every set on a page with several, keeps
  its heading. See [The rows-only page](docs/formsets.md#the-rows-only-page).
- The table page is one surface in every theme. Its toolbar, rows and pager are drawn
  in the page's own background (`--root-bg`), where they were fixed to `base-100`, and
  the heading and footer rows share it, where they were `base-200`. On a theme that
  puts the page on another surface the page no longer breaks into bands.
- The table page's edges are hairlines, where they were `base-300` lines. The heading
  row takes a small shadow while rows are scrolled under it, and a pinned column takes
  one while the table is scrolled sideways. See
  [Surfaces and edges](docs/integrations.md#surfaces-and-edges).
- A table row under the pointer is tinted with the theme's text colour, where it took
  `base-200`, so the tint is as visible in one theme as in the next.

### Removed

- The demo's pages for button, link, badge, alert, divider and mockup. Those components
  come from daisy-cotton, which documents them. The demo's Components section now lists
  only what this package provides.

## [v0.28.0] - 2026-10-08

### Added

- A theme can colour the header, the mobile dock and the sidebar. Each paints itself from
  the theme's own properties, so a theme recolours one by setting those properties under
  the region's class, for example `[data-theme="mine"] .mvp-sidebar { --color-base-200: ... }`.
  Buttons, menus and panels drawn in the region follow. See
  [Coloring the header, the dock and the sidebar](docs/theming.md#coloring-the-header-the-dock-and-the-sidebar).
- `.mvp-dock` on the mobile dock and `.mvp-sidebar-footer` on the sidebar's footer strip,
  for a stylesheet to select on.
- The table page's toolbar opens and closes. A button at the end of its bar hides the
  panel holding search, filter and add, which gives that height to the rows, and the
  choice is remembered in the browser. While a search or filter is applied the bar says
  how many, open or closed. See
  [The toolbar opens and closes](docs/integrations.md#the-toolbar-opens-and-closes).
- The table page shows the applied search and filters in its toolbar, each as a control
  that removes it, as the list page does.
- Template blocks for each part of the table page's toolbar: `page.toolbar`,
  `page.summary`, `page.panel`, `page.search`, `page.controls` and `page.refinements`.
  See
  [Putting your own controls in the toolbar](docs/integrations.md#putting-your-own-controls-in-the-toolbar).
- `<c-mvp.page.table.toolbar>`, the band above a full-page table.
- On a phone, the pager's page number is a select holding every page, so any page is
  one choice away. This applies to list and table pages.
- A `size` attribute on `<c-mvp.pagination>`, `<c-mvp.pagination.compact>` and
  `<c-mvp.page.list.footer>`.
- Template blocks for the regions of the sidebar and the navbar: `app.sidebar.header`,
  `app.sidebar.body`, `app.sidebar.footer`, `app.navbar`, `app.navbar.start`,
  `app.navbar.center` and `app.navbar.end`. A block left empty draws the packaged region,
  and a filled one replaces it. `app.messages` wraps the message toasts. See
  [Template blocks](docs/layout.md#template-blocks).
- `<c-app.sidebar>` takes `header`, `body` and `footer` slots, and `<c-app.navbar>` takes
  `start`, `center` and `end`.
- An `app.breadcrumbs` block, and a matching `breadcrumbs` slot on `<c-app.navbar>`, so a
  template can give a page its breadcrumb trail when the view declares none. The block
  holds `<c-breadcrumbs.item>` steps, and a filled block replaces the view's trail. See
  [Breadcrumbs](docs/layout.md#a-trail-from-a-template).
- The demo project has a Layout group that draws the shell, the sidebar and the header
  with their blocks, and gives an example override for each.

### Changed

- The header and the mobile dock take the page's background (`--root-bg`), where they
  took `base-100`. The two are the same colour unless a theme sets `--root-bg`, and in
  that theme the header and dock now match the page.
- The header, the dock and the sidebar no longer carry `bg-base-100` or `bg-base-200`.
  Their default classes are `mvp-header-bg`, `mvp-dock-bg` and `mvp-sidebar-bg`, which
  are the new defaults of `layout.navbar.class`, `layout.dock.class` and the sidebar's
  `bg` attribute. A stylesheet that selected a region by its old background class, such
  as `.mvp-sidebar > .bg-base-200:last-child` for the footer, selects `.mvp-sidebar-footer`
  instead. A project that sets a class of its own is unaffected.
- A dropdown panel takes its text colour from the theme where it sits. It used to
  inherit it, so a panel opened from a header with its own text colour was drawn in that
  colour on the theme's surface.
- **The table page is laid out again.** The title, the info icon and a count of the
  records sit in one bar. Search, filter and add sit in a panel under it, with add
  beside filter. The pager is the list page's: the range shown and numbered pages on a
  wide screen, Previous, a page picker and Next on a phone, and nothing for a single
  page. See [django-tables2](docs/integrations.md#django-tables2).
- On a table page, `page.actions` is now an empty block at the end of the toolbar's bar.
  The add button moved to `page.controls`. A template that overrode `page.actions` to
  add a button beside the others should override `page.controls`.
- A table's footer row stays at the bottom of the table area when the rows do not reach
  it, and a table with no rows shows its empty state between the heading row and the
  footer row. The empty state is the list page's, including its nothing-matches form.
- The table area no longer reserves space for a scrollbar it is not showing.
- The heading and footer rows of a table in `<c-mvp.addons.django-table>` are tinted,
  and a row is highlighted under the pointer.
- With `table-pin-cols`, only the heading of a row-header column stays in view on
  sideways scroll. Every heading used to stick to the edge. The footer cell under a
  row-header column is now a `<th scope="row">` and stays with the column. On a narrow
  screen a pinned column is held to under half the width.
- The filter dialog opens as a panel at the trailing edge of the screen, with a close
  button, on list and table pages. Its submit button is the default size.
- `<c-mvp.page.list.footer>` no longer adds a top margin of its own. Pass
  `class="mt-5"` where you call it yourself.
- **Breaking:** the app shell's components lose the `mvp.` prefix. `<c-mvp.app>` is
  `<c-app>`, `<c-mvp.app.sidebar>` is `<c-app.sidebar>`, and so on for the header, main,
  footer and dock. `<c-mvp.app.header.navbar>` is `<c-app.navbar>`. The templates moved
  from `cotton/mvp/app/` to `cotton/app/`, so a project's override moves with them.
- **Breaking:** the navbar has one widget list, `layout.navbar.end`, drawn at every
  width. `layout.navbar.desktop.end` and `layout.navbar.mobile.end` are no longer read, and
  setting either one raises an `MVPDeprecationWarning`.
  The navbar hides no widget on a narrow window, so a widget that should give way there
  hides itself or is left off the list. See
  [Navbar widgets](docs/layout.md#navbar-widgets).
- **Breaking:** the `app.header.widgets` block is `app.navbar.end`. Its content is now
  shown at every width.
- **Breaking:** `<c-app.header>` has no `right` slot. Put that content in the `end` slot
  of `<c-app.navbar>`.

### Fixed

- A table page fetched every row of its table to work out `result_count`, on every
  request, whatever the page size. It now counts them with the query the pager already
  runs. `get_result_count()` is the hook a view overrides to count another way.

## [v0.27.1] - 2026-10-07

### Changed

- Account Center pages are as wide as a form page, a 672px column, instead of the
  standard container.

### Fixed

- An Account Center page that fills `content` instead of `account.content` keeps the
  layout's container. It used to replace it, so the page ran the whole width of the
  screen with no padding. Every django-allauth page fills `content`. The layout now
  fills `app.main`, so a project `base.html` that replaces the `app` block has to keep
  an `app.main` block inside it. See
  [A page against the layout](docs/account-center.md#a-page-against-the-layout).

## [v0.27.0] - 2026-10-07

### Added

- The search term and each applied filter are shown under a list page's toolbar, each as a
  control that removes it, with "Clear all" once there are two. Clearing a filter no
  longer means opening the filter dialog.
- `refinements`, `clear_refinements_url` and `result_count` in every list view's context,
  with `get_refinements()` and `get_url_without()` as hooks. With django-filter,
  `get_filter_label()`, `get_filter_display()` and `get_filter_params()` decide how one
  filter reads. See
  [What the view tells the template](docs/views.md#what-the-view-tells-the-template).
- A block around each part of `list_view.html`: `page.toolbar`, `page.search`,
  `page.summary`, `page.controls`, `page.refinements`, `page.results`, `page.empty` and
  `page.pagination`. See [Replacing part of the page](docs/views.md#replacing-part-of-the-page).
- `<c-mvp.page.list.toolbar>`, `<c-mvp.page.list.summary>`,
  `<c-mvp.page.list.refinements>`, `<c-mvp.page.list.footer>` and
  `<c-mvp.pagination.compact>`.
- An `inline_actions` attribute on `<c-mvp.page.title>`, an `empty` slot on
  `<c-mvp.page.list>`, and `class` and `input_class` on the list search box.

- A `page_width` setting on every page view, taking a `PageWidth` from `mvp.views`:
  `NARROW` (a 672px column), `MEDIUM` (896px), `WIDE` (the standard container) or `FULL`
  (the whole screen). Form, create, update and delete pages default to `NARROW` and every
  other page to `WIDE`, so a view that sets nothing looks as it did. `get_page_width()` is
  the hook for a width that depends on the request. See
  [Page width](docs/views.md#page-width).
- A `width` attribute on `<c-mvp.container>` taking the same four names, for a page
  written by hand.
- A start-up check on the `daisy_cotton` line in `INSTALLED_APPS`. `mvp.E002` is an error
  when `daisy_cotton` is missing, and `mvp.W001` is a warning when it is listed above `mvp`.
  Both can be silenced by identifier in `SILENCED_SYSTEM_CHECKS`. See
  [Troubleshooting](docs/troubleshooting.md#start-up-checks).

### Changed

- **The list page is laid out again, for phones and wide screens alike.** The add button
  stays at the end of the title row at every width. Search, a count of the records, sort
  and filter sit in a toolbar under the title. The pager is numbered on a wide screen and
  is Previous, "Page 2 of 6", Next on a phone, and it is not drawn for a single page. See
  [How a list page is laid out](docs/views.md#how-a-list-page-is-laid-out).
- The "Showing 1-10 of 32 products" line above the results is replaced by a count in the
  toolbar ("32 products", or "3 results" once a search or filter is applied) and the
  range at the foot of the page.
- A list with no records and no search or filter applied draws no toolbar.
- The list page's empty state is drawn across the full width, outside the grid, under an
  `h2`. A search or filter that matches nothing gets its own message and a link that
  clears it.
- The add button on list and table pages is the primary colour in both its forms.
- `clear_filters_url` now removes every query parameter of a filter drawn with several
  inputs. A `RangeFilter`'s `_min` and `_max` used to be left in the URL.
- In a list template of your own, `<c-mvp.page.list.actions />` still draws all four
  controls in one row. The packaged page now places them separately.

- **Breaking: the `fluid` attribute is gone from `<c-mvp.container>` and `<c-mvp.page>`.**
  Write `<c-mvp.container width="full">` where a container had `fluid`. On `<c-mvp.page>`
  it only added side padding, and the container inside the page now decides the width.
- On a form page, anything in the `page.header` block and the footer toolbar sit in the
  same column as the form. They spanned the full container before. A project template
  that restates `page.content-wrapper` to widen a form page is now held to the narrow
  column by the container around it. Set `page_width` on the view and drop the override.
- Form pages are drawn in one centred column, `max-w-2xl` wide, in place of a
  left-aligned form up to `max-w-4xl` under a full-width title. The title, the form and
  its buttons share the column on create, update, delete and plain form pages. The
  buttons sit in a row from `md` up, with space above them, and stack at full width
  below it. They were stacked at every width. See
  [Layout](docs/layout.md#form-pages-sit-in-a-narrower-column).
- The space above the page title is `2rem` from `md` up on every page built on
  `page_view.html`. It was `1rem` at every width, and still is on a small screen.

- **Breaking: django-mvp depends on [daisy-cotton](https://pypi.org/project/daisy-cotton/).**
  It is installed with the package, at `>=0.1.3,<0.2`. Installing it changes nothing on a
  page by itself; the sixteen basic components then come from it, as the entry below says.
  See [ADR 0031](docs/adr/0031-daisy-cotton-is-a-runtime-dependency.md).

  **On upgrade**, add one line to `INSTALLED_APPS`, directly below `"mvp"`:

  ```python
  INSTALLED_APPS = [
      ...
      "mvp",
      "daisy_cotton",
      ...
  ]
  ```

  Without it, daisy-cotton's components are not found.

- The prebuilt stylesheet now styles every class daisy-cotton's components can render. Before,
  82 breakpoint forms such as `md:card-side`, eight plain utilities and `menu-paged` had no
  rule, so a component that used one looked unstyled. The stylesheet is now built with
  daisyUI 5.7.0, which `menu-paged` needs. No class the previous release styled was removed.

- `python manage.py mvp_tailwind` now scans daisy-cotton's templates as well. The generated
  entry has one more `@source` line, after the form pack's, and `--paths` prints a fourth
  line, daisy-cotton's templates directory. The first three lines are unchanged. The preset
  the entry imports also lists the classes daisy-cotton builds at render time, so a project
  that builds its own stylesheet gets the same coverage as the prebuilt one. Such a project
  needs daisyUI 5.7 or later and should re-run the command to pick up the new line.

- **Breaking: every component the package keeps is now under `mvp.`.** `<c-card>` is
  `<c-mvp.card>`, `<c-page.list>` is `<c-mvp.page.list>`, so the tag says which package a
  component comes from. No component the package keeps shares a name with one of
  [daisy-cotton](https://github.com/django-mvp/daisy-cotton)'s any more, the icon excepted.
  The templates moved from `mvp/templates/cotton/` to `mvp/templates/cotton/mvp/`. What a
  component renders and accepts is unchanged. The old names are not kept as aliases: a tag at
  an old name raises `TemplateDoesNotExist`, unless daisy-cotton is installed and has a
  component of that name (see below). See
  [ADR 0030](docs/adr/0030-the-packages-components-carry-a-prefix.md).

  Two groups did not move:

  - `<c-icon>` keeps its name for good. daisy-cotton ships a plain icon, and this package's icon
    replaces it by sitting at the same name, so every caller, daisy-cotton's own components
    included, reaches this one.
  - The basic components that come from daisy-cotton: `<c-alert>`, `<c-avatar.group>`,
    `<c-badge>`, `<c-breadcrumbs>`, `<c-breadcrumbs.item>`, `<c-button>`, `<c-divider>`,
    `<c-dock>`, `<c-dock.item>`, `<c-link>`, `<c-menu>` and `<c-mockup.*>`. They keep their
    tag names. Their attributes changed; see the entry below.

  **If daisy-cotton is installed**, check five tags first: `<c-card>`, `<c-modal>`,
  `<c-avatar>`, `<c-dropdown>` and `<c-menu.item>`. Left unchanged, each now resolves to
  daisy-cotton's component, which takes different attributes, so the page renders something
  different and raises no error. An override of one of these that you left at its old path
  now overrides daisy-cotton's component of that name, in daisy-cotton's own templates too.

  **Names outside a tag change as well.** None of these is translated, and nothing detects an
  old one:

  - A template override moves to the prefixed path. `templates/cotton/app/sidebar/footer.html`
    becomes `templates/cotton/mvp/app/sidebar/footer.html`. A file left at the old path is no
    longer used.
  - A component name in `MVP_CONFIG` is written in full, with the prefix. In
    `layout.navbar.mobile.end` and `layout.navbar.desktop.end`, `"actions.theme-controller"`
    becomes `"mvp.actions.theme-controller"`. A name of your own component is listed as it is.
  - A view that sets `htmx_form_component = "form"` sets `"mvp.form"` instead.

  Every moved component, one row per template under `mvp/templates/cotton/mvp/`:

  | Before | Now |
  | --- | --- |
  | `<c-actions.language-switcher>` | `<c-mvp.actions.language-switcher>` |
  | `<c-actions.language-switcher-modal>` | `<c-mvp.actions.language-switcher-modal>` |
  | `<c-actions.login>` | `<c-mvp.actions.login>` |
  | `<c-actions.search>` | `<c-mvp.actions.search>` |
  | `<c-actions.theme-controller>` | `<c-mvp.actions.theme-controller>` |
  | `<c-addons.django-table>` | `<c-mvp.addons.django-table>` |
  | `<c-addons.share-dropdown>` | `<c-mvp.addons.share-dropdown>` |
  | `<c-app>` | `<c-mvp.app>` |
  | `<c-app.dock>` | `<c-mvp.app.dock>` |
  | `<c-app.footer>` | `<c-mvp.app.footer>` |
  | `<c-app.header>` | `<c-mvp.app.header>` |
  | `<c-app.header.navbar>` | `<c-mvp.app.header.navbar>` |
  | `<c-app.main>` | `<c-mvp.app.main>` |
  | `<c-app.sidebar>` | `<c-mvp.app.sidebar>` |
  | `<c-app.sidebar.back>` | `<c-mvp.app.sidebar.back>` |
  | `<c-app.sidebar.footer>` | `<c-mvp.app.sidebar.footer>` |
  | `<c-app.sidebar.header>` | `<c-mvp.app.sidebar.header>` |
  | `<c-avatar>` | `<c-mvp.avatar>` |
  | `<c-backdrop>` | `<c-mvp.backdrop>` |
  | `<c-brand.icon>` | `<c-mvp.brand.icon>` |
  | `<c-brand.logo>` | `<c-mvp.brand.logo>` |
  | `<c-card>` | `<c-mvp.card>` |
  | `<c-card.wrapper>` | `<c-mvp.card.wrapper>` |
  | `<c-container>` | `<c-mvp.container>` |
  | `<c-data-field>` | `<c-mvp.data-field>` |
  | `<c-documentation>` | `<c-mvp.documentation>` |
  | `<c-dropdown>` | `<c-mvp.dropdown>` |
  | `<c-entrance>` | `<c-mvp.entrance>` |
  | `<c-entrance.background>` | `<c-mvp.entrance.background>` |
  | `<c-form>` | `<c-mvp.form>` |
  | `<c-form.field>` | `<c-mvp.form.field>` |
  | `<c-form.formset>` | `<c-mvp.form.formset>` |
  | `<c-form.formset.row>` | `<c-mvp.form.formset.row>` |
  | `<c-form.render>` | `<c-mvp.form.render>` |
  | `<c-grid>` | `<c-mvp.grid>` |
  | `<c-group>` | `<c-mvp.group>` |
  | `<c-layout.sidebar>` | `<c-mvp.layout.sidebar>` |
  | `<c-menu.collapse>` | `<c-mvp.menu.collapse>` |
  | `<c-menu.divider>` | `<c-mvp.menu.divider>` |
  | `<c-menu.group>` | `<c-mvp.menu.group>` |
  | `<c-menu.item>` | `<c-mvp.menu.item>` |
  | `<c-messages>` | `<c-mvp.messages>` |
  | `<c-modal>` | `<c-mvp.modal>` |
  | `<c-page>` | `<c-mvp.page>` |
  | `<c-page.content>` | `<c-mvp.page.content>` |
  | `<c-page.info>` | `<c-mvp.page.info>` |
  | `<c-page.list>` | `<c-mvp.page.list>` |
  | `<c-page.list.actions>` | `<c-mvp.page.list.actions>` |
  | `<c-page.list.actions.create>` | `<c-mvp.page.list.actions.create>` |
  | `<c-page.list.actions.filter>` | `<c-mvp.page.list.actions.filter>` |
  | `<c-page.list.actions.search>` | `<c-mvp.page.list.actions.search>` |
  | `<c-page.list.actions.share>` | `<c-mvp.page.list.actions.share>` |
  | `<c-page.list.actions.sort>` | `<c-mvp.page.list.actions.sort>` |
  | `<c-page.list.empty>` | `<c-mvp.page.list.empty>` |
  | `<c-page.title>` | `<c-mvp.page.title>` |
  | `<c-page.toolbar>` | `<c-mvp.page.toolbar>` |
  | `<c-pagination>` | `<c-mvp.pagination>` |
  | `<c-pagination.link>` | `<c-mvp.pagination.link>` |
  | `<c-pagination.wrapper>` | `<c-mvp.pagination.wrapper>` |
  | `<c-placeholder.card>` | `<c-mvp.placeholder.card>` |
  | `<c-rule>` | `<c-mvp.rule>` |
  | `<c-section>` | `<c-mvp.section>` |
  | `<c-section.hero>` | `<c-mvp.section.hero>` |
  | `<c-text>` | `<c-mvp.text>` |
  | `<c-toolbar>` | `<c-mvp.toolbar>` |
  | `<c-user.display.compact>` | `<c-mvp.user.display.compact>` |
  | `<c-user.sidebar-menu>` | `<c-mvp.user.sidebar-menu>` |

- **Breaking: the sixteen basic components come from [daisy-cotton](https://github.com/django-mvp/daisy-cotton),
  and take daisy-cotton's attributes.** This package no longer ships a template for any of
  them (#435). The tags keep their names: `<c-button>`, `<c-alert>`, `<c-badge>`,
  `<c-avatar.group>`, `<c-breadcrumbs>`, `<c-breadcrumbs.item>`, `<c-divider>`, `<c-link>`,
  `<c-dock>`, `<c-dock.item>`, `<c-mockup.browser>`, `<c-mockup.code>`,
  `<c-mockup.code.line>`, `<c-mockup.phone>`, `<c-mockup.window>` and `<c-menu>`. The
  minimum daisy-cotton version is 0.1.3, as the entry above says.

  **There are no aliases, and nothing reports an old name.** A component ignores an attribute
  it does not declare and writes it onto the element as an HTML attribute, so a page that still
  uses an old name renders without an error and without the effect. Search your templates for
  every name in this table, and for the tags that changed without an attribute name, below it.
  The same names move in an attribute dictionary a view passes from Python:
  `page_info_actions` (each entry is a button's attributes), `related_objects_attrs` (an
  alert's) and the extra keys of a `breadcrumbs` entry.

  | Tag | Former attribute | What to write now |
  | --- | --- | --- |
  | `<c-button>` | `full` | `block` |
  | `<c-button>` | `variant="ghost"`, `variant="link"` | the `ghost` or the `link` attribute |
  | `<c-button>` | `reverse` | the icon written in the button's content, after the text: `<c-button text="Next"><c-icon name="arrow-right" /></c-button>` |
  | `<c-button>` | `align` | nothing; it is removed with no replacement |
  | `<c-button>` | `condition` | an `{% if %}` around the tag |
  | `<c-alert>` | `variant` of `primary`, `secondary`, `accent` or `neutral` | one of `info`, `success`, `warning`, `error`, or no variant |
  | `<c-avatar.group>` | `size` | the overlap class, in `class`: `-space-x-2`, `-space-x-4`, `-space-x-6`, `-space-x-8`, `-space-x-10`, `-space-x-12` for `xs`, `sm`, `md`, `lg`, `xl`, `xxl`. A group with no `size` was `md`, so it now needs `class="-space-x-6"` to overlap as before |
  | `<c-breadcrumbs.item>` | extra attributes, which reached the link | extra attributes, which now reach the list item |
  | `<c-divider>` | `label` | `text` |
  | `<c-divider>` | `position` | `placement` |
  | `<c-divider>` | `vertical` | `horizontal`; the two names have swapped meaning, see below |
  | `<c-link>` | no `href`, which meant `#` | an explicit `href`; without one the link has no `href` attribute |
  | `<c-dock>` | no `class`, which meant the configured dock class | the class passed by the caller, `:class="mvp_config.layout.dock.class"` for the configured one |
  | `<c-mockup.code.line>` | no `prefix`, which meant a shell prompt | `prefix="$"` on a line that shows a command |
  | `<c-menu>` | `label` | an accessible name from the caller: `aria-label` on the tag, or a `<nav>` around it |
  | `<c-menu>` | `grow`, `responsive` | `class="grow"`; `horizontal="lg"` (or another breakpoint) in place of `responsive="lg"` |

  **The divider's `vertical` and `horizontal` swapped meaning.** What this package called
  `vertical`, a vertical line between items side by side, is daisy-cotton's `horizontal`.
  daisy-cotton's `vertical` is a horizontal line between stacked items. A divider left with
  `vertical` therefore draws the line the other way round, with no error. Move every
  `vertical` to `horizontal`.

  **Other differences a page may show:**

  - `<c-badge>` is a `<span>` and passes extra attributes through. It was a `<div>` that
    kept only its declared attributes.
  - `<c-dock>` is a `<nav>` with an accessible name. It was a `<div>`.
  - `<c-menu>` no longer adds `w-full` or `role="navigation"`; pass `class="w-full"` where the
    menu has to fill its parent.
  - A breadcrumb step no longer wraps its text in a `<span>` with the class
    `mvp-breadcrumb-text`, and `<c-breadcrumbs>` no longer adds `text-sm`. The header passes
    it; a trail of your own needs `class="text-sm"` to stay the same size.
  - `<c-mockup.window>` and `<c-mockup.phone>` no longer centre their content or fix its
    height.
  - A button takes `size` from `xs` to `xl`, and a badge too. Both stopped at `lg`.

  **An override of one of these tags keeps winning.** A project template at `cotton/button.html`,
  or at the path of any of the sixteen, still replaces daisy-cotton's. It now also answers when
  one of daisy-cotton's components draws that tag inside itself: the dismiss button in an alert,
  the close button in its modal, the trigger of its dropdown. An override that declares fewer
  attributes than daisy-cotton's template can break those components. See
  [Overriding one of these tags](docs/components.md#overriding-one-of-these-tags).

  **The prebuilt stylesheet no longer carries six classes that only the removed templates
  wrote:** `bg-neutral-900`, `flex-row-reverse`, `h-80`, `place-content-center`,
  `text-white` and `mvp-breadcrumb-text`. A template of yours that wrote one of them by hand
  needs `python manage.py mvp_tailwind` and your own stylesheet.

  **Known gaps**, both waiting on daisy-cotton:

  - The dock's sidebar toggle cannot be used from the keyboard. It could not before either: it
    took focus and did nothing. It now takes no focus. Waiting on
    [daisy-cotton#135](https://github.com/django-mvp/daisy-cotton/issues/135).
  - `<c-alert>` with a `variant` outside `info`, `success`, `warning` and `error` raises an icon
    lookup error when `DEBUG` is off, as this package's former alert did. Django messages are
    not affected: a message at any other level tag is drawn as a plain alert. Waiting on
    [daisy-cotton#136](https://github.com/django-mvp/daisy-cotton/issues/136).

- **Breaking: the package's own menu and single-field components are removed in favour of
  daisy-cotton's (#498).** There are no aliases: a tag left at an old name raises
  `TemplateDoesNotExist`. The prefix table above lists these five under their `mvp.` names, and
  none of them exists any more.

  | Removed | What to write |
  | --- | --- |
  | `<c-mvp.menu.item>` | `<c-menu.item>`. `label` becomes `text`. `tip` becomes `data-tip` plus `class="is-drawer-close:tooltip is-drawer-close:tooltip-right"` on the entry. `badge` becomes a `<c-badge>` in the entry's slot. `href`, `active`, `icon` and `class` carry over |
  | `<c-mvp.menu.group>` | `<c-menu.title>` for a static heading, `<c-menu.submenu>` for a collapsible group |
  | `<c-mvp.menu.collapse>` | `<c-menu.submenu>` |
  | `<c-mvp.menu.divider>` | an empty `<li></li>` |
  | `<c-mvp.form.field>` | `<c-form.fieldset>`, `<c-form.label>` and `<c-form.input>`, or daisy-cotton's other `form.*` controls |

  Whole forms still render through `<c-mvp.form>`. `<c-mvp.dropdown>` stays, and so do the
  package's other components.

  **A row you add to the sidebar, or to the slot of `<c-mvp.user.sidebar-menu>`,** puts its
  label in a `<span>`, because the collapsed icon rail hides the span:
  `<c-menu.item icon="…" href="…"><span>Label</span></c-menu.item>`. See
  [Rows you add to the sidebar](docs/components.md#rows-you-add-to-the-sidebar).

  **Markup that changed, for a project's own CSS, tests or overrides:**

  - Each sign-in field is a `<fieldset id="<id>-field">` holding a `<label>` and the input. The
    input keeps its id and name. Its errors are in an element with the id `<id>-field-errors`.
  - The list search input is `type="search"`. It was `type="text"`.
  - A disabled pagination control is a `<button>` with the native `disabled` attribute. It no
    longer has `btn-disabled`, `aria-disabled` or `tabindex="-1"`.
  - The two-theme toggle has `role="switch"`.
  - The current language button has `menu-active` instead of `active`, and the form wraps the
    whole list instead of sitting inside it.
  - Each option of the sort menu is a `<button>`. It was a `<span>`.
  - The data field's help text is an element with `role="tooltip"` inside a `tooltip` wrapper.
    It was a `data-tip` attribute on the heading.
  - The navbar's sidebar opener has the `drawer-button` class.
  - The htmx spinner has `role="status"` and an `aria-label`. It is still `aria-hidden`, so
    assistive technology skips it.
  - A sidebar row no longer has the `group` class, and a static group's heading text is no
    longer wrapped in a `<span>`.

### Fixed

- A Django message at a level tag a project added through `MESSAGE_TAGS` no longer raises. It is
  drawn as a plain alert.
- The errors of a single hand-written field were not tied to its control (#412). The sign-in
  fields now name their errors with `aria-describedby`, and a field written with
  `<c-form.fieldset id="…">` can do the same: the fieldset gives its errors the id `<id>-errors`.

## [v0.26.0] - 2026-10-04

### Changed

- **Breaking: forms are drawn by [django-mvp-forms](https://github.com/django-mvp/django-mvp-forms),
  not crispy-tailwind.** Every field, fieldset and layout object is now a daisyUI component that
  follows the project's theme. `crispy-tailwind` is no longer a dependency and
  `django-mvp-forms` is installed in its place. See
  [ADR 0029](docs/adr/0029-forms-are-drawn-by-django-mvp-forms.md).

  **On upgrade**, change three lines of settings:

  ```python
  INSTALLED_APPS = [
      ...
      "crispy_forms",
      "mvp_forms",  # was "crispy_tailwind"
  ]

  CRISPY_ALLOWED_TEMPLATE_PACKS = ["daisyui"]  # was ["tailwind"]
  CRISPY_TEMPLATE_PACK = "daisyui"  # was "tailwind"
  ```

  Without them the project does not start, because `crispy_tailwind` is no longer installed.
  Then check four things in your own project:

  - A template that loads `tailwind_filters`, or overrides a template under `tailwind/`, no
    longer works. Remove the load. Move an override to the matching template under `daisyui/`,
    listed in the django-mvp-forms README.
  - A package or project that declares `crispy-tailwind` as a dependency of its own for the
    sake of django-mvp's forms can drop it.
  - `mvp` no longer has to be listed above the template pack in `INSTALLED_APPS`.
  - A project that builds its own stylesheet should run `python manage.py mvp_tailwind` again.
    The entry it writes now scans the installed `mvp_forms` package as well.

- A `Fieldset` in a crispy layout is drawn as a daisyUI `fieldset` with a visible legend. It was
  a divider with the legend hidden.
- In the tabular formset layout a checkbox keeps its label at every width, because the checkbox
  is drawn inside it. Each row's help text is still hidden where the heading row carries it.
- `python manage.py mvp_tailwind --paths` prints three paths. The third is the installed
  `mvp_forms` package.

### Removed

- The five templates under `mvp/templates/tailwind/layout/` that corrected crispy-tailwind's
  help text, error ids, fieldset and select. django-mvp-forms needs none of them.

## [v0.25.2] - 2026-10-02

### Added

- `mvp/base.html` has an `app.dock` block around the mobile dock, so a page can drop the dock
  by overriding the block with nothing, as it already can with `app.footer`.

### Changed

- **The sidebar is larger below the sidebar breakpoint**, where it is an overlay drawer on a
  phone or tablet. It is `20rem` wide instead of `16.25rem`, its text is `1rem` instead of
  `0.875rem`, and every menu row and button is at least `2.75rem` tall. Nothing changes at
  and above the breakpoint. The custom properties `--mvp-sidebar-width`, `--mvp-sidebar-text`
  and `--mvp-sidebar-target` on the drawer set the three values.

## [v0.25.1] - 2026-09-29

### Added

- `MVP_CONFIG["layout"]["navbar"]["mobile"]["sidebar_toggle"]` chooses whether the header draws
  its own sidebar toggle below the sidebar breakpoint. It defaults to `False`.
- `<c-app.main>` is `relative`, so absolutely positioned page content anchors to the content
  area instead of the browser window (#420).
- `MVP_CONFIG["layout"]["navbar"]["class"]` and `MVP_CONFIG["layout"]["dock"]["class"]` set the
  background classes of the header and the mobile dock. `<c-app.header>` and `<c-dock>` take a
  `class` attribute that overrides them (#422).

### Changed

- **The header no longer carries a sidebar toggle below the sidebar breakpoint.** Header space on a
  phone is scarce and the mobile dock already ships a sidebar toggle. A project that has no dock,
  or has emptied it, keeps the header toggle with
  `MVP_CONFIG["layout"]["navbar"]["mobile"]["sidebar_toggle"] = True`. At and above the breakpoint,
  and under a breakpoint of `never`, nothing changes.

- **The header and the mobile dock are solid by default, in the page background colour**, instead
  of translucent and blurred. The blur did not hold up in an app installed on a phone, where the
  status bar and home indicator sit over the page's edges. To keep the old look, set
  `"navbar": {"class": "backdrop-blur"}` and `"dock": {"class": "bg-transparent backdrop-blur"}`
  under `MVP_CONFIG["layout"]` (#422).

- The Account Center's sidebar entry for its landing page is labelled "Account Center" instead of
  "Overview", and uses the `account_center` icon.

## [v0.25.0] - 2026-09-26

### Added

- **Mounted apps.** A package built on django-mvp declares itself as a `MountedApp` subclass (a
  name, an icon, its own menu, its URLs and a landing URL name as class attributes) . A project
  creates an instance and mounts it with one line in its own `urls.py`:
  `mount("literature/", LiteratureApp())`. It can change the instance with keyword arguments, such
  as `LiteratureApp(icon="journal")` (only attributes the class defines are accepted, and any
  other raises `TypeError`), or by subclassing. On the app's pages the sidebar draws the
  app's menu under a "Back to *site name*" link, and the page title becomes
  `<page title> | <app name> | <site name>` (` | <app name> | <site name>` for a page with no
  title). `literature.menu_item()` returns the host's own menu
  entry for the app, marked as current on every page of the app. Pages outside the app render as
  before. Mounting an app inside another mounted app is refused when the project starts.
  Mounting one app twice is unsupported, and not checked. The demo mounts a small library app from `demo/library/` so the running demo shows the
  sidebar, the back link and the host's entry in its sidebar. See
  [Mounted apps](docs/mounted-apps.md).

- **A mounted app can be the site.** `mount("", literature, main=True)` makes the app's menu the
  sidebar on every page that belongs to no other mounted app, with no back link and no app name
  in the title. The Account Center and other mounted apps still swap to their own menu. `AppMenu`
  is not drawn in a project with a main app. Two apps mounted with `main=True` are refused when
  the project starts. See [Mounted apps](docs/mounted-apps.md).

- **Limiting who can reach a mounted app.** Give a `MountedApp` a `check`: `True`, `False`, or a
  function of the request, such as `check=lambda request: request.user.is_staff`. Override
  `has_permission(request)` for a rule a function cannot express. Everyone it excludes gets no
  entry from `menu_item()` in any host menu, an anonymous visitor is sent to the sign-in page
  from the app's pages, and a signed-in person gets a 403. An app left at `check = True`
  is open to everyone. See [Mounted apps](docs/mounted-apps.md).

- **`mounted_app` and `mounted_menu` in every template.** The context processor
  `mvp.context_processors.mvp_config` adds the current page's mounted app and the menu to draw.
  Both are lazy, so nothing is looked up unless a template reads one. The sidebar reads them
  itself, so a `{% block app.sidebar %}` override that passes no `menu` keeps the swap.

- Django 6.1 is supported, and tested on every change alongside 5.2 and 6.0.

- **Installable app.** Set `MVP_CONFIG["pwa"] = {"theme_color": "#..."}` and the browser
  offers to install the project as an app; the manifest and worker are served by `mvp.urls`,
  so a project needs no second include. `MVP_CONFIG["site_name"]` and
  `MVP_CONFIG["short_name"]` name the application, and `theme_color`, which is required, is
  used for the manifest's theme and background colours, the `theme-color` tag and the padded
  images. A project replaces the worker or the head by overriding
  `mvp/pwa/sw.js` or `mvp/pwa/head.html`. See [Installable app](docs/installable-app.md).

- **`MVP_CONFIG["site_name"]`** sets the suffix of every page `<title>`, falling back to the
  current site's name as before.

- **`mvp.utils.reverse_or_none` and `mvp.utils.site_name`**, small helpers for reversing a URL
  name without raising and reading the current site's name with a host fallback.

- **`manifest.webmanifest` and `sw.js` in `mvp.urls`**, at the site root, only while
  `MVP_CONFIG["pwa"]` is set. The worker is also sent with a `Service-Worker-Allowed` header
  naming the site root, so it controls every page even if `mvp.urls` is mounted elsewhere.

- **A loading spinner in the header** that shows while any htmx request is in flight, at
  every width. It reacts to htmx's own `htmx-request` class, so a project's own indicators
  keep working. See [Loading indicator](docs/layout.md#loading-indicator).

- **`mvp_pwa_icons`, a management command** that renders the app's icons and Apple touch
  icon from the project's `brand/icon.svg`.

### Changed

- **The Account Center shows its menu in the sidebar, not beside the page.** The Account Center is
  now a mounted app: on its pages the sidebar draws `AccountCenterMenu` under a "Back to *site
  name*" link instead of `AppMenu`, and the navigation panel beside the content (a card on wide
  screens, a dropdown on narrow ones) is gone. `mvp/account/base.html` keeps its name and its
  `account.content` block, so a page written against it renders unchanged, now inside a container
  that draws nothing else. The landing page's tab title is `| Account Center | <site name>`, and the
  landing's URL name is still `account-center`. A page an installed app adds to the Account
  Center from its own URLs joins it when `AccountCenterMenu` has an entry for it, with no change
  to the app. A page that draws its own copy of `AccountCenterMenu` now shows the menu twice, in
  the sidebar and in its own copy, and should drop its copy. See
  [Account Center](docs/account-center.md) and [Mounted apps](docs/mounted-apps.md).

- **`<c-app.sidebar>`'s `menu` attribute defaults to empty instead of `"AppMenu"`.** An empty
  `menu` draws the current mounted app's menu, read from the context processor's
  `mounted_menu`, and `AppMenu` on every other page. A page that passes `menu` explicitly keeps
  that menu, with no back link. `mvp/base.html` now wraps the title in a `head.title` block, and
  `mvp/error_base.html` overrides that block instead of `title`. A project that overrides
  `mvp/error_base.html` and sets its own `title` block is unaffected.

- The package is built with hatchling instead of poetry-core, and developed with uv instead of
  Poetry. The wheel contains the same files as before. The source distribution does too, plus the
  repository's `.gitignore`, which hatchling includes so that a build from it leaves out the same
  files.

- **`mvp.urls` is mounted at the site root.** Include it as `path("", include("mvp.urls"))`.
  The URLconf now places the Account Center under `account/` itself, so the landing page,
  sign-in and sign-out keep their `/account/`, `/account/login/` and `/account/logout/`
  addresses, and the package can serve other routes at the addresses they need. A project that
  includes it as `path("account/", include("mvp.urls"))` gets `/account/account/` and has to
  change the prefix to `""`. URL names are unchanged.

### Fixed

- **An empty `MenuGroup` or `MenuCollapse` no longer draws as a dead button.** A group or
  collapse with no visible children, whether it never had any or lost them all to their checks,
  is left out of the menu, so a section can be declared before its first page exists.
- **`c-menu.item` writes no `href` when it has none.** An item without a URL used to render as
  `<button href="None">`.

## [v0.24.0] - 2026-09-23

### Added

- **`app_is_installed` is exposed to templates as a filter.** Wraps
  `mvp.utils.app_is_installed` unchanged, so a template can ask
  `{% if "allauth.mfa"|app_is_installed %}` — the question the Account Center's own
  card mechanism needs, to tell "nothing here yet" apart from "this project doesn't
  have that app at all."

- **The sidebar user menu shows an "Admin Site" link for staff**, directly below
  Account Center, once `django.contrib.admin`'s URLs are mounted — being in
  `INSTALLED_APPS` alone is not enough.

- **Packaged sign-in and sign-out pages, for development.** Mounting the Account
  Center's URLconf now also registers `account_login` and `account_logout`, so a page
  guarded by `LoginRequiredMixin` is reachable before your project installs an
  account-management app. Set `LOGIN_URL = "account_login"` beside the include — see
  [Account Center](docs/account-center.md#signing-in-during-development). Installing
  `allauth.account` stands the packaged pages down in favour of its own.

### Changed

- **A declared `order_by` may carry a tiebreak.** `OrderMixin`'s `orm_expression`
  accepts a sequence as well as a single value, unpacked into
  `queryset.order_by(*expression)`. A single-column ordering is not a total order
  unless that column is unique, so a stable default ordering needs a tiebreak to stay
  stable under pagination. Every existing single-value declaration keeps working
  unchanged.

- **`c-page.list` takes its row template from its `card` attribute.** It used to reach
  past that attribute for a `list_item_template` key in the surrounding view context, so
  the component only worked on a page served by a view that set that key. A project that
  overrode `list_view.html` and kept the `card` attribute needs no change; one that
  wrote its own `<c-page.list>` relying on the context key must now pass `card`.

- **`c-modal` no longer accepts `fade`.** It was Bootstrap's animation class and nothing
  has read it since the move to daisyUI, which animates a dialog itself. Passing it did
  nothing, and — because the component declared it — it did not reach the element either.

### Fixed

- **Dock menu items forward `attrs` to the rendered element.** `menus/dock/item.html`
  only passed `label`, `icon`, `href`, `active` and `toggle` to `<c-dock.item>`, so an
  `attrs` key in a menu item's `extra_context` — an Alpine directive to open a modal, an
  `aria-label` override, a `data-*` hook — never reached the page. A dock item could
  only navigate or toggle the sidebar drawer.

- **The dock now hides and shows at the configured sidebar breakpoint**, instead of a
  hardcoded `md` (768px) of its own. A project configuring
  `MVP_CONFIG["layout"]["sidebar"]["breakpoint"]` to anything other than `md` — `lg`,
  the shipped default, included — had a viewport band where neither the dock nor the
  desktop header widgets were visible.

- **`{% show_code %}` no longer raises `TemplateDoesNotExist` outside this repository.**
  The tag rendered through `cotton/documentation.html`, which existed only in the demo
  project and was never part of the distributed package — any project that installed
  django-mvp and called the tag got a 500. The template now ships at
  `mvp/templates/cotton/documentation.html`, alongside the package's other components,
  and a project that wants a different presentation can override it at the same path.

- **The shell no longer raises `KeyError: 'request'` when rendered without a request.**
  It draws no menu instead. Django renders the production error page in exactly that
  context — `django.views.defaults.server_error` calls `template.render()` with no
  context and no request — so a project building its error page on this shell lost the
  real error at exactly the moment it mattered most. The cause was in django-flex-menus,
  whose `process_menu` read `context["request"]` directly, and the floor moves to 0.4.5
  to pick up the fix.

- **A select widget carrying its own template now renders that template**, instead
  of crispy-tailwind's bare `<select>` built from the field's choices and
  attributes. django-tomselect is the reported case: its template is a `<select>`
  followed by the script that configures the control, and the script never arrived.
  An ordinary `ChoiceField` or `MultipleChoiceField`, using one of Django's built-in
  widgets, still renders through crispy-tailwind's own markup.

- **A field's error text is announced by screen readers again.** Django 5.2 composes
  `aria-describedby` from the help-text id and `{auto_id}_error`, and expects the
  form template to render the error container under that second id.
  crispy-tailwind's own templates still mint `error_{counter}_{auto_id}`, so
  `{auto_id}_error` was never rendered and a screen reader announced a field as
  invalid without ever reading why. **Breaking:** the old per-error
  `error_{counter}_{auto_id}` ids (for example `error_1_id_myfile`) are gone —
  the error container now carries only `{auto_id}_error`, with no id on the
  individual `<p>` elements inside it.

- **Six components declared attributes their templates never read.** Setting one did
  nothing, and because a declared name is held back from the attribute pass-through, it
  never reached the rendered element either — there was no error and nothing on the page
  to show the value had been discarded. `c-page.title` now writes a caller's `class` and
  every other attribute onto its root element; `c-mockup.code.line` takes its prompt
  character from `prefix`; `c-page.list.actions.create` draws the glyph named by `icon`;
  `c-pagination` passes `label` to the `<nav>` it draws, which is how a page with two
  pagers gives each one a distinct accessible name. A test now fails the build when a
  component declares a name its own template does not read.

- **The page title block carries only the attributes it draws with.** `page_view.html`
  used to hand it the whole page context, which was harmless while the block wrote
  nothing it was given and would otherwise have put the breadcrumb trail into an HTML
  attribute on every page. It is now handed the title, the subtitle and the page info,
  one named attribute at a time.

- **The inline create modal is headed by the view's `create_modal_title`.** The view had
  been resolving that title into the context and no template read it, so every create
  dialog was headed with the button's short label — "Add" rather than "Add Product".
  `create_modal_title` is documented for the first time in `docs/views.md`.

- **The sidebar user menu's log-out row is drawn only when it can work.** The row is a
  submit button bound to a hidden form, and that form was already conditional on
  `account_logout` reversing while the button was not — so a project without that URL
  name got a log-out row that silently ignored every click. The row now follows the same
  rule as every other row in the menu, and the divider above it renders only when it has
  something to separate. The `account_logout` requirement is documented for the first
  time in `docs/account-center.md`.

- **`MVPDeleteView` refuses a delete blocked by `on_delete=RESTRICT`, instead of raising.**
  It already caught Django's `ProtectedError` for `PROTECT` relations and rendered the
  refusal page; `RestrictedError` reached neither the GET nor the POST handler and
  surfaced as a 500 on both.

- **The default avatar resolver names its size parameter `size`, not `height`.** Nothing
  passed a height — the template tag hands it the size token it received (`"sm"`,
  `"md"`, ...), and `docs/configuration.md` already documented the signature as
  `(user, size)`. A project copying this resolver's shape for its own
  `brand.avatar_resolver` read `height` as the parameter name to use.

- **The delete confirmation page's Back button no longer renders with an empty
  `href`.** On a page whose action directory carries no `list` entry, the button used
  to fall back to `""`, reloading the current page — the worst possible dead control on
  a page whose point is letting someone cancel. It now falls back to the object's own
  `get_absolute_url()` before giving up, and the template renders no Back button at all
  when neither is available.

## [v0.23.0] - 2026-09-15

### Added

- **A table declares which of its columns identify a row, with `row_headers` on its
  `Meta`.** Those columns' body cells render as `<th scope="row">` rather than `<td>` —
  the markup a screen reader announces the rest of the row against, and the markup
  daisyUI's `table-pin-cols` needs before it can keep a column in view while a wide
  table scrolls sideways. `table-pin-cols` is safelisted for projects that build their
  own stylesheet. A name that is no column of the table raises rather than being ignored.

- **`<c-actions.theme-controller>` takes `compact`, `valign` and `halign`.** `compact`
  renders the two-theme switcher as a single square icon button instead of an icon, a
  checkbox and a second icon side by side, which is what lets it sit in the sidebar
  footer beside the user's name. `valign` and `halign` place the panel of the menu
  form, so a control near the bottom of the page can open upward. The existing shape
  is unchanged where none of the three is passed.

- **`<c-actions.language-switcher-modal>` takes `size`.** Its globe button otherwise
  renders at `c-button`'s default, which is 40px square — visibly larger than a
  neighbouring control set to `sm`. Unset, it behaves as before.

- **`<c-actions.login>` takes `variant` and `full`.** The sidebar footer draws it as a
  filled primary button, because signing in is the one thing that footer wants a
  signed-out visitor to do. Both unset, it renders exactly as it did, which is what
  the navbar keeps.

- **`docs/configuration.md`, `docs/icons.md` and `docs/troubleshooting.md`.** The
  complete `MVP_CONFIG` key reference, how an icon name resolves and what to change
  to use a different set, and the common symptoms with their causes. All three were
  previously documented only for coding assistants.

### Changed

- **The sidebar footer is a fixed composition**: a row holding the signed-in user's
  menu (or a log-in button for a visitor), a theme control and a language control,
  filling the sidebar's width. A footer's composition is presentation, and a
  template override already expresses it completely, so a settings list was the
  wrong mechanism for the job. Change what the footer shows by overriding
  `templates/cotton/app/sidebar/footer.html`.

- **The signed-in user's sidebar-footer trigger is one compact line**: avatar plus
  name, no email. The wider row this replaces was designed for a footer with room
  to spare, which the fixed composition above no longer has once it shares the row
  with the theme and language controls.

- **There is one description of this package, and `docs/` is it.** Every public
  surface is now documented there and nowhere else. `skills/django-mvp/SKILL.md`
  remains, as a map over those pages — what to get right first, a quickstart, and a
  routing table — and carries no reference material of its own. Two hand-written
  descriptions of the same code drifted apart twice in six months, and the same
  eleven wrong claims had to be found separately in each. Nothing a project depends
  on changed; the pages a reader is sent to are the ones that were already there,
  now complete.

### Removed

- **BREAKING: `MVP_CONFIG["layout"]["sidebar"]["footer"]` no longer has any effect.**
  See "The sidebar footer is a fixed composition" above.

  **On upgrade**, a project that sets it gets an `MVPDeprecationWarning` naming the
  replacement, and the setting is discarded — no template reads it. Move whatever
  the list configured into an overridden `templates/cotton/app/sidebar/footer.html`.

- **BREAKING: `has_<action>_permission` is no longer read.** The five attributes
  were renamed to `show_<action>_action` in 0.16 and kept working since, which the
  release notes of the time said would end at 0.18. It did not, and four places went
  on saying otherwise for six minor releases.

  **On upgrade**, a view that still sets one of the old names raises
  `ImproperlyConfigured` naming the view and the attribute to rename. It raises
  rather than ignoring the name, because ignoring it would draw a link the project
  had switched off — an error is the only outcome that cannot quietly reveal
  something. Renaming the attribute is the whole migration: the accepted values and
  the callable signature are unchanged.

- **`skills/django-mvp/references/`.** Its contents now live in `docs/`. See "There
  is one description of this package" above.

### Fixed

- **A column heading that resolves to a falsey value renders an empty heading cell
  instead of printing the value.** A column declared `verbose_name=False` printed the
  word "False". The cell itself is unchanged, so the column keeps its width and its
  position, and an orderable column keeps its sort control.

- **A long breadcrumb trail shrinks instead of drawing a horizontal scrollbar.** Each
  crumb now gives up width and ellipsises its own text before the next one does, so the
  whole path and its separators stay visible at widths where the trail previously had
  less room than it needed. Horizontal scrolling is still there as the last resort, for
  a width where even every crumb truncated will not fit.

- **Every menu rendered through the sidebar renderer now carries its own accessible
  name**, instead of every one of them announcing "Main Navigation" regardless of which
  menu it was. `AppMenu` and `AccountCenterMenu` carry a real, translated name; a
  project rendering a second menu through the same renderer gives it one the same way.
  Also fixed a second, unnamed navigation landmark this uncovered around the sidebar's
  menu.

- **The list view's action row is consistently sized.** The filter, create and sort
  controls, and the search action's submit button, passed `small`/`large` — attributes
  `c-button` does not declare — which Cotton forwarded straight through as invalid HTML
  and left every one of them at the button's default size. They now use the declared
  `size` attribute, and the row is small throughout to match the share dropdown, which
  already was.

## [v0.22.0] - 2026-09-15

### Added

- **The Account Center**: an account area that comes with the shell, so any installed app
  can add a page to it without adopting django-accounts-center first. A project includes
  the new `mvp.urls` at a prefix of its own choosing; the landing page renders inside the
  usual application shell, with a navigation panel beside its content, and requires a
  signed-in user. `AccountCenterMenu`, declared beside `AppMenu` and `MobileFooterMenu`, is
  how an installed app adds to it. See [Account Center](docs/account-center.md).

  An installed app adds a page to the area with two declarations: an entry appended to
  `AccountCenterMenu` from its own `menus.py`, and a page extending
  `mvp/account/base.html`. That page comes back carrying the area's navigation panel and
  its entry marked as the one being viewed. The trail above the content is the page's own
  affair, declared with `breadcrumbs` the way any other page built on this package already
  is — the area supplies no mixin for it. An entry can carry a per-request check and appear
  only for the people it applies to.

  An app puts a card on the landing page by shipping its own copy of the landing page's
  template, extending the same name, and adding to its card block through
  `{{ block.super }}`. Django resolves a same-name `{% extends %}` to the next template in
  the loader path, so several apps chain this way. Any installed app can contribute one,
  whether or not it also adds a menu entry.

  `AccountCenterMenu` shares its name, and `account_center`/`overview` share their icon
  keys, with django-accounts-center's own declarations. Releases of that package through
  v0.7.1 still declare both; whichever one a project has installed last wins the name
  under django-flex-menus' lookup and the icon under django-easy-icons' pack merging. A
  future django-accounts-center release drops its own copies in favor of these.

- **The shell publishes its layout state and configuration to the page**, as a single Alpine
  store named `mvp`, grouped by component. Your own markup can respond to the shell it sits
  inside — `x-show="$store.mvp.sidebar.open"` on a floating button that should step aside, say —
  without reimplementing the logic against the package's internal markup or hard-coding a
  pixel width your own settings can change underneath it.

  `$store.mvp.sidebar` reports whether the sidebar is open, its remembered desktop state, and
  the resolved layout configuration behind it: the breakpoint, its width in pixels, the collapse
  mode, and whether sidebar navigation is boosted. `$store.mvp.header` reports whether the header
  has scrolled and whether it is sticky. `$store.mvp.isWide` reports whether the viewport is at
  or above the configured breakpoint — at the top level rather than under `sidebar`, since it
  describes the viewport rather than the sidebar. Those values are the ones the page resolved, so
  a page that overrides the breakpoint for itself is what you read.

  It reports state it does not own. The drawer's checkbox still decides whether the sidebar
  is open and the stylesheet still reacts to it directly, so nothing about the first paint
  waits for the bundle. A page that renders no shell still gets a store, reporting the
  package defaults. See [Layout](docs/layout.md) and
  [ADR 0022](docs/adr/0022-the-layout-store-mirrors-state-it-does-not-own.md).

### Removed

- **BREAKING: `navbar_wide_only_class`, `navbar_narrow_only_class` and
  `sidebar_navbar_toggle_class` are gone.** The header's desktop/mobile widget split, the
  account layout's collapsed/persistent navigation split, and the navbar's own copy of the
  sidebar-toggle button and site icon were all governed by classes these tags assembled at
  render time — reachable from any project template through `{% load mvp %}`, and each kept
  in sync with a `@source inline()` safelist entry by a comment rather than by anything that
  would fail if the two drifted. Responsive visibility for all four is now static rules in
  `mvp/tailwind/base.css`, selected by `data-mvp-breakpoint`/`data-mvp-collapse` attributes
  the packaged layouts render for themselves — nothing a project's own template needs
  to set. What a page looks like, at every breakpoint and both collapse modes, is unchanged.

  **On upgrade**, nothing — no packaged or project template called any of the three by name
  outside this repository's own test suite. A project that did call one directly should
  switch to the semantic class the region now carries instead: `mvp-desktop-only` (replaces
  `navbar_wide_only_class`), `mvp-mobile-only` (replaces `navbar_narrow_only_class`), or
  `mvp-sidebar-hidden-only` (replaces `sidebar_navbar_toggle_class`) — applied directly, with no
  breakpoint or collapse argument to pass, since the rule now reads both off the shell.

## [v0.21.0] - 2026-09-07

### Added

- `MVPDeleteView.related_objects_attrs` lets a view say how serious its cascade-deleted
  related records are, without a per-model template overriding `before_form`. The dict is
  passed straight to the alert that presents the summary, so `{"variant": "warning"}` is
  enough to raise the tone. It defaults to `{"variant": "info"}`, the same alert every
  existing caller already gets. Presentation only — the collector, the cap and the
  overflow count are unchanged. See [Views](docs/views.md).

### Changed

- **The breadcrumb trail is drawn in the app header.** The header now reads site icon,
  then trail, then actions, and no page template draws a trail of its own. Every page
  gets back the row the trail used to occupy above its heading, where it ended in the
  same word the heading below it repeated. A view declares its trail exactly as before,
  through `breadcrumbs` or `get_breadcrumbs()`. A page with no trail renders no
  navigation landmark rather than an empty one. On a table page the heading is a plain
  `<h1>` again, rather than the trail's final crumb. `page.header` is still declared in
  `page_view.html` and `table_view.html` and still yours to fill — it simply has no
  default content left, so a project that overrode it keeps its content and a project
  that did not loses the row. See [Layout](docs/layout.md#breadcrumbs).

- **The header's actions are hidden below the sidebar breakpoint**, and follow the
  breakpoint configured at `layout.sidebar.breakpoint` rather than a hardcoded `lg`.
  This covers the widgets in `layout.navbar.desktop.end` and anything a project puts in
  the `app.header.widgets` block. `layout.navbar.mobile.end` still renders below the
  breakpoint and **now ships empty**, where it previously carried the theme toggle and
  the log-in button: at those widths the row is spent on the trail. A control your
  visitors need on a phone goes on `mobile.end`, or in `layout.sidebar.footer`, which the
  drawer reaches at every width. With `breakpoint` set to `never` there is no width to
  key off, so the actions stay visible and the mobile list renders nowhere.

- The site name no longer renders as text in the header. The site icon takes its place,
  linking home as the name did, and it hides wherever the sidebar's own header is on
  screen showing the same mark — so the brand appears once rather than twice, and a
  desktop page with the sidebar open leads with the trail alone. This is the rule the
  sidebar toggle beside it already followed.

- **A dropdown panel now opens where there is room for it.** `valign` and `halign` still
  say which side the panel prefers, and that side is still used whenever it fits. When it
  does not, because the trigger is near the foot of the window or hard against an edge,
  the panel takes the opposite side instead of opening off-screen, and slides along the
  edge it is aligned to instead of overhanging it. The panel is also drawn above the rest
  of the page, so a dropdown inside a scrolling region, a card with clipped overflow, or
  under the sticky navbar is no longer cut off. The declared side is honoured rather than
  second-guessed, so a dropdown does not swap sides while the page scrolls under it.
  Nothing changes in a template: no attribute is added, removed or reinterpreted, and the
  five dropdowns the package ships are untouched. The browser does the measuring, so this
  needs the JavaScript bundle `mvp/base.html` already loads. Where that never runs, a
  dropdown opens on the declared side whether or not it fits, exactly as before. See
  [Components](docs/components.md).

- A dropdown trigger now reports whether its panel is open, so a screen reader announces
  the state rather than describing the control as a plain button. This applies wherever
  the bundle runs, which is where the script owns opening and closing.

- `@floating-ui/dom` is bundled into `mvp/static/js/django-mvp.js`. It is a build
  dependency like the rest of the runtime, so it adds nothing to install and nothing is
  fetched from a third party at page load.

### Fixed

- A class given to `c-breadcrumbs` styled the trail *and* every item inside it. The trail
  and its items both take a `class`, and the items were rendered without an isolated
  context, so an item that was given no class of its own picked up the trail's. Invisible
  until the class was one that changes layout.

- **The cascade preview now lists the related records it was missing.** `show_related_objects`
  read only the records Django collects one by one, not those it deletes in a single query —
  which is the path it takes whenever the related rows have no children of their own and no
  signal listeners, the commonest cascade there is. A page could therefore promise to list
  what deletion would take and show nothing at all. Both sets are read now. Nothing else about
  the summary changes: the per-model grouping, the cap and the overflow count are as they were.

- **The number of applied filters is no longer cut off by the header on a table view.** The
  badge hangs off the filter button's top-right corner by design, and half of it is painted
  outside the button — fine over open page, and not fine on a table view, whose action bar
  runs directly under a sticky header that draws over it. The badge now outranks the header
  there, in the one layout where nothing scrolls it toward the header the way an ordinary
  page would. Nothing about the badge or the button changes shape or takes up more room.

## [v0.20.1] - 2026-09-03

### Added

- **A page can explain itself.** Setting `page_info` on any view puts an info icon beside the
  page title, opening a dialog that holds the text — so a page carries guidance on what it
  shows and how to use it without the layout changing to make room for it. `page_info_actions`
  adds buttons to the foot of that dialog, each dict passed straight to `c-button`, which is
  how a page links out to fuller documentation instead of restating it. Both are unset by
  default and draw no icon. `get_page_info()` is the hook for text built when the request is
  served: its return value goes through the template layer, so a plain string is escaped and a
  string marked safe is written out as markup. The dialog itself is the new `c-page.info`
  component. See [Views](docs/views.md).

## [v0.20.0] - 2026-08-25

### Removed

- **BREAKING: `MVPInlineCreateView` and `MVPInlineUpdateView` are gone.** `InlinesMixin` is
  mixed into `MVPCreateView` and `MVPUpdateView` by default now, so a page carrying a parent
  record and one or more sets of related rows sets `inlines` on the create or update view it
  already has, rather than starting from a separate base class. Leaving `inlines` unset is a
  no-op: the view behaves exactly like a plain `MVPCreateView`/`MVPUpdateView` — including a
  `form_class`-only create view with no `model`/`queryset` set, which the mixin now leaves
  untouched instead of raising `ImproperlyConfigured`. `InlineFormSet` and every declaration
  attribute are unchanged. See
  [ADR 0018](docs/adr/0018-row-sets-are-available-on-every-model-form-page.md) and
  [Formsets](docs/formsets.md).

  **On upgrade**, rebase each view: `MVPInlineCreateView` → `MVPCreateView`,
  `MVPInlineUpdateView` → `MVPUpdateView`. Nothing else about the view changes.

- **The `mvp` and `mvp-dark` themes no longer ship, and are no longer applied by
  default.** They carried django-mvp's own branding, and a theme is the whole
  visible surface of an application — putting ours on a page by default made the
  identity a project inherited by not deciding. `MVP_CONFIG["theme"]` is back to
  `{"default": "light", "dark": "dark"}`, both daisyUI's. Every prebuilt theme
  still ships, so no name a project already uses has gone away.

  **Two things follow for a project that configured nothing.** Its pages now
  render in `light`, which also renders `text-error` at 2.87:1 against the page —
  below the WCAG AA text floor, and that is what a form validation message is
  drawn in. Most prebuilt themes have at least one pairing like it. If you have a
  contrast obligation, write a theme to it; `docs/theming.md` walks through it and
  it costs one CSS file. A visitor with a stored preference is not moved, because
  the stored value is read before the configured default.

  **To keep the previous appearance**, copy `demo/static/css/themes.css` into your
  own static files, link it from your base template's `styles` block, and set
  `{"default": "mvp", "dark": "mvp-dark"}`. That palette now belongs to the demo
  site, which does exactly those three things and is a worked example of the
  theming guide. See `docs/adr/0016-branded-themes-belong-to-the-demo-site.md`.

## [v0.19.3] - 2026-08-25

## [v0.19.2] - 2026-08-24

### Changed

- **A table view declaring `order_by` now fails as the class is defined**, rather
  than the first time the view is instantiated. The message and the rule are
  unchanged — ordering belongs on the table class — but a misconfigured view is
  caught while Django imports the module holding it, instead of waiting for a
  request to reach that URL. The check also stops running once per request.

### Removed

- **`actions` on table views, and the `table_actions` context key.** Which
  controls appear above a table is decided the same way it is above a list:
  each one draws itself when the view configures the thing it drives. A list
  naming them was a second place to say that, and the two could disagree. The
  sort control is still absent from a table page — `order_by` is refused there,
  so the ordering choices the sort menu reads are never present. A project that
  set `actions` can drop the attribute; a template overriding
  `{% block page.actions %}` should render `<c-page.list.actions />` with no
  argument.

### Fixed

- **A long search term no longer returns a server error.** The search query grew
  by one branch per word per search field with no limit on the word count, and the
  term came straight from `?q=`. Past a few hundred words the resulting query was
  deep enough for SQLite to refuse — around 500 words on a two-field view, which
  fits comfortably inside an ordinary request. Only the first ten words are
  searched now, and `max_search_words` on the view raises that where a project
  needs it.
- **The search button's label can be translated and replaced.** It was written as
  a literal, so the only way to change it was to ship a copy of the template. It
  now reads the component's `label` attribute, which defaults to a translated
  "Search" like every other string in the row.
- **Search and sort controls no longer stop working when a list view has no
  filter.** Both submit to a form identified as `filterForm`, but that form was
  declared only by the filter action's own template, so a list view configuring
  `search_fields` or `order_by` without a `FilterSet` rendered controls pointing
  at an element that did not exist on the page — pressing them did nothing. The
  list actions now provide that form themselves whenever search or sort is
  active and no filter already supplies one.

## [v0.19.1] - 2026-08-19

### Removed

- **The `c-page.list.footer` component.** No template referenced it. It described the
  count-and-pagination bar that `list_view.html` and `table_view.html` each write
  themselves, but it had drifted from both: it said "entries" where they name the
  model, and it passed both the count and the pagination into `c-toolbar`'s default
  slot with nothing in `actions`, so the two would have rendered crowded together on
  the left rather than at either end of the row.

- **`mvp.renderers.NavRenderer`**, along with the `menus/nav/` templates behind it.
  Its wrapper rendered a `<c-nav>` component the package stopped shipping at the
  DaisyUI migration, and its leaf template still emitted Bootstrap classes, so
  registering it produced an unstyled and partly unrendered menu. Nothing in the
  package referenced it. Build horizontal navigation from the `c-menu` components,
  or write a renderer of your own.
- **The `menus/container.html`, `menus/item.html` and `menus/parent.html`
  templates**, which addressed sidebar components that no longer exist and which no
  renderer named. With them go the `component_type` and `badge_classes` context
  keys, whose only readers they were.
- **The `home` item from the shipped `MobileFooterMenu`.** It pointed at a URL named
  `home`, which a project need not define, and an item whose URL will not resolve is
  dropped from the render without a message. The dock now ships with the sidebar
  toggle alone; add your own items with `MobileFooterMenu.append(...)`.

### Fixed

- **The list view's empty state no longer points a user at a button they cannot
  see.** Its message told every visitor to "click the button below to get started",
  including one with no permission to create anything, whose page has no such button.
  The message exists to name that button, so it is now dropped entirely when the
  create action is hidden and the heading stands on its own. Override
  `get_empty_state_message()` if you would rather say something to those visitors.
- **`empty_state_message = None` now really does suppress the paragraph.** The
  attribute has always been documented as doing so, but `c-page.list.empty` rendered
  its `<p>` unconditionally, leaving an empty one behind.
- **The record count under a table no longer sits low in its row.** It carried
  `<c-text>`'s default bottom margin, which pushed it out of line with the
  pagination controls beside it.
- **`MenuCollapse` no longer discards its context or edits the caller's.** Passing
  `extra_context` positionally left the item with an empty context, so its label and
  icon silently vanished; passing it by keyword wrote the `collapsible` flag back
  into the caller's own dict, which a shared context literal then carried to every
  other item built from it.
- **Pagination links no longer drop a sort, a search or a filter on page change.**
  `c-pagination.link` built every href as `?page=N`, replacing the whole query
  string, so changing pages silently reset any other active list state. It now
  changes only `page` via Django's `{% querystring %}` tag and leaves everything
  else in place. The undocumented, unconfigurable `page_param` fallback is gone
  with it.
- **The current pagination page is now visually distinct.** `btn-active` alone
  resolves to the same background a plain button already has, so the selected
  page looked identical to the rest even though it carried `aria-current="page"`.
  It now carries `btn-primary` instead.
- **The `cotton_render_string` and `cotton_render_string_soup` fixtures now satisfy
  tags that read the request.** Both built a plain `Context`, which has no `request`
  attribute, so `{% querystring %}` raised `AttributeError` inside any component
  using it. They also overwrote a caller's own request, which made a component that
  reads query-string state impossible to exercise; a request you pass in is now
  respected.

## [v0.19.0] - 2026-08-18

### Added

- **Full-page content, with `fill` on `<c-page>`.** A full-bleed map, or any of
  the JavaScript widgets that want a container with a real height, can now fill
  the app shell and scroll internally instead of scrolling with the window.
  `<c-app.main>` already carried `flex-1`, but DaisyUI makes `.drawer-content` a
  grid item, and a grid item is not a flex container — so the class did nothing,
  and a child asking for `h-full` computed to zero height. A page marked `fill`
  now gets a flex column and a `100dvh` height on `.drawer-content` — a ceiling as
  well as a floor, because `min-height` alone lets content taller than the viewport
  push the shell past it and hand the scrollbar back to the window. `<main>` and the
  page element itself drop to `min-height: 0`, without which a flex item refuses to
  shrink below its content and overflows anyway.
  The mobile dock joins the flow on such a page rather than
  staying fixed over it, because a page that does not scroll leaves whatever sits
  under a fixed dock permanently unreachable. Pages without `fill` are untouched:
  the shell's markup is unchanged and the rule is scoped so that it never applies
  to them. See [Layout: Full-page content](docs/layout.md#full-page-content).

- **`{% block announcement %}` for a banner outside the app shell.** It sits
  before the sidebar/header/content grid, in normal document flow, so a
  project that fills it renders content that scrolls away with the page
  while the header's own sticky behaviour (`layout.navbar.sticky`) keeps
  working independently. The block ships empty — no default markup, no
  opinion on content — the same way `app.header.tray` leaves that decision
  to the project. See [Layout: Announcement banner](docs/layout.md#announcement-banner).

- **Table views fill the screen.** `MVPTableView` and `MVPTableViewMixin` now render
  edge to edge instead of sitting in a card in the middle of a scrolling document. A
  bar across the top carries the page title and the view's actions, the rows scroll
  in a region of their own that owns both axes, and the row count and pagination sit
  in a bar pinned below. The heading row stays put while the rows move under it, and
  a table that declares a footer keeps that in view too. Nothing about a table class
  changes — an existing one renders in the new layout untouched. The scrolling element
  carries `role="region"`, an accessible name and `tabindex="0"`: an overflow container
  is not a tab stop in Firefox or Safari, so without those a keyboard-only reader has
  no way to scroll the rows at all. `<c-addons.django-table>` takes `label` and `role`
  for that, so a page with two tables can name each one.
  See [Integrations: django-tables2](docs/integrations.md#django-tables2).

- **Column behaviour classes for tables.** `mvp-col-grow`, `mvp-col-shrink`,
  `mvp-col-wrap`, `mvp-col-nowrap` and `mvp-col-max-{xs,sm,md,lg,xl}` ship in the
  stylesheet and are applied the ordinary django-tables2 way, through a column's own
  `attrs` — there is no column class to import and nothing to subclass.
  `MVP_CONFIG["table"]["wrap"]` sets the project-wide default for columns that name
  neither wrap class, and is off, so a dense table keeps one row per record until you
  say otherwise. See [Styling: Column behaviour classes](docs/styling.md#column-behaviour-classes).

- **Columns are aligned by what they hold.** Text leads and numbers trail, so a column
  of figures lines up on its digits. Booleans and action columns are centred. All of it
  comes from the model field behind the column, with nothing to declare. Where the kind
  cannot be determined — a table built over data that is not a queryset, or a column
  whose accessor resolves to no field — no alignment is imposed and the column renders
  as it did before. An explicit alignment class in a column's `attrs` always wins. See
  [Integrations: Inferred column alignment](docs/integrations.md#inferred-column-alignment).

### Fixed

- **The header's frosted-glass blur covers the whole header shell, not just the navbar
  row.** `backdrop-blur` sat on the inner `.navbar` div, so the `app.header.tray` slot
  and any padding a project applies around the navbar — both outside `.navbar` but
  inside `.mvp-header` — showed unblurred page content behind them. The class now sits
  on `.mvp-header` itself.
- **The shipped stylesheet is linked once per page, not twice.** `base.html` linked both
  `django-mvp.css.br` and `django-mvp.css` unconditionally, so every page downloaded the
  same rules twice — once compressed, once not — and the larger uncompressed file arrived
  second and won the cascade. Only `django-mvp.css` is linked now. A static server that
  negotiates brotli on that URL (whitenoise's precompressed storage, nginx
  `brotli_static`, any CDN) still serves the compressed bytes; a server that does not
  would have sent the uncompressed file regardless.
- **`c-section.hero` renders and centres again.** It was built on a `mvp-hero` class that
  had no rule in any stylesheet — the positioning had come from the parallax script
  removed in v0.17.0, so the banner had been left with no layout at all, no centring, and
  nothing for its dimming overlay to sit against. It is now built on daisyUI's `hero`,
  which the shipped stylesheet defines. The attributes are unchanged (`title`, `subtitle`,
  `bg-image`, `opacity`, `height`, and the `top`, `actions` and `bottom` slots) and
  `class` is now declared, so caller classes merge instead of being dropped. A project
  that targeted `.mvp-hero` in its own CSS should target `.hero` instead.
- **Table sort icons point the way they sort.** In the bundled `BS5_ICONS` pack `sort-asc`
  resolved to a downward arrow and `sort-desc` to an upward one. A sorted column header
  therefore showed the wrong direction, and the list view's generic "Sort" button borrowed
  `sort-desc` to mean no direction at all. The pair is now the right way round, and the
  Sort button uses the direction-free `sort` icon.
- **Dropdown menus keep their labels in the icon-rail sidebar.** With
  `MVP_CONFIG["layout"]["sidebar"]["collapse"] = "icons"`, the rule that hides labels in
  the collapsed rail reached inside dropdown panels as well, so opening the account menu
  showed a column of icons with no words next to them. A dropdown is a popover with its
  own width, so its rows keep their labels.
- **Multi-line `{# ... #}` template comments no longer ship.** Django's lexer matches
  comments without `re.DOTALL`, so one written across two lines is not a comment at all —
  it renders into the page as visible text. Three had reached the packaged templates. They
  are now `{% comment %}` blocks, and a test fails on any that come back.

### Changed

- **The skill file at `skills/django-mvp/` is now a map over focused references, and
  is accurate again.** It had drifted a long way from the code: it promised that the
  legacy `has_<action>_permission` flags were removed in 0.18 when they are still
  honoured and still take precedence, it documented a `form_renderer` attribute that
  has never existed, it described crispy-forms as an optional runtime-detected extra
  rather than a hard dependency, it gave the pre-#176 flat `navbar.end` shape as the
  current default, and it covered none of the formset, inline or table surface. It also
  told readers that `{% block content %}` was the override point on pages that are
  rendered by a view, where that block is already filled.
  `SKILL.md` is now orientation, the decisions to get right first, a routing table and
  a quickstart. The depth moved into eleven independently loadable files under
  `references/`, one each for setup, configuration, layout, menus, icons, views, forms,
  components, styling, integrations and troubleshooting. `references/menu-patterns.md`
  is replaced by `references/menus.md`.
  Keeping it current is now a condition of merging a change to the public surface,
  recorded as Article XVII of the project constitution.

- **BREAKING: `<c-addons.django-table>` no longer takes `min_height`.** The component
  is now the scroll region of the full-screen layout and takes its height from the
  page, so a fixed minimum has nothing left to mean. An arbitrary height was never
  really supported anyway — it was interpolated into an inline style, and the class it
  would have wanted cannot be generated for a value the stylesheet build never sees.
  Remove the attribute; mark the page `fill` if you want the table to fill the screen.

- **BREAKING: a table view must not declare `order_by`.** `MVPTableViewMixin` now
  raises `ImproperlyConfigured` for it, and drops sort from its default actions. A
  table already sorts through its own column headers, against its own list of
  sortable columns. Declaring an ordering on the view as well gave the same table two
  competing sources for it. Move the ordering to the table class, as its own
  `order_by` or `Meta.order_by`.

- **BREAKING: the shipped utility safelist uses logical inline-axis utilities.** `ps-*`,
  `pe-*`, `ms-*`, `me-*`, `text-start`, `text-end`, `start-*`, `end-*`, `border-s`,
  `border-e` and `rounded-s-*`/`rounded-e-*` now ship, and their physical counterparts
  (`pl-*`, `pr-*`, `ml-*`, `mr-*`, `text-left`, `text-right`, `left-*`, `right-*`,
  `border-l`, `border-r`, `rounded-l-*`, `rounded-r-*`) no longer do. `pl-4` is padding on
  the left whatever the language; `ps-4` is padding on the side the text starts from, so it
  follows the writing direction into an RTL locale. The package is translated, so shipping
  the physical pair meant shipping a bug that only appears in someone else's language.
  Block-axis utilities (`pt-*`, `pb-*`, `mt-*`, `mb-*`) are unchanged — there is no logical
  distinction on that axis. A project using the physical forms in its own templates is
  unaffected as long as it builds its own stylesheet, which scans those templates; a project
  relying on the prebuilt file should switch to the logical names.
- **The demo runs on the shipped stylesheet.** It used to build its own superset
  (`assets/demo.css` → `demo/static/css/demo.css`) and override the `styles` block to load
  it instead of `django-mvp.css`, which meant the demo could not show a gap in the build it
  is supposed to be demonstrating. That build and its artifact are gone, along with the
  `build:demo` npm scripts and the demo step of `invoke build-stylesheet`. The demo now
  keeps to what the package emits.
- **The demo's `sunrise` theme was removed.** It existed to prove a project can add a
  palette of its own, which the packaged `mvp` and `mvp-dark` themes and the worked example
  in the theming guide now cover between them.

- **Every prebuilt daisyUI theme now ships with the package.** Previously only the
  default light and dark pair were built into `mvp/static/css/django-mvp.css`. The
  remaining ~30 (`dracula`, `synthwave`, ...) now ship too, adding about 5 KB compressed.
  Set `MVP_CONFIG["theme"]["default"]` to any of them and it applies with no build step
  and nothing fetched from outside your project. `MVP_CONFIG["theme"]` is new public API:
  `default` (the applied theme, `"light"` unless set) and `choices` (the themes
  `<c-actions.theme-controller />` offers, `[]` unless set, and an empty list keeps
  today's light/dark toggle). A project can also write its own theme as a plain CSS
  file, which overrides a shipped theme of the same name regardless of stylesheet load
  order. See
  [Theming](https://github.com/django-mvp/django-mvp/blob/main/docs/theming.md) for the
  full variable reference and a worked example.
- **Default behaviour is unchanged.** A project that sets no `theme` configuration sees
  the same applied theme and the same switcher behaviour as before this release.

## [v0.18.0] - 2026-08-13

### Added

- **The front-end runtime ships with the package.** Alpine, its persist plugin and
  theme-change were previously fetched from a public CDN on every page, three of them
  on a floating `3.x.x` tag that allowed the bytes to change without anything changing
  here. They are now bundled into `mvp/static/js/django-mvp.js`, a committed build
  artifact, and loaded from your own static files. Nothing executable is fetched from a
  third party at page load, so your pages no longer depend on a CDN staying up or the
  packages behind it staying honest. Installing still needs no Node toolchain.
- **htmx is now included in that bundle.** The package shipped `HtmxMixin` and
  `HtmxFormMixin` and documented htmx support, but never loaded htmx itself, so a project
  using the form mixin had to add its own script tag. It is now part of the runtime and
  available on every page.
- **A default `base.html`.** The packaged view templates extend `base.html`, a name a
  project owns. A project that had not written one could not render `page_view.html` or
  anything under it, and neither could a reusable app, which has no way to write a
  template on its host's behalf. django-mvp now ships a `base.html` that forwards to
  `mvp/base.html` and defines nothing. A project's own `base.html` still takes
  precedence, so nothing changes for a project that has one.
- **`INSTALLED_APPS` ordering is documented in both directions.** The README and Getting
  Started now say that your own apps belong above `mvp` if you want to override a
  packaged template, alongside the existing rule that `mvp` belongs above
  `crispy_tailwind`. The README's inline comment named `crispy_forms` as the app that
  must follow `mvp`; the template it refers to is crispy-tailwind's.

### Removed

- **The Alpine `sort` plugin is no longer loaded.** It came down from the CDN on every
  page and nothing in the package has ever used it, so it was carrying SortableJS into
  every project for a feature none of them were offered. Dropping it takes about a
  quarter off the runtime bundle. If your own templates use `x-sort`, add the plugin from
  your base template.
- **BREAKING: the `parallax` and `speed` attributes on `c-section.hero`.** The parallax
  effect came from a third-party script loaded from a CDN with no version pinned at all,
  and it is the one piece of the front end that was decoration rather than behaviour the
  components depend on. The script is gone and both attributes go with it. `bg-image` and
  `height` were applied by that same script and are now applied directly by the component,
  so a hero keeps its background image and its height. It just no longer scrolls at a
  different rate to the page.

### Changed

- **BREAKING: the `inline_*` view attributes are removed.** A page carrying a parent
  record and one or more sets of related rows now declares each set as its own
  `InlineFormSet` class (`mvp.views`) and lists it on the view's `inlines`, rather than
  configuring it as attributes on `MVPInlineCreateView`/`MVPInlineUpdateView` directly.
  This also lifts the old one-set limit: `inlines` takes any number of declarations.
  See [Formsets](docs/formsets.md) for the whole path from a model to a rendered page.

  **On upgrade**, move each attribute onto a declaration class:

  - `inline_model` → declare an `InlineFormSet` subclass with `model` set to it, and add
    the subclass to `inlines`.
  - `inline_fields` → `InlineFormSet.fields`
  - `inline_form_class` → `InlineFormSet.form`
  - `inline_extra` → `InlineFormSet.extra`
  - `inline_can_delete` → `InlineFormSet.can_delete`
  - `inline_max_num` → `InlineFormSet.max_num`
  - `inline_title` → `InlineFormSet.title`
  - `inline_description` → `InlineFormSet.description`
  - An override of `get_formset_factory_kwargs()` → an override of
    `InlineFormSet.get_factory_kwargs()`, the same super-and-extend pattern.

  `MVPInlineCreateView` and `MVPInlineUpdateView` keep their names and import paths — only
  the configuration on them changes.

## [v0.17.0] - 2026-08-10

### Changed

- **`c-menu` no longer stretches to fill its container by default.** The `grow`
  utility class was applied unconditionally, which is correct for the sidebar
  navigation but not for a menu inside a dropdown panel or a card. `grow` is
  now an opt-in `<c-vars>` attribute, off by default; the sidebar's menu
  renderer (`menus/sidebar/container.html`) passes it explicitly.

  **On upgrade:** if a project renders `<c-menu>` directly and relied on the
  old always-on stretching, add `grow` to that call.

### Added

- **The packaged stylesheet now ships the complete DaisyUI 5 component set,
  not just the components django-mvp's own templates use.** Tailwind's JIT
  scanner previously only emitted a DaisyUI class when it found the literal
  class name somewhere in django-mvp's packaged templates, so a project
  reaching for a component django-mvp never renders itself (`carousel`,
  `kbd`, `chat`, `timeline`, ...) got no styling for it. `assets/tailwind.css`
  now scans daisyUI's own component and utility source files as build
  content, forcing every one of its classes into the build regardless of
  what django-mvp's templates reference. Named themes are unaffected — only
  light/dark ship by default, same as before. Raw stylesheet size grows from
  150KB to 352KB (23KB to 50KB gzipped). See
  [Styling](docs/styling.md#tier-1-no-build-step).

  **Resolved below:** the same issue also asked for a curated pack of common
  Tailwind utilities. See the next entry for the bounded list that shipped.

- **The packaged stylesheet now also ships a curated pack of common Tailwind
  utility classes** — layout/spacing/sizing/typography, daisyUI's colour
  palette, and hover/focus states — generated explicitly with
  `@source inline()` so a project using the prebuilt CSS can reach for
  `class="grid grid-cols-3"` without running its own Tailwind build. Layout
  utilities (`flex`, `grid-cols-*`, `p-*`, `w-*`, position, inset, overflow,
  ...) ship at four breakpoints: base, `md:`, `lg:`, `xl:`. Border,
  typography, and z-index utilities ship base only. Shadow utilities
  (`shadow-*`) are deliberately not included: a loose shadow on an arbitrary
  element reliably clashes with the rest of the page, and the components
  that need one — cards, dropdown panels, the modal box, toast messages —
  already carry it themselves. See
  [Utility Classes](docs/utility-classes.md) for the full inventory. Raw
  stylesheet size is now 414,884 B (58,402 B gzip -9, 41,670 B brotli q11),
  up from 352KB/50KB gzipped after the daisyUI-only change above.

- **`MVPTemplateView` now renders a placeholder page by default instead of a 500.**
  Rapid prototyping routinely wires up a menu or URL before every page has a real
  template. Django's own default is to raise `ImproperlyConfigured` for a missing
  `template_name`, which surfaces as a server error the moment that route is
  visited. `MVPTemplateView` now defaults `template_name` to a packaged
  placeholder (`mvp/placeholder_view.html`) that says the page has no template
  yet, and under `settings.DEBUG` names the view and URL that rendered it. A
  subclass that sets its own `template_name` is unaffected. See
  [Views](docs/views.md#placeholder-default).

- **A parent record and its related rows now render, validate and save together on one
  page.** `MVPInlineCreateView` and `MVPInlineUpdateView` (`mvp.views`) build the formset,
  validate it alongside the parent form, and save both in one transaction — configure
  `inline_model` and the rest follows the packaged single-form pages: same page chrome,
  same renderer, same success-URL chain. `<c-form.formset>` and `<c-form.formset.row>`
  render any Django formset, inline or standalone, with the packaged look, errors placed
  per row and at the set level, and add/remove controls that work in the browser without a
  page reload. See [Formsets](docs/formsets.md) for the whole path from two models to a
  rendered page.

  **On upgrade:** django-crispy-forms and crispy-tailwind are now declared runtime
  dependencies of the package rather than an implicit requirement of its form rendering.
  Add `"crispy_forms"` and `"crispy_tailwind"` to `INSTALLED_APPS` if your project doesn't
  already have them — see [Getting Started](docs/getting-started.md#installation). Without
  both entries, `{% load crispy_forms_tags %}` raises `TemplateSyntaxError` on any packaged
  form page, not only one carrying a formset.

- **Navbar widgets can now differ between mobile and desktop.**
  `layout.navbar.end` is replaced by `layout.navbar.mobile.end` and
  `layout.navbar.desktop.end`, each the same ordered list of Cotton component names as
  before. A widget that only makes sense at one screen size no longer has to be baked
  responsive by its own author. See [Navbar widgets](docs/layout.md#navbar-widgets).

  **On upgrade:** a flat `layout.navbar.end` still works and applies to both — nothing
  breaks. Both regions render server-side and are toggled with responsive display
  classes, so a widget listed on both `mobile.end` and `desktop.end` renders twice in
  the page; see the docs for the one shipped widget (the language-switcher modal) where
  that duplication needs a distinct `id`.

### Fixed

- **Top and bottom modals now span the full screen width.** `<c-modal>` always
  capped its box to a `max-w-*` size class, which overrode daisyUI's own
  edge-to-edge rule for `position="top"` and `position="bottom"`. Those two
  positions now render at `w-full`/`max-w-none` instead; centred, `start`, and
  `end` modals keep sizing by `size` as before.

- **Start and end modals now stretch to fill the screen height.** The visible
  card inside `<c-modal>` had no height utility, so it stayed sized to its
  content even though the transparent wrapper around it correctly grew to
  `100vh`. The card now carries `h-full`.

- **The component demo shows all four modal positions.** The Position section
  only had `top` and `bottom` examples; `start` and `end` are now demonstrated
  too, which is what would have caught the height bug above.
- **The sidebar no longer animates open on every page load.** With
  `sidebar.collapse = "icons"`, the persisted open/closed state loaded after
  the browser's first paint, so the correction played as a visible width
  transition. A blocking script now applies the persisted state before that
  first paint, matching the technique already used to avoid a theme flash.

## [v0.16.1] - 2026-08-06

### Added

- **`c-menu` can lay out horizontally.** A `horizontal` attribute applies
  DaisyUI's `menu-horizontal`, and a `responsive` attribute names the breakpoint
  at which a vertical menu turns horizontal (`<c-menu responsive="lg" />` is
  vertical on small screens and horizontal from `lg` up). Menus stay vertical
  when neither is set, so existing usage is unchanged.

- **`c-menu` supports DaisyUI paged menus.** An opt-in `paged` attribute applies
  the `menu-paged` modifier, so a nested menu shows one level at a time with the
  open summary acting as a back button. Off by default; no existing menu changes.

### Fixed

- **The brand icon no longer vanishes from the collapsed sidebar rail.** The
  icon-rail's label-hiding rule also blanked the brand icon's wrapper span,
  leaving the header empty. The wrapper is now marked so the rail keeps the
  brand visible, swapping it for the sidebar toggle on hover as intended.

- **The list-page search input lines up with its button again.** The search
  action's `label` leaked into the inner `c-form.field` through the template
  context and rendered a stray fieldset legend that pushed the input out of
  line. The input is now a bare control sharing the `join` with the button.

- **Navbar-end widgets have room to breathe.** The gap between the theme and
  language controls widened from `gap-1` to `gap-3`.

- **Opening enough menu items no longer reflows the page.** The sidebar reserves
  a stable scrollbar gutter while open, so a vertical scrollbar appearing never
  widens the sidebar and shifts the main content.

- **The brand logo no longer distorts on error pages.** `c-brand.logo` rendered
  with `h-full` and no `object-fit`, so a height-constrained box stretched it.
  It now renders with `object-contain` and an automatic width, and the error
  pages use `c-brand.logo` instead of a hand-built `<img>`.

## [v0.16.0] - 2026-08-05

### Added

- **The entrance card can be asked for a width.** `<c-entrance>` takes a `size`
  attribute naming a step on the max-width scale — `sm`, `md`, `lg`, `xl`, `2xl`,
  `3xl`, `4xl`, or `full` for a card that fills its container. A password-reset
  form and a sign-up page with a provider list no longer have to share one width.
  The card still fills its container below the `md` breakpoint whichever step is
  chosen. A page that asks for nothing gets `2xl`, which is what every entrance
  page rendered before.

  `mvp/entrance.html` gained a `{% block entrance %}` so an extending page can
  restate the card with the size it wants, nesting its own `{% block content %}`
  inside. Filling `{% block content %}` alone keeps the default width.

  **On upgrade:** `small`, the boolean this replaces, still decides the width
  when no `size` is given — `<c-entrance>` and `<c-entrance small="">` render
  exactly as before. It is deprecated and will be removed in a future minor
  release; move `small=""` to `size="full"` and drop `small="1"` entirely.

- **The packaged detail page now carries its own edit and delete links.**
  `detail_view.html` renders them from the URLs `CRUDDirectoryMixin` already resolves, so
  a link appears only where the view's `show_update_action` / `show_delete_action`
  allow it. `MVPDetailView.directory` therefore defaults to `["update", "delete"]` instead
  of an empty list. The list action stays out because the breadcrumb trail already links it.
  A project that wants a different set overrides the `page.actions` block.

  **On upgrade:** if one of your detail views sets `show_update_action` or
  `show_delete_action` truthy but has no matching `<model>-update` /
  `<model>-delete` route, that flag was previously inert and now resolves a URL,
  so the page raises `NoReverseMatch`. This is the package's existing fail-fast
  contract for a missing route, reached by more views than before. Fix it by
  registering the route, or suppress the action by returning `None` from
  `get_url_kwargs`. Views that grant no permissions are unaffected.

### Fixed

- **A caller-supplied `?next=` was silently dropped on every create, update, and delete
  form.** Two defects compounded: the form's `action="{{ request.path }}"` drops the query
  string, and the hidden `next` input that used to carry the value through the POST body had
  been lost from the live markup. `delete_view.html` also injected its own copy of that hidden
  input in the `before_form` block, which renders outside the `<c-form>` element. It was never
  actually part of the submitted form either. Both templates now carry the hidden `next` input
  inside the real `<form>`, seeded from the `next_url` context `NextURLMixin` already provides.

  **On upgrade:** the "Save & continue" / "Save & continue editing" buttons no longer assert
  their own destination outright. They now propose a *default* (`default_next`) that only
  applies when the caller didn't supply an explicit `?next=`. Previously the buttons' hardcoded
  `name="next"` competed with, and always won over, the caller's value, so "Save & continue"
  landed on the list view regardless of a passed `?next=`. Forms that receive an explicit
  `?next=` now honour it instead. Anyone relying on "Save & continue" always landing on the
  list view, even when the page was reached with a `?next=` query string, will see that
  destination change to the caller-supplied one.

### Changed

- **`has_<action>_permission` is now `show_<action>_action`.** The five attributes on
  `CRUDDirectoryMixin` decide whether an action link is drawn on the current page. They
  never restricted the view that link points at, and the old names promised otherwise:
  a project that read `has_delete_permission` as authorization shipped a delete endpoint
  it believed was closed. The new names say what the attributes do. Restricting who may
  perform an action belongs on the view that performs it. See
  [Views](docs/views.md#action-links-are-not-access-control) for the pattern.

  **On upgrade:** the old names still work and still decide visibility, with an
  `MVPDeprecationWarning` naming the replacement. They are read rather than ignored on
  purpose, because ignoring one would reveal a link you had hidden. Rename them at your
  convenience. They are removed in 0.18, two minor releases beyond what the README's
  pre-1.0 compatibility statement asks for. `CRUDDirectoryMixin.show_action(action)` is
  the single resolution point if you were reading these attributes yourself.

- **New warning category `mvp.warnings.MVPDeprecationWarning`.** A `DeprecationWarning`
  subclass, so a project can surface django-mvp's deprecations without unmasking every
  other dependency's:
  `filterwarnings = ["error::mvp.warnings.MVPDeprecationWarning"]`. This is the
  package's first deprecation. Roadmap item R19 sets the wider policy.

- **`detail_view.html` no longer renders a "Coming soon..." placeholder.** The packaged page
  is the object's title plus its action links, with the body left to the project's
  `page.content` override. Rendering a model's fields from a declarative list on the view was
  considered and declined — see `docs/adr/0001-detail-views-do-not-take-a-field-list.md`.

- **`<c-form.field>` is now a complete single-field component.** One entry point covers
  text-like inputs plus `textarea`, `select`, `file`, `checkbox`, `radio` and `toggle`
  (check-style types get inline-label markup). New attributes: `label` (finally rendered;
  also a named slot for rich content such as badges), `help-text`, `errors` (string, list,
  or slot — applies DaisyUI error styling and `aria-invalid`), `required` (label
  indicator + HTML attribute), and `wrapper-class`. The label/help/errors wrapper uses the
  DaisyUI 5 fieldset idiom and only renders when needed, so bare fields still compose
  inside joins. `id` now lands on the control (fixing the delete-view type-to-confirm
  input, whose JS looked it up by id) as well as the label's `for`. Documented on its own
  demo page at `components/form-field/`. The check-style classes are built from the `type`
  attribute at runtime, so they're safelisted in the Tailwind preset
  (`{checkbox,radio,toggle}{,-error}`); both shipped stylesheets were rebuilt.

- **Settings-driven layout configuration** via `MVP_CONFIG["layout"]`:
  - `layout.sidebar.breakpoint` (`sm|md|lg|xl|2xl`) — when the sidebar becomes persistent.
  - `layout.sidebar.collapse` (`"offcanvas"` or `"icons"`) — slide fully away, or collapse
    to an icon rail with DaisyUI tooltips. Mark sidebar elements with `.mvp-rail-hide` /
    `.mvp-rail-only` to control their rail visibility.
  - `layout.sidebar.title` — text shown beside the brand icon in the sidebar header; falsey
    (default `None`) renders nothing, and it hides when collapsed to an icon rail. Overridable
    per page with `<c-app.sidebar title="..." />`.
  - `layout.navbar.end` — list of Cotton component names rendered at the navbar end via
    `<c-component :is="...">` (e.g. `"actions.theme-controller"`).
  - `layout.navbar.sticky` (`True` default / `False`) — pin the header to the top on scroll
    (app-style) or let it scroll away with the page (traditional-site). Overridable per page
    with `<c-app.header :sticky="False" />`.
  - Resolution order everywhere: component attribute → `MVP_CONFIG` → package default.
  - The `mvp_config` context processor now exposes the merged config dict to all templates.
  - Sidebar open/closed state persists across navigation (Alpine `$persist`), defaulting by
    viewport width at the configured breakpoint.
- **`python manage.py mvp_tailwind`** — generates a Tailwind v4 entry stylesheet for projects
  that build their own CSS, scanning both their templates and django-mvp's packaged templates.
  The shared preset (`mvp/tailwind/base.css`) ships in the wheel. See `docs/styling.md`.
- **`mvp.integrations`** package for optional third-party integrations (see Changed).
- **CI stylesheet drift check** (`.github/workflows/stylesheet.yml`) — fails if the committed
  CSS is stale relative to the Tailwind sources.
- **Component render smoke tests** — every packaged Cotton template renders in CI.
- `c-actions.login` — standalone navbar log-in button (renders only for anonymous users),
  wired into the default `layout.navbar.end`. Add or remove it via config like any other
  navbar widget.
- `c-page.list.actions.share` list action and a working `c-addons.share-dropdown`.
- **Synonym aliases in the bundled `mvp.utils.BS5_ICONS` pack** — common icons now
  answer to several names via django-easy-icons' comma-separated alias keys (e.g.
  `add`/`plus`/`create`, `delete`/`remove`/`trash`, `person`/`user`/`account`,
  `settings`/`gear`/`cog`, `x`/`close`). Every previously registered name still
  resolves; the pack is just grouped onto fewer lines.
- `<c-group>` and `<c-button>` now declare their boolean `c-vars` bare (`row=False`) instead of quoted-colon (`:row="False"`). django-cotton resolves both the same way, so this is cosmetic only.

### Changed

- **BREAKING: optional-dependency views moved to `mvp.integrations`** — integrations are
  guarded modules, not extras; the dependency is only required when explicitly imported:
  - `mvp.views.table.MVPTableView(Mixin)` → `mvp.integrations.django_tables.views`
  - `mvp.views.MVPFilteredListView` → `mvp.integrations.django_filters.views`
    (the `applied_filters` context logic moved with it)
- **BREAKING: `c-button` size API** — `size="sm|md|lg"` replaces the boolean `small`/`large`
  attributes; `variant="default"` (which emitted a non-existent `btn-default` class) removed;
  `outline` is now implemented.
- **BREAKING: `c-dropdown`** — `halign="start|center|end"` implemented, `valign` options are
  now `top|bottom|left|right`; undeclared `position`/`trigger` attributes removed.
- `crispy-tailwind` and `crispy-bootstrap5` are no longer runtime dependencies. Install
  `django-crispy-forms` + `crispy-tailwind` yourself to enable crispy form rendering
  (auto-detected at runtime, unchanged).
- Navbar widgets in `mvp/base.html` now come from `MVP_CONFIG["layout"]["navbar"]["end"]`;
  the `{% block app.header.widgets %}` override still works.
- The sidebar footer no longer renders a log-in button for anonymous users; log-in now lives
  in the navbar via the new `c-actions.login` widget (see Added).

- **`OrderMixin.order_by` format changed from two-tuple to three-tuple** (Feature 014):

  The `order_by` class attribute now requires a three-tuple `(public_key, label, orm_expression)`
  instead of the previous two-tuple `(orm_expression, label)`.

  **Upgrade instructions**:

  ```python
  # Before (two-tuple — no longer supported):
  order_by = [
      ("name", "Name (A-Z)"),
      ("-name", "Name (Z-A)"),
  ]

  # After (three-tuple — required):
  order_by = [
      ("name_asc", "Name (A-Z)", "name"),
      ("name_desc", "Name (Z-A)", "-name"),
  ]
  ```

  The `public_key` (first element) is the value matched against `?o=` in the URL.
  It need not match the database column name — use opaque keys to avoid leaking
  schema information in URLs. The `orm_expression` (third element) is the value
  passed to `queryset.order_by()` and is never exposed in URLs.

  Templates that iterate over `order_by_choices` must be updated to unpack three
  values: `{% for key, label, _ in order_by_choices %}`.

### Fixed

- `c-breadcrumbs.item` rendered its `href` attribute twice. It wasn't declared in
  `<c-vars>`, so it stayed in `{{ attrs }}` and was written a second time
  alongside the explicit `href="{{ href }}"`.
- **Sidebar brand icon no longer stays tiny when the SVG's intrinsic size is small.**
  The sidebar header sized the icon with `max-h-9 max-w-9`, which only caps an
  oversized image and never grows an undersized one. A brand icon with small
  intrinsic dimensions (e.g. an 8×8 viewBox) rendered at its own tiny size
  instead of filling the reserved slot. It now gets a fixed `size-9
  object-contain`, so both small and large icons land at the same predictable
  size.
- **`<c-form.render>` help text now separates from its control instead of sitting flush
  against it.** crispy-tailwind's default help-text markup was a bare inline `<small>`
  with no spacing utility. Vertical margin alone would not have fixed it: CSS ignores
  top/bottom margin on non-replaced inline elements. `mvp/templates/tailwind/layout/help_text.html`
  overrides crispy-tailwind's own copy (the same pattern already used for `django_tables2`)
  to render the element `block` with a top margin, so consuming packages no longer need a
  CSS workaround to read allauth-style help text, such as a password field's "Forgot your
  password?" link, as guidance rather than part of the control.
- Restored the DaisyUI plugin in the Tailwind build — v0.12.0 shipped a stylesheet with no
  DaisyUI classes. Defined the previously-missing `is-drawer-open:`/`is-drawer-close:`
  custom variants the sidebar depends on.
- Sidebar menu active-state highlight never rendered (`selected` vs `active` mismatch).
- `c-section` silently dropped its `title`/`icon`/`level` attributes.
- Collapsed sidebar content spilled over the page (missing overflow clipping).
- `c-placeholder.card` and `c-dock.item` crashed when their optional `icon` was omitted.
- Header `right`/`tray` slots were never forwarded into the navbar.
- Classes built from component attributes (`btn-{{ variant }}`, `grid-cols-{{ cols }}`, …)
  are now safelisted in the preset — they previously only compiled by accident.
- Removed remaining Bootstrap/AdminLTE leftovers from DaisyUI templates, two orphaned
  AdminLTE toggle templates, and assorted dead code.
- `c-text`, `c-menu`, `c-menu.item`, `c-dock.item`, `c-page.list.empty` and
  `c-layout.sidebar` silently dropped a caller's `class` attribute. Each hardcoded its own
  `class="..."` on the root element while also spreading `{{ attrs }}` there, so an
  undeclared `class` produced a duplicate attribute the browser ignored. `class` is now
  declared and merged like every other component.
- **`<c-divider vertical="...">` and `<c-toolbar row="...">` silently did nothing at most
  breakpoints.** Both build a responsive class at render time from the attribute value
  (`md:divider-horizontal`, `lg:flex-row`, …), so Tailwind's scanner never saw the literal
  string and only compiled it when the same text happened to appear elsewhere by
  coincidence — a docstring example, in one case, a sibling template, in the other. Every
  breakpoint the two components accept is now safelisted, and both shipped stylesheets
  were rebuilt.

### Added

- **List Search and Ordering Mixins** (Feature 014): Formalised `SearchMixin`,
  `OrderMixin`, and `SearchOrderMixin` with comprehensive test coverage and
  Constitution-XII-compliant docstrings.
  - **`SearchMixin`**: Django admin-style multi-word OR text search via `?q=`.
    `is_searchable` and `search_query` context sentinels always injected.
  - **`OrderMixin`**: Whitelist-only column ordering via `?o=`. Security guarantee:
    raw `?o=` values never reach the ORM.
  - **`SearchOrderMixin`**: Combined mixin with fixed MRO ensuring correct
    evaluation order (ordering before `distinct()`).
  - **`django_filters` composition**: `SearchOrderMixin` composes correctly with
    `FilterView` when placed left of it in the MRO.
  - **Test coverage**: 35 new unit tests covering all four user stories.

- **Form View Mixins** (Feature 009): Automatic form renderer detection with AdminLTE layout
  - **MVPFormView**: Drop-in replacement for Django's FormView with auto-detected rendering
    - Automatically detects django-crispy-forms, django-formset, or falls back to Django standard rendering
    - AdminLTE card-based layout with consistent styling
    - Configurable `page_title` attribute for card header
    - Optional `form_renderer` attribute for explicit override: `"crispy"`, `"formset"`, or `"django"`
  - **MVPCreateView**: Model form create views with auto-detected rendering
    - All FormView features plus Django CreateView functionality
    - Works with model `fields` list or custom `form_class`
  - **MVPUpdateView**: Model form edit views with auto-detected rendering
    - All FormView features plus Django UpdateView functionality
    - Pre-populates form with existing model data
  - **Demo Views**: Four comprehensive examples showing all features
    - Contact Form (auto-detection demo)
    - Product Create (model form demo)
    - Product Update (model form edit demo)
    - Explicit Renderer Override (shows renderer priority)
  - **Complete Test Coverage**: 40 passing tests covering all form view scenarios
    - Unit tests for renderer detection logic
    - Integration tests for form rendering and submission
    - Test coverage: 49% for mvp/views.py
  - **Documentation**: Usage examples added to README.md
  - **Feature Specification**: [specs/009-form-view-mixin/](specs/009-form-view-mixin/)

- **Django Tables2 Integration** (Feature 007): Optional django-tables2 support with Bootstrap 5 responsive tables
  - **Optional Dependency**: Install with `pip install django-mvp[datatables2]`
  - **Demo Page**: Interactive table examples at `/datatables/` demonstrating sorting, pagination, and responsive display
  - **Fill Mode Support**: Tables that fill viewport height using Bootstrap 5 flexbox utilities
  - **Template Overrides**: Custom `django_tables2/bootstrap5-responsive.html` with responsive container
  - **ProductTable**: Example table for demo purposes using existing Product model
  - **Documentation**: Complete usage guide at [specs/007-datatables-integration/quickstart.md](specs/007-datatables-integration/quickstart.md)
  - **Feature Specification**: [specs/007-datatables-integration/](specs/007-datatables-integration/)

- **Inner Layout System** (Feature 006): Complete grid-based layout system for inner page content
  - **CSS Grid Architecture**: Modern grid-based layout with toolbar, main content, footer, and sidebar areas
  - **Sticky Positioning**: Optional sticky toolbar, footer, and sidebar with `toolbar_fixed`, `footer_fixed`, `sidebar_fixed` attributes
  - **Sidebar Toggle Functionality**: Built-in collapse/expand with sessionStorage persistence
    - Smooth animations with hardware acceleration
    - No-transition on page load fix for FOUC prevention
    - ARIA-compliant with full keyboard accessibility
    - Icon updates to match collapsed/expanded state
  - **Responsive Sidebar**: Configurable breakpoints (`sm`, `md`, `lg`, `xl`, `xxl`) for mobile-friendly overlay behavior
  - **Template-Driven Configuration**: All settings controlled via component attributes
  - **Slot-Based Composition**: Toolbar, footer, and sidebar render only when their slots are provided
  - **Components**:
    - `<c-page>` - Main container with grid layout
    - `<c-page.toolbar>` - Top action bar with start/end slots
    - `<c-page.footer>` - Bottom bar with start/end slots
    - `<c-page.sidebar>` - Right-side panel with toggle support
  - **Demo Page**: Interactive demo at `/page-layout/` with configuration presets
  - **Documentation**: Complete component guide at [docs/page-layout.md](docs/page-layout.md)
  - **Feature Specification**: [specs/006-page-layout/](specs/006-page-layout/)
  - **Test Coverage**: Unit tests + E2E tests + browser verification

- **Layout Configuration System**: Complete support for AdminLTE 4 fixed positioning via `<c-app>` component attributes
  - **CRITICAL Architecture Fix**: Layout classes now correctly applied to `<body>` tag for AdminLTE CSS compatibility
  - **Fixed Sidebar** (`fixed_sidebar`): Makes sidebar sticky during vertical scrolling - ideal for admin dashboards
  - **Fixed Header** (`fixed_header`): Keeps top navigation bar fixed at the top - ideal for important navigation
  - **Fixed Footer** (`fixed_footer`): Keeps footer visible at the bottom - ideal for copyright notices or action buttons
  - **Fill Layout** (`fill`): NEW - Viewport-constrained layout mode for data-intensive UIs
    - Restricts app-wrapper to 100vh height with hidden scrollbars
    - Changes scroll container from body to app-wrapper
    - Keeps app-header/footer visible while app-main scrolls
    - Perfect for data tables, maps, dashboards, and fixed toolbar layouts
    - Combines with fixed attributes for sophisticated layouts
    - Interactive demo available at `/layout/?fill=on`
  - **Combined Fixed Layouts**: All attributes can be used simultaneously for complete fixed layout
  - **Responsive Sidebar Control** (`sidebar_expand`): Control sidebar expansion breakpoint (sm, md, lg, xl, xxl)
  - **Per-Page Layout Override**: Different pages can use different layout configurations
  - **Interactive Layout Demo Page**: Single unified demo page at `/layout/` for testing all layout configurations
    - Query parameter-based state management (bookmarkable URLs)
    - Split layout: main content area (col-lg-8) + configuration sidebar (col-lg-4)
    - Form controls for toggling fixed properties, responsive breakpoints, and fill mode
    - Real-time layout updates via GET requests
    - Visual indicators showing active CSS classes and configuration state
    - Extensible design allowing other features to add configuration options
  - CSS Classes: `.layout-fixed`, `.fixed-header`, `.fixed-footer`, `.fill`, `.sidebar-expand-{breakpoint}`
  - Component Documentation: [docs/components/app.md](docs/components/app.md)
  - Feature Specification: [specs/002-layout-configuration/](specs/002-layout-configuration/)
  - Test Coverage: Architecture tests + component attribute tests + layout demo integration tests

- **AdminLTE 4 Widget Components**: Complete implementation of three dashboard widget components
  - **Info Box Component** (`<c-info-box>`): Display metrics with icons and optional progress bars
    - Two fill modes: `fill="icon"` (default, colors icon only) and `fill="box"` (colors entire box)
    - Progress bar support using `<c-progress>` component with ARIA attributes
    - Bootstrap 5 color variants (primary, success, warning, danger, info, secondary)
    - Custom CSS class passthrough
    - Full accessibility support with proper ARIA attributes
    - Documentation: [docs/components/info-box.md](docs/components/info-box.md)
  - **Small Box Component** (`<c-small-box>`): Prominent dashboard summary widgets
    - Large metric display with colored background
    - Decorative background icons
    - Optional footer with action links (default text: "More info")
    - Custom link icon support
    - Bootstrap 5 color variants via `variant` attribute
    - Documentation: [docs/components/small-box.md](docs/components/small-box.md)
  - **Card Component** (`<c-card>`): Flexible content containers with collapsible sections
    - Three fill modes: `fill="outline"` (default, border only), `fill="header"` (header colored), `fill="card"` (entire card colored)
    - Optional icon in header
    - Named slots for `tools` and `footer`

- **Site Navigation System**: Complete implementation of AdminLTE 4 sidebar navigation
  - **Django Flex-Menus Integration**: Full support for hierarchical menu definitions
    - Menu groups with icons, badges, and expandable sub-items
    - Support for dividers and section headers
    - Active state detection with URL pattern matching
    - Accessibility-compliant ARIA attributes and keyboard navigation
  - **AdminLTE 4 Renderer**: Custom `AdminLteRenderer` for sidebar menu styling
    - Proper CSS classes: `.sidebar-menu`, `.nav-item`, `.nav-treeview`, `.menu-open`
    - Bootstrap Icons integration with proper spacing and alignment
    - Badge rendering with color variants (primary, success, warning, danger, info)
    - Hierarchical tree-view structure with proper indentation
  - **Cotton Components**: Optional manual menu construction
    - `<c-menu>`: Root menu container
    - `<c-menu-item>`: Individual menu items with optional icons and badges
    - `<c-menu-group>`: Expandable menu groups with sub-items
    - Full component customization with c-vars and slot system
  - **Active Class Management**: Smart active state detection
    - URL-based matching for current page highlighting
    - Parent menu expansion when child items are active
    - Visual indicators with AdminLTE `.active` and `.menu-open` classes
  - Documentation: [docs/navigation.md](docs/navigation.md)
  - Feature Specification: [specs/004-site-navigation/](specs/004-site-navigation/)
  - Test Coverage: Menu rendering tests + active state tests + Cotton component tests
    - AdminLTE card tools integration (collapse, maximize, remove buttons)
    - Collapsible state support via `collapsed` attribute
    - Documentation: [docs/components/card.md](docs/components/card.md)
- Comprehensive test suite with 30 tests covering all widget components (97% passing, 1 known Cotton limitation)
- Component documentation with complete API references, examples, and accessibility guidelines
- Documentation index at [docs/index.md](docs/index.md) with architecture overview and usage patterns

### Changed

- Updated README.md with accurate component examples matching actual implementations
- Component examples now use correct attribute names and values (`variant`, `fill`, etc.)

### Technical Details

- **Components Location**: `mvp/templates/cotton/`
- **Test Coverage**: 29/30 tests passing (info-box: 8/8, small-box: 9/9, card: 12/13)
- **Known Limitation**: One card test fails due to Cotton `_children` behavior (documented)
- **Dependencies**: Requires `django-cotton`, `django-cotton-bs5`, `django-easy-icons`
- **Accessibility**: All components follow WCAG 2.1 AA guidelines with proper ARIA attributes
- **Files Added**:
  - `mvp/templates/cotton/info_box.html`
  - `mvp/templates/cotton/small_box.html`
  - `mvp/templates/cotton/card.html`
  - `tests/test_info_box.py` (8 tests)
  - `tests/test_small_box.py` (9 tests)
  - `tests/test_card.py` (13 tests)
  - `docs/components/info-box.md`
  - `docs/components/small-box.md`
  - `docs/components/card.md`
  - `docs/index.md`
- **Specification**: `specs/003-default-widgets/`

---

- **Outer Layout Configuration System** (`PAGE_CONFIG`): Centralized configuration-driven layout system with per-region settings for sidebar, navbar, brand, and actions
  - **Per-region configuration**: `sidebar.*`, `navbar.*`, `brand`, `actions` keys (no top-level `navigation.*`)
  - **Smart defaults**: Navbar-only mode by default (`sidebar.show_at=False`, `breakpoint="sm"`)
  - **Single-source navigation**: Primary navigation renders in one region only (sidebar when in-flow, navbar otherwise) - prevents duplication
  - **Actions placement**: Actions automatically render in the active navigation region based on viewport and configuration
  - **Brand fallback**: Automatic fallback to text when theme-appropriate images are missing
  - **Breakpoint validation**: Validates Bootstrap 5 breakpoints (`sm`, `md`, `lg`, `xl`, `xxl`) with warning logs for invalid values
  - **Context processor integration**: `mvp.context_processors.page_config` exposes validated configuration to all templates
  - **Dynamic attr passthrough**: Uses Cotton's `:attrs` syntax for clean configuration flow to components
- Comprehensive test suite for layout configuration system covering navigation placement, brand/actions, responsive behavior, and edge cases
- Updated documentation in `docs/LAYOUT_CONFIGURATION.md` with complete schema reference, examples, and migration guide
- Example templates demonstrating configuration flow with explanatory comments

### Changed

- Context processor now enforces navbar-only mode by default (breaking change from previous implicit sidebar mode)
- Configuration validation now enforces single-source navigation rule: `navbar.breakpoint` is automatically ignored when `sidebar.show_at` is a breakpoint
- Brand and actions rendering now conditional based on configuration state rather than always present

### Fixed

- Eliminated duplicate navigation rendering when both sidebar and navbar were visible
- Proper responsive behavior for actions widgets (follow active navigation region)
- Brand image fallback now properly preserves accessibility

### Technical Details

- **Constitution Gates Validated**:
  - ✅ Gate A: No duplicate navigation (single-source rendering enforced)
  - ✅ Gate B: Framework-independent layout (works without Bootstrap)
  - ✅ Gate C: Template-only inner layout (no code dependencies)
  - ✅ Gate D: Accessibility (ARIA landmarks, focus order, keyboard navigation)
  - ✅ Gate E: Theming (Sass/CSS variables for customization)
  - ✅ Gate F: Progressive enhancement (JS optional, core functional without)
- **JSON Schema**: Complete configuration contract in `specs/001-outer-layout-config/contracts/page_config.schema.json`
- **Files Modified**:
  - `mvp/context_processors.py`: Added validation, defaults, enforcement rules
  - `mvp/templates/cotton/structure/sidebar/index.html`: Conditional actions rendering
  - `mvp/templates/cotton/structure/navbar/index.html`: Conditional actions rendering
  - `mvp/templates/cotton/structure/sidebar/widgets.html`: Actions visibility parameter
  - `tests/settings.py`: Updated example configuration
  - `tests/test_outer_layout_config.py`: New comprehensive test suite
  - `docs/LAYOUT_CONFIGURATION.md`: Complete rewrite for new system
  - `demo/templates/layouts/base.html`: Added configuration flow comments

### Migration Notes

If upgrading from earlier versions:

1. Remove any `layout` key from `PAGE_CONFIG` (no longer used)
2. Set `sidebar.show_at=False` for navbar-only mode (new default)
3. Set `sidebar.show_at="lg"` (or preferred breakpoint) for sidebar mode
4. Add `navbar.breakpoint="sm"` for navbar-only mode
5. Ensure `actions` is a list at top level (not nested under navigation)
6. Review configuration schema in documentation for all available keys

### Added

- Initial project structure
- Basic app configuration
- Test suite setup
- CI/CD workflows

## [0.1.0] - 2025-12-09

### Added

- Initial alpha release
- Project scaffolding
- Poetry configuration
- GitHub Actions workflows
- Issue templates
- Copilot instructions

[Unreleased]: https://github.com/SamuelJennings/django-cotton-layouts/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/SamuelJennings/django-cotton-layouts/releases/tag/v0.1.0
