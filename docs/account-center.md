# Account Center

The Account Center is a place in the shell for a person to manage their own account:
a landing page, and a menu any installed app can add a page or a menu entry to. While a
person is in the area, the sidebar shows that menu under a "Back to *site name*" link.
django-mvp provides the area itself, plus development-only
sign-in and sign-out pages so a page guarded by `LoginRequiredMixin` is reachable
before your project installs anything else. Full account management — sign-up,
password and multi-factor flows, and production-ready sign-in and sign-out — lives in
[django-accounts-center](https://github.com/django-mvp/django-accounts-center), which
is the first app that adds pages to this area.

## Mounting it

The area ships in the package's URLconf, `mvp.urls`. Include it once, at the site root:

```python
# urls.py
from django.urls import include, path

urlpatterns = [
    path("", include("mvp.urls")),
    ...
]
```

The URLconf places its own routes. The Account Center's pages sit under `account/`: the
landing page at `/account/`, and the development sign-in and sign-out pages at
`/account/login/` and `/account/logout/`. Anything else the package serves, such as the
[installable-app](installable-app.md) files, sits at the address it needs, so none of it ends
up behind a prefix that was chosen for the Account Center.

That is the only switch — there is no `MVP_CONFIG` key that enables, disables or
relocates it. A project that never includes the URLconf sees no failure: every reverse
of the area's URL name in shipped markup (the user menu's "Account Center" link, for
one) stays conditional, and the link is simply absent.

The landing page's URL name is `account-center`, deliberately left un-namespaced so
that markup already written against it keeps resolving.

## Giving people a way there

Mounting the URLconf puts the area at an address, and the sidebar footer's fixed
composition already puts a link to it on screen: it renders the log-in button for a
visitor, or the account button for a signed-in person — and the account button's menu is what draws the
Account Center row. Nothing further to configure; the two are complements the shell
already wires together, one per authentication state.

The same user menu draws an "Admin Site" row directly below the Account Center one for a
staff user, once `django.contrib.admin`'s URLs are mounted — being in `INSTALLED_APPS`
alone is not enough. Both conditions are checked the same way the Account Center row
checks its own: a reverse of `admin:index` that resolves to nothing leaves the row absent
rather than a broken link.

The menu's last row signs the person out, and it needs a URL named `account_logout` to
point at. It posts there rather than following a link, because signing out changes state.
Mounting the Account Center's own URLconf already provides that name — see
[Signing in during development](#signing-in-during-development) — so nothing further
needs registering. With no such name resolving at all, the row is left out, the same
rule every other row in this menu follows.

To change what the footer shows instead, override
`templates/cotton/app/sidebar/footer.html` — see
[layout.md](layout.md#sidebar-footer).

## The landing page view

The URLconf points at `AccountCenterView`, exported from `mvp.views`. Most projects never
name it: including the URLconf is enough. Reach for it when you want the area's landing
page to say something of your own — a different title, or context your own template needs:

```python
# urls.py
from django.urls import include, path
from mvp.views import AccountCenterView


class MyAccountCenterView(AccountCenterView):
    page_title = "Your account"


urlpatterns = [
    path("account/", MyAccountCenterView.as_view(), name="account-center"),
    path("", include("mvp.urls")),
]
```

List your route ahead of the include, so it answers `/account/` first. Keep the
`account-center` name if you do this, because the shell's user menu and every
contributed page's trail reverse it.

## Signing in during development

The landing page requires a signed-in user and sends an anonymous visitor to your
project's configured sign-in location. Mounting the URLconf gives you that location
for free: two more pages alongside the landing page, `account_login` and
`account_logout`, meant for local development — the shell's own controls already point
at them, so a guarded page is not a dead end while you are building.

```python
# settings.py
LOGIN_URL = "account_login"
```

Set this beside the include. Django's own default, `/accounts/login/`, is an address
this package does not register, so without it an anonymous visitor to any page guarded
by `LoginRequiredMixin` — including the Account Center itself — is sent to a page that
does not exist.

Both pages carry a notice naming what they do not do and pointing at
[django-accounts-center](https://github.com/django-mvp/django-accounts-center) as what
to install for a production site: no sign-up, no password reset, no multi-factor flow,
and no styling beyond the shell's own entrance page. Installing
[django-mvp-accounts](https://github.com/django-mvp/django-mvp-accounts), the companion
account app, stands them down entirely: with `mvp_accounts` in `INSTALLED_APPS` this
URLconf registers neither name, and that package's own sign-in and sign-out pages answer
at the same two names instead.

They authenticate through whichever backends your project configures. The guarantee
that a failed sign-in does not disclose whether an account exists holds for a backend
that rejects inactive users, as Django's default `ModelBackend` does.

Behind the two names are `SignInView` and `SignOutView` in `mvp.views.account`,
subclasses of Django's own `LoginView` and `LogoutView` that point at the packaged
templates and change almost nothing else. `SignInView` returns you to the page named
by `next` after a successful sign-in, which the shell's log-in button always passes.
Without one it sends you to the Account Center unless your project set
`LOGIN_REDIRECT_URL`, and
`SignOutView` renders a signed-out page instead of redirecting. Unlike
`AccountCenterView`, neither is exported from `mvp.views`, and neither is meant to be
subclassed: a project that needs more from its sign-in page wants a real
account-management app, not a subclass of a page designed to stand down when one
arrives. To restyle either, put your own template at `mvp/account/login.html` or
`mvp/account/logout.html` and yours will be found first.

The area does not gate any page a contributing app adds to it — a contributed page
decides its own access rules, the same way any other view in your project does.

## What it looks like with nothing installed

With no app contributing anything, the landing page renders its own heading and
introduction, and one card in the region where contributed cards appear: the card for
the [preferences page](#the-preferences-page). The landing page is never empty. It does
not fall back to listing the menu — the menu is already in the sidebar.

## The preferences page

Every signed-in person can open `/account/preferences/` (URL name `account-preferences`)
from the "Preferences" entry in the area's menu or from the card on the landing page.
It shows the preferences your project and its installed apps declare for the user
model, each group as a fieldset, with one Save button. The groups follow the order of
`INSTALLED_APPS`. django-mvp declares one, the person's timezone and language, as the form
`mvp.preferences.LocalePreferences` registered under the name `locale` and headed "Timezone
and language". Each fieldset's heading is its group's `verbose_name`:

- **Timezone** is django-timezone-field's `TimeZoneFormField` with django-mvp-forms' `TimeZoneSelect`: a searchable select of the timezones grouped by region, type to find one. It reads as a `zoneinfo.ZoneInfo`. A person who
  has not chosen one gets your project's `TIME_ZONE`.
- **Language** is a select of "Automatic" and the languages in `LANGUAGES`. Automatic
  leaves language negotiation to Django, as for any visitor. A project that offers a
  single language does not show this field.

`mvp.views.preferences.AccountPreferencesView` serves it. The page is always about the person who is signed in. It requires sign-in, and nothing
in the address or the submitted form can make it show or change someone else's
preferences. Saving valid values returns to the page with a success message, and the
very next page uses them. An invalid submission saves nothing and marks the field.

The shell's language switcher saves a signed-in person's choice as this same language
preference. For them it posts to the `mvp-set-language` URL (`/account/preferences/language/`,
POST only) instead of Django's `set_language`, and the page shows what they picked. The view
stores only a language your `LANGUAGES` offers, stores nothing when the project offers a
single language, and then lets Django's `set_language` set the cookie and follow `next`.
Anything you build that posts a language choice can post there too.

The choices take effect through `mvp.middleware.PreferencesMiddleware`, which
[Getting started](getting-started.md) asks you to list below `AuthenticationMiddleware`.

An installed app adds its own group to the page from its `preferences.py`, as
[Preferences](developer/preferences.md) describes.

## The sidebar in the area

The Account Center is a [mounted app](mounted-apps.md), the package's own example of one.
`mvp.urls` mounts it at `account/`, so on its landing page the sidebar draws
`AccountCenterMenu` and none of `AppMenu`, under a link that goes back to the site's home
page. The page carries no second navigation of its own: the layout used to draw the menu a
second time beside the content, and no longer does. The browser tab reads
`| Account Center | <site name>`.

A page an installed app adds to the area is served from that app's own URLs, not from the
area's, so it is not reached through the mount. It is treated as part of the area when
`AccountCenterMenu` has an entry for it, which is why adding the entry from the previous
section is all it takes for the sidebar on that page to show the area's menu, with the entry
marked as current. A contributed page with no menu entry keeps the host's sidebar.

The sign-in and sign-out pages are outside the area's mount, so they keep the host's sidebar.
The area itself carries no visibility check: the landing page requires a signed-in person,
and a contributed page decides its own access.

## Adding a menu entry and a page

An installed app appends to `AccountCenterMenu` from its own `menus.py` and writes a page
that extends the area's layout. It installs nothing else, imports from no other account
package and extends none of its templates.

### A menu entry

```python
# yourapp/menus.py
from flex_menu import MenuItem

from mvp.menus import AccountCenterMenu

AccountCenterMenu.append(
    MenuItem(
        name="notifications",
        view_name="yourapp:notifications",
        extra_context={"label": "Notifications", "icon": "bell"},
    ),
    section="personal",
)
```

Import this module the same way `AppMenu` picks up an app's own entries — autodiscovery,
or an explicit import in `AppConfig.ready()`. See [Navigation](navigation.md).

### Where the entry appears

The menu keeps its entries in an order of sections, so an entry's place doesn't depend on what
else is installed or which app loaded first. The landing page's entry is always first, on its own.
After it come the sections. Four ship with the menu, in this order, and are always there for an
app to rely on:

| Section | Heading | For |
|---|---|---|
| `personal` | none | The person's profile and how the site behaves for them. django-mvp's own "Preferences" entry is here, and so are notification settings. |
| `access` | Access | How the person gets into the account: email addresses, password, connected accounts, two-factor authentication, sessions. |
| `integrations` | Integrations | Services and assistants that act for the person, and the tokens they use. |
| `account` | Account | The person's data and the account itself: exporting it, deleting it. Always last. |

Name the section when you add the entry, as `section="personal"` does above. `append` and
`extend` both take it. An entry joins the end of its section, and entries in one section keep the
order they were added in, which for entries added from apps' `menus.py` modules is the order of
`INSTALLED_APPS`.

Each section except `personal` is drawn under its heading, and a section with nothing the request
can see draws no heading. Two apps that add to `access` share one "Access" heading, so add plain
`MenuItem` entries to a section rather than a `MenuGroup` of your own. The menu's own children are
still the entries themselves, so `AccountCenterMenu.get(name, maxlevel=1)` finds one wherever it
is drawn.

An entry added without a section goes to `personal`. `insert_after` places an entry straight after
the one it names, in that entry's section, and `insert` puts it in the section of the entry before
the position it is given. Both take `section` too.

### Sections of your own

A project isn't limited to the four. Anything only some sites have, such as a subscription or a
person's activity, gets a section from the package or project that provides it. `add_section`
adds one with its heading:

```python
from mvp.menus import AccountCenterMenu

AccountCenterMenu.add_section("subscription", "Subscription")
AccountCenterMenu.append(plan_entry, section="subscription")
```

A new section goes in front of `account`, so deleting the account stays at the bottom. Give
`before=` or `after=` with another section's name to put it somewhere else. Naming a section the
menu doesn't have yet when you add an entry adds it the same way, headed with its name
capitalised. Adding a section that already exists changes nothing, so two apps can both declare
one they share. `add_section` raises `ValueError` only when the section it is told to go next to
doesn't exist. `AccountCenterMenu.sections` lists the sections' names in order.

`AccountCenterMenu` is an instance of `mvp.menus.AccountMenu`, the `Menu` subclass that keeps
the sections.

### A page against the layout

The layout is `mvp/account/base.html`. It puts your page inside a container as wide as a
[medium page](views.md#page-width), an 896px column, and draws nothing else, because the
navigation is the sidebar's. Do not render `AccountCenterMenu` again on the page: a page
that does now shows it twice.

Fill `account.content` or `content`, whichever the page already uses. The two are nested,
so a page from another package that fills `content`, as every django-mvp-accounts page does,
lands in the same container without its templates being renamed.

The layout draws the container by filling `app.main`. A project whose own `base.html`
replaces the whole `app` block has to keep an `app.main` block inside it, or the Account
Center's pages render with that base's main area and no container.

```python
# yourapp/views.py
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse

from mvp.views.extra import MVPTemplateView


class NotificationsView(LoginRequiredMixin, MVPTemplateView):
    template_name = "yourapp/notifications.html"

    def get_breadcrumbs(self):
        return [
            {"text": "Account Center", "href": reverse("account-center")},
            {"text": "Notifications"},
        ]
```

```django
{# yourapp/templates/yourapp/notifications.html #}
{% extends "mvp/account/base.html" %}
{% block account.content %}
  <c-mvp.page>
    <c-mvp.page.title title="Notifications" />
    ...
  </c-mvp.page>
{% endblock account.content %}
```

The area supplies no mixin for the trail: a page declares its own `breadcrumbs`, the same
way any other page built on `PageMixin` does — a static list for a fixed trail, or
`get_breadcrumbs()` where a crumb needs the request or another view's state, as above.
`NotificationsView` composes its own access-control mixin, `LoginRequiredMixin` here,
because the area does not decide another app's access rules.

A page whose view belongs to another package, and so cannot declare `breadcrumbs`, names
its trail in the template instead, by filling the
[`app.breadcrumbs` block](layout.md#a-trail-from-a-template).

### Per-request visibility

A menu entry carrying a `check` is shown only to the requests it answers yes for; an entry
with no `check` is always shown:

```python
AccountCenterMenu.append(
    MenuItem(
        name="billing",
        view_name="yourapp:billing",
        check=lambda request, **kwargs: request.user.has_perm("yourapp.view_billing"),
        extra_context={"label": "Billing", "icon": "credit-card"},
    )
)
```

An entry whose `view_name` cannot be resolved is dropped without affecting the rest of the
menu — the same rule every django-mvp menu already follows, not something the Account
Center adds.

### A page below your entry's own address

A page below your entry — a detail view, say — names its own trail the same way: declare
`breadcrumbs` or `get_breadcrumbs()` on that view too, linking back to the entry above it.
There's nothing to declare on the menu entry itself for this; the area resolves no trail
from the menu at all (Refined 2026-09-14).

```python
class NotificationDetailView(LoginRequiredMixin, MVPTemplateView):
    template_name = "yourapp/notification_detail.html"

    def get_breadcrumbs(self):
        return [
            {"text": "Account Center", "href": reverse("account-center")},
            {"text": "Notifications", "href": reverse("yourapp:notifications")},
            {"text": "Detail"},
        ]
```

## Contributing a card

An installed app puts a card on the landing page by shipping its own copy of the landing
page's template, extending the same name, and adding to its card block — no menu entry, no
`AppConfig` attribute, and no import from any other account package required:

```django
{# yourapp/templates/mvp/account/overview.html #}
{% extends "mvp/account/overview.html" %}
{% load i18n %}
{% block account.cards %}
  {{ block.super }}
  <c-card href="{% url 'yourapp:things' %}" label="{% trans "Your Things" %}">
    <c-card.header title="{% trans "Your Things" %}" icon="overview" />
    <c-card.body><c-mvp.text>{% trans "Keep track of what you own." %}</c-mvp.text></c-card.body>
  </c-card>
{% endblock account.cards %}
```

A landing-page card is an icon, a title and a short description. The header's `href` makes the
whole card the link to its page, so the card has no button and no footer.

Django resolves `{% extends "mvp/account/overview.html" %}` to the *next* template of that
name in the loader path, not back to itself — so several apps can each ship this same
filename, each adding their own card, chaining through `{{ block.super }}`. Put
`{{ block.super }}` first in the block, as above, so your card appears after whatever an
earlier app in the chain already added; put it last to appear before. The chain always ends
at django-mvp's own template, which declares the block empty, so an app that ships no
override changes nothing.

**Ordering matters.** The template loader returns the *first* app in your project's
`INSTALLED_APPS` that ships a template with this name — that's the copy the view actually
renders, and the one whose `{% extends %}` starts the chain. List an app that contributes a
card *before* `"mvp"` in `INSTALLED_APPS`; an app listed after it is never reached, and its
card never renders. This is the ordinary Django convention for overriding a packaged
template from your own app, not something the Account Center adds — most projects already
list their own apps ahead of their third-party ones.

A card's template is part of the same render as the rest of the page — the same context,
not a context of its own. `request`, `user`, `page` and anything your project's context
processors provide are all visible to it, the same as any other block on the page. If your
card needs data beyond what that context already carries, fetch it in the template — a
custom template tag or filter is the natural place — since the block shares its context
with the page around it rather than getting one of its own.

A card that depends on an optional app often needs to tell "nothing here yet" apart from
"this project doesn't have that app at all" — a notifications card, for instance, wants
a different empty state when the project's `notifications` app isn't installed than when it
is installed and simply has no rows. The `app_is_installed` filter answers that from the template, the same
question `mvp.utils.app_is_installed` answers from Python:

```django
{% load i18n mvp %}
{% if "notifications"|app_is_installed %}
  <c-card>
    <c-card.header title="{% trans "Notifications" %}" icon="bell" />
    <c-card.body>...</c-card.body>
  </c-card>
{% endif %}
```
