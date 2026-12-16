# FS-013: Account Center

**Serves**: G1 (A complete, responsive application shell that a project configures rather than builds), G7 (Customization that never dead-ends, from view configuration through component override to a project's own CSS), G10 (A consistent UI around the third-party packages projects already rely on, without extending or replacing them)

The Account Center is the part of the shell where a signed-in person manages their own account. It has a landing page at `/account/` and a preferences page at `/account/preferences/`, where the person chooses their timezone, their language and whatever preferences the project's installed apps declare. Any installed app can add a page, a menu entry, a landing-page card or a preferences group to it without importing from any other account package.

A project gets it by including the package's URLconf, `mvp.urls`, at the site root. The same URLconf registers a development-only sign-in and sign-out, so a page guarded by `LoginRequiredMixin` is reachable before the project installs an account-management app. Once django-mvp-accounts (`mvp_accounts`) is installed, those two pages stand down and that package's own pages answer at the same URL names. The Account Center is a mounted app (FS-014): on its pages the sidebar draws `AccountCenterMenu` under a "Back to *site name*" link.

## User stories

### US-1 — A developer gives their project the Account Center — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

The developer includes `mvp.urls` at the site root, sets `LOGIN_URL = "account_login"`, adds `object_preferences` to `INSTALLED_APPS`, gives the user model `mvp.models.PreferencesMixin` (or a `PreferencesField` under another name) and lists `mvp.middleware.PreferencesMiddleware` below `AuthenticationMiddleware`. The shell's user menu then links to the Account Center, and a page guarded by `LoginRequiredMixin` sends an anonymous visitor to a sign-in page that exists.

**Acceptance scenarios**

1. **Given** a project that includes `mvp.urls` at the root, **When** a signed-in person opens `/account/`, **Then** the landing page renders with its heading, its introduction and the Preferences card, and the sidebar draws `AccountCenterMenu` under a "Back to *site name*" link.
2. **Given** a project that does not include `mvp.urls`, **When** any shell page renders, **Then** it renders without error and the user menu has no Account Center row.
3. **Given** an anonymous visitor, **When** they open `/account/`, **Then** they are redirected to `LOGIN_URL` with `next` set to `/account/`.
4. **Given** a user model with no `PreferencesField`, **When** the project starts, **Then** startup stops with `ImproperlyConfigured` naming the model and `PreferencesMixin`.
5. **Given** `object_preferences` missing from `INSTALLED_APPS`, **When** the system checks run, **Then** `mvp.E004` is reported. **Given** `PreferencesMiddleware` missing or listed above `AuthenticationMiddleware`, **Then** `mvp.W006` is reported.
6. **Given** a project that subclasses `AccountCenterView` and routes it at `account/` under the name `account-center` ahead of the include, **When** a person opens `/account/`, **Then** the subclass answers and every link to the Account Center still resolves.

### US-2 — A developer adds their app's pages to the Account Center — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

An installed app's developer appends a `MenuItem` to `AccountCenterMenu` from the app's `menus.py`, writes a page that extends `mvp/account/base.html`, and can put a card on the landing page by shipping its own `mvp/account/overview.html` that extends the same name and adds to the `account.cards` block.

**Acceptance scenarios**

1. **Given** an app that appends an entry to `AccountCenterMenu`, **When** a person opens that entry's page, **Then** the sidebar draws the Account Center's menu with that entry marked current, even though the page is served from the app's own URLs.
2. **Given** an entry with a `check`, **When** the check answers no for a request, **Then** the entry is not drawn for that request. **Given** an entry whose `view_name` does not resolve, **Then** it is dropped and the rest of the menu renders.
3. **Given** a page that extends `mvp/account/base.html` and fills either `account.content` or `content`, **When** it renders, **Then** its content sits in the area's medium-width container.
4. **Given** two apps listed above `mvp` in `INSTALLED_APPS` that each ship `mvp/account/overview.html` extending the same name and calling `{{ block.super }}` in `account.cards`, **When** the landing page renders, **Then** both cards appear beside the Preferences card.
5. **Given** a contributed page with no access mixin, **When** an anonymous visitor opens it, **Then** the area does not refuse them: a contributed page decides its own access.
6. **Given** a contributed page with no `AccountCenterMenu` entry, **When** it renders, **Then** it keeps the host's sidebar.

### US-3 — A developer adds a group of preferences for each person — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

An installed app's developer writes a Django form in the app's `preferences.py` and registers it for the user model with `object_preferences.registry.register`. The group appears as its own fieldset on the preferences page, and the app reads a person's values with `registry.get_preferences(person)[group][field]`.

**Acceptance scenarios**

1. **Given** a form registered for the user model under a name and a `verbose_name`, **When** the preferences page renders, **Then** the group is a fieldset headed by its `verbose_name`, placed in `INSTALLED_APPS` order with the other groups.
2. **Given** a person who has never saved the group, **When** code reads their values through the registry, **Then** each field reads as its form field's `initial`.
3. **Given** a submission where one group's value is invalid, **When** it is saved, **Then** nothing in any group is saved and the field is marked in its own fieldset.

### US-4 — A user chooses their timezone and language — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

A signed-in person opens the Account Center from the user menu, opens Preferences, and chooses their timezone and language. From the next page on, times are shown in their timezone and pages in their language. Choosing a language from the shell's language switcher saves the same preference.

**Acceptance scenarios**

1. **Given** a signed-in person on the preferences page, **When** they choose a timezone and a language and save, **Then** the page returns with a success message and the next page is rendered in that timezone and language.
2. **Given** a person who has never chosen a timezone, **When** the page renders, **Then** the timezone shows the project's `TIME_ZONE`, and the language shows "Automatic", which leaves language negotiation to Django.
3. **Given** a project whose `LANGUAGES` holds one language, **When** the page renders, **Then** it has no language field.
4. **Given** a signed-in person, **When** they choose a language from the shell's language switcher, **Then** the choice is stored as their language preference and Django's `set_language` then sets the cookie and follows `next`.
5. **Given** an address with an `i18n_patterns` language prefix, **When** a person with a stored language opens it, **Then** the prefix's language is used.
6. **Given** any request to the preferences page, **When** it is submitted, **Then** it can only show or change the signed-in person's own preferences.

### US-5 — A developer signs in to a project still under development — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

Before any account-management app is installed, the developer signs in and out through the packaged pages at `/account/login/` and `/account/logout/`. Both pages say that they are for local development only and name django-accounts-center as the app to install for production.

**Acceptance scenarios**

1. **Given** `LOGIN_URL = "account_login"` and no django-mvp-accounts, **When** an anonymous visitor opens a guarded page, **Then** they reach `/account/login/`, and after signing in they return to the page named by `next`.
2. **Given** a sign-in with no `next` and `LOGIN_REDIRECT_URL` left at Django's default, **When** it succeeds, **Then** the person lands on the Account Center. **Given** a project that set `LOGIN_REDIRECT_URL`, **Then** they land there.
3. **Given** a signed-in person, **When** they use the user menu's sign-out row, **Then** it posts to `account_logout` and renders the signed-out page rather than redirecting, unless the project set `LOGOUT_REDIRECT_URL`.
4. **Given** either page, **When** it renders, **Then** it carries the development notice: local development only, no sign-up, password reset or multi-factor authentication, install django-accounts-center for production.
5. **Given** `mvp_accounts` (django-mvp-accounts) in `INSTALLED_APPS`, **When** `mvp.urls` is loaded, **Then** it registers neither `account_login` nor `account_logout`, so that package's pages answer those names whatever the include order.
6. **Given** `DEBUG = False`, **When** the pages are requested, **Then** they still work: they are not gated on `DEBUG`.

### US-6 — A developer puts an entry in a section of the Account Center menu — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

An installed app's developer names the section an entry belongs in when adding it, such as `AccountCenterMenu.append(entry, section="access")`. The entry appears under that section's heading, in the same place whatever else the project has installed and whatever order the apps are listed in, without knowing the name of any other app's entry. A project adds sections of its own.

**Acceptance scenarios**

1. **Given** entries added for the `account`, `integrations`, `access` and `personal` sections, in that order, **When** the menu is read, **Then** they appear as the landing page, then the `personal`, `access`, `integrations` and `account` entries.
2. **Given** entries in `access` and `account`, **When** the menu is drawn, **Then** each set is under its section's heading and the `personal` entries have none. **Given** a section whose entries are all hidden from the request, **Then** its heading is not drawn.
3. **Given** several entries added to one section, **When** the menu is read, **Then** they keep the order they were added in.
4. **Given** an entry appended without a section, **When** the menu is read, **Then** it is in `personal`. **Given** an entry inserted after another, or at a position, without a section, **Then** it joins the section of the entry before it.
5. **Given** an entry inserted ahead of the landing page, **When** the menu is read, **Then** the landing page's entry is still first.
6. **Given** a section name the menu doesn't have yet, **When** an entry is added with it, **Then** that section is added in front of `account`, headed with its name, and the entry is in it.
7. **Given** a project that adds a section with its own heading after `personal`, **When** the menu is drawn, **Then** that section's entries come under that heading, between the `personal` entries and Access.

## Behaviour

### URLs registered by `mvp.urls`

| Address | URL name | View | Present |
|---|---|---|---|
| `account/` | `account-center` | `AccountCenterView` | always (mounted as `AccountCenterApp`) |
| `account/preferences/` | `account-preferences` | `AccountPreferencesView` | always |
| `account/preferences/language/` | `mvp-set-language` | `mvp.views.preferences.set_language` (POST only) | always |
| `account/login/` | `account_login` | `mvp.views.account.SignInView` | only when `mvp_accounts` is not installed |
| `account/logout/` | `account_logout` | `mvp.views.account.SignOutView` | only when `mvp_accounts` is not installed |

`mvp.urls` sets no `app_name`: `account-center` is un-namespaced. There is no `MVP_CONFIG` key that enables, disables or moves the area: including the URLconf is the only switch. Every reverse of these names in shipped markup is conditional, so a project that does not include it sees the links absent rather than an error.

### Views

- `AccountCenterView` (`mvp.views`): `LoginRequiredMixin` + `MVPTemplateView`. `template_name = "mvp/account/overview.html"`, `page_title = "Account Center"`, `page_lead = "Manage your account and see what's available to you here."`, `breadcrumbs = [{"text": "Account Center"}]`. Subclass it to change the title or context.
- `AccountCenterApp` (`mvp.views.account`): the `MountedApp` declaration. `name = "Account Center"`, `icon = "account_center"`, `menu = AccountCenterMenu`, `landing = "account-center"`, no `check`. `account_center` is the instance `mvp.urls` mounts at `account/`.
- `AccountPreferencesView` (`mvp.views.preferences`): `LoginRequiredMixin` + `PageMixin` + django-object-preferences' `PreferencesView`. `get_object()` always returns `request.user`. `get_breadcrumbs()` returns Account Center (linked), then Preferences. The context's `media` merges every group form's media so each asset loads once.
- `set_language` (`mvp.views.preferences`): `require_POST`, `csrf_protect`. For a signed-in person whose `language` is in `LANGUAGES`, and when the `locale` group has a `language` field, it stores the language in the `locale` group. It then returns Django's `set_language` response.
- `SignInView`: Django's `LoginView` with `template_name = "mvp/account/login.html"` and `redirect_authenticated_user = True`. `get_default_redirect_url()` returns `reverse("account-center")` when `settings.LOGIN_REDIRECT_URL` equals `django.conf.global_settings.LOGIN_REDIRECT_URL`.
- `SignOutView`: Django's `LogoutView` with `template_name = "mvp/account/logout.html"` and no `next_page`. POST only, as Django's own view is.
- `SignInView` and `SignOutView` are not exported from `mvp.views` and are not meant to be subclassed.

### Menu

`mvp.menus.AccountCenterMenu` is an `AccountMenu`, a `flex_menu.Menu` labelled "Account navigation". It ships with two entries: `overview` (`account-center`, icon `account_center`), always first, and `preferences` (`account-preferences`, icon `settings`) in the `personal` section. Entries carry `label` and `icon` in `extra_context` and may carry a `check`. Unresolvable entries are dropped. A page is drawn inside the area when it is served through the mount, or when an `AccountCenterMenu` entry marks it current (FS-014).

After the landing page's entry, the menu keeps its entries in an order of sections. Four ship with it and are always there:

| Section | Heading | For |
|---|---|---|
| `personal` | none | Profile, preferences, notification settings |
| `access` | Access | Email addresses, password, connected accounts, two-factor authentication, sessions |
| `integrations` | Integrations | Services and assistants that act for the person |
| `account` | Account | Exporting the person's data, deleting the account. Always last |

- `append`, `extend`, `insert` and `insert_after` take `section`. An entry goes at the end of its section. Without one, `append` and `extend` use `personal`, and `insert` and `insert_after` use the section of the entry before.
- `add_section(name, label=None, *, before=None, after=None)` adds a section, in front of `account` unless placed. The heading defaults to the name capitalised. Adding an existing section changes nothing. Naming an unknown section when adding an entry adds it the same way. `add_section` raises `ValueError` only when `before` or `after` names a section that doesn't exist, or both are given.
- `sections` lists the section names in order.
- The menu's own children stay flat, so `get(name, maxlevel=1)` finds any entry. Only the copy processed for a request puts each headed section's visible entries into a group under its heading, and a section with no visible entries draws no heading.

### The shell's user menu

`c-mvp.user.sidebar-menu`, part of the sidebar footer, draws these rows, each only when its URL name reverses:

- **Account Center**, to `account-center`.
- **Admin Site**, to `admin:index`, for a staff user only.
- Anything passed in its default slot.
- **Log out**, a POST to `account_logout`.

### Templates and blocks

| Template | Role |
|---|---|
| `mvp/account/base.html` | The area's layout. Extends the project's unqualified `base.html`. Fills `app.main` with a `c-mvp.container width="medium"` (896px) holding `{% block content %}{% block account.content %}{% endblock %}{% endblock %}` and the message toasts. Draws no second navigation. |
| `mvp/account/overview.html` | The landing page. Draws the page title and a `#account-center-cards` grid holding `{% block account.cards %}`, which contains the Preferences card. |
| `mvp/account/preferences.html` | The preferences page: one fieldset per registered group, one Save button. |
| `mvp/account/login.html`, `mvp/account/logout.html` | The development sign-in and signed-out pages. A project replaces either by shipping a template at the same path. |
| `mvp/account/_development_notice.html` | The notice both pages include. It has no setting to suppress it. |

A project whose own `base.html` replaces the whole `app` block must keep an `app.main` block inside it, or the area's container is not drawn. A landing-page card is a `c-card` with an `href`, a `c-card.header` (title and icon) and a `c-card.body`. An app that contributes one must be listed above `mvp` in `INSTALLED_APPS`. Breadcrumbs on a contributed page come from the page's own `breadcrumbs` or `get_breadcrumbs()`, or from the `app.breadcrumbs` template block. The area resolves no trail from the menu.

### Preferences

- `mvp.models.PreferencesMixin`: an abstract model that adds `preferences = PreferencesField()`. A model that already has an attribute called `preferences` declares a `PreferencesField` under another name.
- `mvp.preferences` runs `require_preferences_field()` when apps load, then registers `LocalePreferences` for the user model as the `locale` group, headed "Timezone and language":
  - `timezone`: django-timezone-field's `TimeZoneFormField` with django-mvp-forms' `TimeZoneSelect` (a searchable select grouped by region). Initial `settings.TIME_ZONE`. Reads as a `zoneinfo.ZoneInfo`.
  - `language`: a `ChoiceField`, not required, with "Automatic" (`""`) followed by `settings.LANGUAGES`. Removed when `LANGUAGES` has fewer than two entries.
- An app's group is any `forms.Form` registered with `@register(get_user_model(), name=..., verbose_name=...)` in its `preferences.py`. Values are read with `registry.get_preferences(person)`, and changed with `.change(group, **values)` and then `.save()`. Code never reads the field by its attribute name.
- `mvp.middleware.PreferencesMiddleware`: for a signed-in person it activates the stored timezone and, unless the path carries a language prefix, the stored language (setting `request.LANGUAGE_CODE`). It sets `Content-Language` on the response, and restores the previous language and deactivates the timezone afterwards. Visitors who are not signed in are left alone.

### System checks

| ID | Level | Condition |
|---|---|---|
| `mvp.E004` | Error | `object_preferences` is not in `INSTALLED_APPS`. |
| `mvp.W006` | Warning | `PreferencesMiddleware` is missing from `MIDDLEWARE`, or listed above `AuthenticationMiddleware`. |

A user model without exactly one `PreferencesField` raises `ImproperlyConfigured` at startup rather than through a check.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **Including a URLconf is the only switch.** A setting to enable or relocate the area would have to be consulted by every reverse in shipped markup, and a missing URL name is already handled where the links are drawn (docs/adr/0019-a-packaged-area-is-reached-by-including-a-urlconf.md).
- **The landing name stays un-namespaced.** The shell's user menu and pages already written for the area reverse the bare `account-center`.
- **The area gates its own pages and no others.** The landing and preferences pages require sign-in. A contributed page is not in the area's request path, so the area could not keep a guarantee it gave for it (docs/adr/0020-an-area-gates-its-own-pages-and-no-others.md).
- **The landing page lists cards, not menu entries.** The menu is already in the sidebar beside it. The Preferences card means the page is never empty.
- **The sign-in pages stand down when django-mvp-accounts is installed** rather than being shadowed by include order. Django resolves the first matching pattern but reverses the last registration, so duplicate names would silently serve the wrong view (docs/adr/0024-a-stand-in-page-withdraws-when-the-real-app-arrives.md).
- **The sign-in pages are not gated on `DEBUG`.** A gate would make URL configuration differ between environments. The on-page notice is what stops them being relied on (docs/adr/0025-shipped-behaviour-is-not-gated-on-debug.md).
- **Signing in lands on the Account Center by default**, because Django's default `/accounts/profile/` does not exist in most projects. A project's own `LOGIN_REDIRECT_URL` wins.
- **Signing out renders a page**, so the development notice is shown on both pages. A project's `LOGOUT_REDIRECT_URL` still takes precedence, as in Django's own view.
- **The notice is an included partial, not a component.** It exists to be read and then removed, so it is not public API (docs/adr/0026-a-component-is-public-api-internal-markup-is-a-partial.md).
- **The language switcher writes the preference.** Otherwise the stored preference would undo a switcher choice on the next sign-in or in another browser. Django's view cannot save a preference, so a small view saves it and then calls Django's view.
- **The theme stays in the browser.** The theme switch keeps its choice in `localStorage`, and preferences are for signed-in people only.
- **Every user model carries preferences**, so an installed app can rely on the field being there (docs/adr/0042-every-user-model-carries-preferences.md).
- **The Account Center menu has sections, and each draws its heading.** Entries used to appear in `INSTALLED_APPS` order, and placing one meant knowing another app's entry name. Shipped headings mean entries from several packages share one heading rather than each package inventing a group. The grouping follows GitHub's settings sidebar: personal settings with no heading, then "Access" and "Integrations".
- **No separate Security section.** Two-factor authentication, passkeys and sessions are about getting into the account, so they belong in Access. A second section would split one subject.
- **The shipped sections are a floor, not a limit.** Things only some sites have, such as a subscription or a person's activity, are sections the package or project providing them adds. New sections go in front of `account` so deleting the account stays last.

## Out of scope

- Sign-up, password reset, email verification, multi-factor authentication and production-ready sign-in. These belong to an account-management app such as django-accounts-center.
- Preferences for visitors who are not signed in.
- A setting that enables, disables or moves the area.

## Code

- `mvp/urls.py`
- `mvp/views/account.py` (`AccountCenterView`, `AccountCenterApp`, `SignInView`, `SignOutView`)
- `mvp/views/preferences.py` (`AccountPreferencesView`, `set_language`)
- `mvp/preferences.py`, `mvp/models.py`, `mvp/middleware.py`
- `mvp/menus.py` (`AccountCenterMenu`)
- `mvp/checks.py` (`mvp.E004`, `mvp.W006`)
- `mvp/templates/mvp/account/`, `mvp/templates/cotton/mvp/user/sidebar_menu.html`
- Docs: `docs/account-center.md`, `docs/developer/preferences.md`
