# FS-013 research

Built from:

- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/028-move-account-center/research.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/030-development-sign-in/research.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/045-user-preferences/research.md

## The Account Center area

What reading the two packages settled before planning. Every claim here names where it was read.

### The shell already reaches for an account area it does not have

`mvp/templates/cotton/user/sidebar_menu.html:12-17` reverses `account-center` and, when that name
resolves, draws a menu entry with `icon="account_center"`. Neither the URL name nor the icon key
exists in this package: `account_center` is registered in django-accounts-center's pack
(`dac/icons.py`), and the URL name comes from `dac/urls.py`. In a project without that package the
entry is skipped, so nothing raises, and the icon would render empty if it ever did.

This is why US-1 is worth delivering on its own: it closes a gap the shell already has rather than
only preparing for US-2.

### Breadcrumbs moved into the header, and django-accounts-center predates the move

`mvp/templates/cotton/app/header/navbar.html:40-42` renders `page.breadcrumbs` in the navbar, and
`mvp/views/base.py:114-171` (`PageMixin`) is what puts them in the context. The comment in
`mvp/templates/page_view.html` records the move: the trail used to open the page on a row of its
own and is now drawn in the app header.

django-accounts-center draws its own `<c-breadcrumbs>` bar inside the content
(`dac/templates/dac/base.html`), which was correct when it was written. Reproducing that here would
put two trails in two places on the same page, so the area supplies `page.breadcrumbs` instead. The
resolution logic it needs — which section the current request belongs to, including for pages below
a section's own address — is the one piece worth moving rather than rewriting
(`dac/menus.py:41-71`).

### Menus are found by name on a single global tree

`flex_menu/menu.py:572-622`: every `Menu` attaches to one module-level `root`, and
`MenuItem.get()` resolves a name with `anytree`'s `find_by_attr`, which returns the first match it
finds. `{% render_menu "AccountCenterMenu" %}` therefore resolves to whichever of two same-named
menus is encountered first, and app import order decides which. The collision with
django-accounts-center is real, silent, and not detectable from inside either package. Recorded as
D1: the name stays, the changelog carries the version relationship.

### The package ships no URLconf at all

There is no `mvp/urls.py` (`find mvp -name urls.py` returns nothing), and no documentation page
mentions including one. Every packaged view today is wired up by the project. The area therefore
introduces the package's first URLconf, which is why D2 records the namespacing choice explicitly:
un-namespaced, because the shell's own markup already reverses the bare name.

### The contribution mechanisms already exist and need no new machinery

- **Menu contribution** — `mvp/menus.py` documents a project appending to `AppMenu` from its own
  `menus.py`, imported from its app config's `ready()`. An app adding to the account menu does the
  same thing to a different menu.
- **Per-request visibility** — django-flex-menus takes a `check` callable per item, which is the
  whole of the mechanism django-accounts-center's ADR 0002 rests on. Nothing needs to be layered
  over it, and the story asserts it rather than building it.
- **Unresolvable entries** — `flex_menu/menu.py:391-399` drops an item whose URL will not resolve,
  and `mvp/menus.py` documents that behaviour already. The story asserts it.
- **Card contribution** — walking `apps.get_app_configs()` for optional attributes is what
  `dac/views.py:25-37` does, in fourteen lines, with no registry. The same shape is kept, with the
  attribute names changed off that package's prefix.

### Templates a page in the area extends

`mvp/templates/base.html` is an unqualified name the package ships as a forwarder to
`mvp/base.html`, explicitly so a project can own it and a reusable app can extend it without asking
its host (the comment in that file says so). The area's layout extends `base.html` for that reason,
where django-accounts-center extends `mvp/base.html` directly and so bypasses a project's own base.

### Nothing here needs a browser

The responsive behaviour is a class swap at the shell's configured breakpoint, and Article XIV
requires anything expressible as a rendered-template assertion to be written that way. The existing
`tests/test_components/test_layout_config.py` is the pattern for asserting breakpoint-derived
classes.

## Development sign-in and sign-out pages

What was read in this repository before planning, and what each reading settles. Every finding
below is a fact about code that is on `main` today, not a proposal.

### R1 — The shell's two controls, and exactly which names they look for

`mvp/templates/cotton/actions/login.html` reverses `account_login` first and falls back to
`login`, and renders nothing when neither resolves.
`mvp/templates/cotton/user/sidebar_menu.html` reverses `account_logout`, and draws both the
log-out row and the POST form it submits only when that name resolves.

**Settles**: the names the packaged entries must register are `account_login` and
`account_logout` — allauth's names, which is also why FR-003's stand-down is the whole of the
interoperation story. Nothing in either component changes for this feature; they start drawing
because the names begin resolving.

### R2 — The sign-out control already submits a form, so a POST-only endpoint is what it needs

The user menu's log-out row is `type="submit" form="logoutForm"`, and the hidden form beside it
carries `{% csrf_token %}` and `method="post"`. Django's `LogoutView` has been POST-only since
Django 5.0 and answers a GET with 405.

**Settles**: FR-004 needs no code — it is Django's own behaviour, and the assertion is a test,
not an implementation.

### R3 — `LOGIN_REDIRECT_URL` has a global default, so "the project has not set one" is testable

`django.conf.global_settings.LOGIN_REDIRECT_URL` is `"/accounts/profile/"`. A project that has
expressed no preference has exactly that value; any other value came from the project.

**Settles**: FR-007's precedence is implemented by comparing `settings.LOGIN_REDIRECT_URL`
against the global default and falling back to `account-center` only when they are equal. The
demo sets `LOGIN_REDIRECT_URL = "/"` (`demo/settings.py:98`), so the demo exercises the
project-wins branch and the test suite exercises both.

### R4 — Django's `AuthenticationForm` already asks for the user model's own field

`AuthenticationForm.__init__` reads `UserModel.USERNAME_FIELD` and sets the first field's label
from that field's `verbose_name`, and its `invalid_login` error is a non-field error phrased
identically whether or not the account exists.

**Settles**: FR-005 and FR-006 are Django's, provided the template renders `form.username` by
its own attributes rather than hard-coding a label. The demo's current template
(`demo/templates/registration/login.html`) hard-codes `Username`, which is the one thing the
packaged version must not carry over.

### R5 — The package already has the layout an anonymous-facing page wants

`mvp/templates/mvp/entrance.html` is documented as "the page anonymous-facing views extend": a
full-screen background with one centred card, with `{% block entrance %}` available to a page
that wants a different card width. The demo's login template already extends it and overrides
that block for a narrower card.

**Settles**: the packaged sign-in page extends `mvp/entrance.html`; no new layout template and
no new component. `mvp/entrance.html` extends `mvp/base.html`, so the page is inside the shell's
document — the stylesheet, the theme script and the front-end runtime all apply.

### R6 — Where a packaged Account Center template lives, and how a project overrides it

`mvp/templates/mvp/account/overview.html` is the existing packaged page in this area, reached by
`AccountCenterView.template_name`. A project overrides any packaged template by shipping its own
at the same path, because `mvp` is an app template directory like any other.

**Settles**: the two new templates are `mvp/templates/mvp/account/login.html` and
`mvp/templates/mvp/account/logout.html`, and FR-010's override point is the ordinary one — it
needs a test, not a mechanism.

### R7 — `app_is_installed` is already the package's answer to "is that other app here"

`mvp/utils.py:63` exports `app_is_installed`, a thin wrapper over `django.apps.apps.is_installed`,
and django-accounts-center's own `dac/urls.py` guards its integration URLs with it.

**Settles**: FR-003's guard is `app_is_installed("allauth.account")` in `mvp/urls.py`. Both sides
of the pairing then use the same helper for the same purpose.

### R8 — Testing FR-003 honestly requires allauth to be importable

`override_settings(INSTALLED_APPS=[..., "allauth.account"])` calls `apps.set_installed_apps()`,
which imports the app. There is no way to assert "the packaged entries are absent when allauth is
installed" without allauth present, and `mvp/urls.py` is a module Django caches, so the
assertion also needs `importlib.reload` under the overridden setting.

**Settles**: `django-allauth` joins the **test** dependency group, not the runtime one. The
justification is Article VII's: US-2's entire claim is about what happens when allauth is
present, and D1 exists because that failure is silent. A claim about allauth that is never
executed against allauth is the failure mode the decision was written to prevent. The published
package's runtime dependency set is unchanged.

### R9 — What the demo wires today, and what depends on it

`demo/urls.py` registers `account_logout` itself with Django's `LogoutView`, mounts
`django.contrib.auth.urls` at `accounts/`, and ships `demo/templates/registration/login.html`.
The only other reference to a name from that URLconf is
`demo/templates/demo/components/link.html:8`, which reverses `login` in a component-docs example.

**Settles**: FR-014/SC-006 remove all three, and the one example link moves to `account_login`.
Nothing in `demo/` reverses `password_change`, `password_reset` or any other name that URLconf
provides, so dropping the include costs the demo nothing.

### R10 — The test suite already has the fixtures this feature's URL tests need

`tests/urls_without_logout.py` and `tests/urls_logout_only.py` are purpose-built URLconfs used by
the sidebar-menu component tests, and `tests/test_views/test_account.py` builds its own urlconf
inline rather than leaning on `demo/urls.py`.

**Settles**: the new URL-resolution tests follow the pattern that is already there.

### R11 — The test configuration allauth needs, read from the installed package (T001)

`django-allauth` 65.19.4 is now in the test dependency group. Read from the resolved package
rather than its documentation:

- **`allauth/account/apps.py:14-20`** — `AccountConfig.ready()` raises `ImproperlyConfigured`
  unless `allauth.account.middleware.AccountMiddleware` is in `settings.MIDDLEWARE`. This runs
  when the app registry populates, so it fires on the way *into* a settings override, not later.
- **`django/test/utils.py:497-505`** — `override_settings.enable()` calls
  `apps.set_installed_apps()` **before** it installs any other overridden value. A single
  `override_settings(INSTALLED_APPS=[...], MIDDLEWARE=[...])` therefore populates the app registry
  while `MIDDLEWARE` still holds its original value, and allauth's check raises.

  **The two overrides must be nested**: `MIDDLEWARE` outside, `INSTALLED_APPS` inside. Verified
  both ways against the resolved packages — one combined override raises, the nested pair gives
  `apps.is_installed("allauth.account") is True` inside and `False` after.
- **`allauth/account/urls.py:10-13`** — the URLconf US-2 mounts is `allauth.account.urls`, and it
  registers `account_login` at `login/` and `account_logout` at `logout/`, the two names this
  feature's entries would otherwise duplicate.
- `allauth.account` alone is enough for the app registry, confirmed by probe. The test
  configuration installs `allauth` beside it as well, because that is what a real project does and
  it is where allauth's own templates come from.

## Preferences

What the plan needs settled, read against main on 2026-11-07.

### Planning notes

#### Integrate django-object-preferences, don't rewrite it

**Adopted.** django-object-preferences 0.2.0 becomes a runtime dependency (`>=0.2,<0.3`), and
`object_preferences` joins the apps a project installs. django-mvp uses, unchanged:

- `PreferencesField`, through the mixin.
- The registry and its `register` decorator, for the timezone and language group.
- `registry.get_preferences(record)`, added in 0.2.0, to read a person's preferences whatever the
  field is named (FR-011).
- `PreferencesView`, subclassed only to choose the record (the signed-in person), add the sign-in
  requirement and point at a template drawn in the shell. Its saving, validation and all-or-nothing
  handling are its own.

Its plain page template is replaced by a django-mvp template of its own name, the same way the
package's other integrations restyle a third-party page.

#### A user model mixin, required

**Adopted.** The mixin is an abstract model carrying one `PreferencesField`. A project whose user
model has no preferences field is stopped at startup. The check runs when the timezone and language
group is registered, before django-object-preferences raises its own, less specific error, so the
message names the mixin and the alternative of a field under another name.

#### The field may have another name

**Adopted, through django-object-preferences 0.2.0.** No class constant or class method is needed:
the registry finds the field by its type, and `registry.get_preferences(record)` reads it without
the name. Everything django-mvp writes goes through that call. The documentation tells an app's
developer to do the same.

### Approach

1. **Install.** `django-object-preferences` in `dependencies`, `object_preferences` in the
   installation guide's `INSTALLED_APPS`, and a system check that names it when it is missing,
   because without it no group is ever registered and the page would be empty.
2. **The mixin.** `mvp.models.PreferencesMixin`, abstract, one field. The package itself stays
   without a concrete model and without migrations.
3. **The timezone and language group.** `mvp/preferences.py`, picked up by django-object-preferences'
   own autodiscovery. Registered for `get_user_model()` under the name `locale`.
   - **Timezone:** a choice over `zoneinfo.available_timezones()`, grouped by region so the select
     is navigable without a script, with the project's `TIME_ZONE` as its default. A person who
     never chooses follows the project's setting if it later changes.
   - **Language:** a choice over the project's `LANGUAGES`, plus an empty "automatic" choice as the
     default, which leaves the language to Django's own negotiation (FR-007, scenario 5). The field
     is removed when the project offers one language (FR-006).
   - A stored value the project no longer offers already reads as the default in
     django-object-preferences (FR-009), so nothing is added for it.
4. **Applying them to each request.** A middleware, listed after `AuthenticationMiddleware`. For a
   signed-in person it activates their timezone for the request and deactivates it afterwards, and
   activates their language and sets `request.LANGUAGE_CODE` when they chose one. Django's
   `LocaleMiddleware` runs before authentication, so it cannot read the person's choice itself. Its
   response handling runs after ours, so the `Content-Language` header follows the activated
   language. Without the middleware nothing fails, the choices just have no effect, so a system
   warning names it when it is missing.
5. **The language switcher writes the preference (FR-008).** A small view in `mvp.urls`, at
   `account/preferences/language/`, that saves a valid language to a signed-in person's preferences
   and then hands the request to Django's own `set_language` view, which does the cookie, the
   `next` redirect and the validation it already does. The switcher posts there for a signed-in
   person and to `set_language` for a visitor.
6. **The page.** `account/preferences/` in the Account Center's URLconf, an entry in
   `AccountCenterMenu`, and a card in the landing page's own `account.cards` block. Each group is a
   fieldset drawn through the shell's form rendering, with the group's name as its heading.
7. **The demo and the tests.** A new demo app, `demo.users`, with `User(PreferencesMixin,
   AbstractUser)` as `AUTH_USER_MODEL`. It has to be an app of its own: the user model must exist in
   its app's first migration, because `django.contrib.admin`'s first migration depends on it, and
   `demo`'s first migration is already taken. The tests inherit it through `tests/settings.py`.
   Every test already creates users through `get_user_model()`, so none changes for the swap. The
   development database is rebuilt from `seed_demo`.

### Spec deltas found in research

- **SC-002 says "no new setting".** Applying the choices to each request needs one middleware line,
  and the package needs `object_preferences` in `INSTALLED_APPS`. Both are installation steps of the
  kind the guide already lists, but the criterion as written is false. To be put to Sam at plan
  approval: SC-002 reads "with one change to its user model, one migration, and two installation lines".
- **A breaking change for every existing project.** Upgrading stops a project whose user model has
  no preferences field. The release is a minor version and its changelog entry says what to add.

### What already exists

```
user model field for preferences       · 3, package · object_preferences.fields.PreferencesField
mixin carrying the field               · 7, new     · searched mvp/, object_preferences: no abstract model ships
timezone field and its choices         · 6, package · timezone_field.TimeZoneFormField (django-timezone-field)
grouped, searchable timezone control   · 3, package · mvp_forms.widgets.TimeZoneSelect (django-mvp-forms 0.10.0)
language list                          · 4, Django  · settings.LANGUAGES
storing, validating and saving groups  · 3, package · object_preferences RecordPreferences.get_form / apply / save
reading without the field's name       · 3, package · object_preferences.registry.registry.get_preferences
preferences page                       · 3, package · object_preferences.views.PreferencesView, subclassed for get_object and the template
sign-in requirement on the page        · 4, Django  · django.contrib.auth.mixins.LoginRequiredMixin
page in the shell                      · 2, repo    · mvp/account/base.html, MVPTemplateView's PageMixin breadcrumbs
form rendering                         · 3, package · crispy_forms with mvp_forms' template pack
menu entry                             · 2, repo    · mvp.menus.AccountCenterMenu.append
landing card                           · 2, repo    · mvp/account/overview.html account.cards block
activating timezone per request        · 7, new     · searched Django (documents a sample middleware only), django-timezone-field (a field, no activation), django-tz-detect (browser detection, no stored choice)
activating language per request        · 4, Django  · django.utils.translation.activate, inside the same middleware
language switch and its cookie         · 4, Django  · django.views.i18n.set_language, called by the wrapper
saving the switcher's choice           · 7, new     · searched Django, object_preferences: nothing writes a stored preference on set_language
startup check                          · 2, repo    · mvp/checks.py, the existing mvp.E/W check pattern
```

### Assumptions checked

- **The Account Center takes a page, a menu entry and a landing-page card.** Holds. 28 tests
  selected by `account_center` and the 55 in `tests/testapp_account` pass on main.
- **The shell's language switcher posts to Django's `set_language`.** Holds. The demo routes it at
  `/i18n/setlang/` and installs `LocaleMiddleware`. The switcher's 9 tests pass on main.
- **django-object-preferences 0.2.0 is on PyPI with `registry.get_preferences`.** Holds. Released
  2026-11-06. `PreferencesView.get_preferences` already uses it.
- **A user model without a preferences field is caught at startup.** Holds in
  django-object-preferences, with a message that does not name the mixin. The plan raises its own
  first.
- **The preferences field can have any name.** Holds. `registry.get_field(model)` finds it by type.
- **Swapping the demo's user model breaks no test.** Every test creates users through
  `get_user_model()`. 18 references to `auth.models` are all `AnonymousUser`, which does not change.
- **The standard timezones are available without another package.** Holds. `zoneinfo` lists 599.
