# Site settings

Some settings belong to the running site rather than to its code: its name and a short
description, its logos, its contact details. Kept in Django settings, each change needs a
redeploy, and an administrator can't make it. django-mvp gives a project a model for them
that administrators edit in the Django admin, with one record per site from
`django.contrib.sites`.

## Writing the model

Subclass `SiteSettings` and add the fields your site needs. Give each a default, because a
site's record is created, with its defaults, the first time it is read.

```python
# myproject/models.py
from django.db import models
from mvp.site_settings import SiteSettings


class MySiteSettings(SiteSettings):
    tagline = models.CharField(
        max_length=100,
        blank=True,
        default="",
        verbose_name="tagline",
        help_text="A short line shown under the site's name.",
    )
    contact_email = models.EmailField(
        blank=True,
        default="",
        verbose_name="contact email",
        help_text="Where visitors write to.",
    )

    class Meta:
        verbose_name = "site settings"
        verbose_name_plural = "site settings"
```

Run `makemigrations`. `SiteSettings` adds one field, `site`, and a site can have at most one
record: a second one is refused by the database and by the admin's form.

Then name the model in your settings, and make sure the sites framework is installed:

```python
INSTALLED_APPS = [
    # ...
    "django.contrib.sites",
]
SITE_ID = 1

MVP_CONFIG = {
    "site_settings": "myproject.MySiteSettings",
}
```

A label that names no subclass of `SiteSettings`, or the setting without
`django.contrib.sites`, is reported when the project starts (`mvp.E024`).

## The admin

Register the model with `SiteSettingsAdmin`:

```python
# myproject/admin.py
from django.contrib import admin
from mvp.site_settings import SiteSettingsAdmin

from .models import MySiteSettings

admin.site.register(MySiteSettings, SiteSettingsAdmin)
```

With one site, the model's entry in the admin opens that site's settings rather than a list
of one. With several, it lists one record per site, and offers adding only while a site has
none. Subclass `SiteSettingsAdmin` to add fieldsets or anything else a `ModelAdmin` takes.

## Reading the settings

Templates get the current site's record as `site_settings`, from django-mvp's
`mvp_config` context processor, which a project already has:

```html
<p>{{ site_settings.tagline }}</p>
```

It is read only when a template first asks for it. In Python, use `get_site_settings()` for
the model the setting names, or the model's own class methods:

```python
from mvp.site_settings import get_site_settings

settings_row = get_site_settings(request)       # the current site's record
MySiteSettings.current(request)                 # the same, from the model
MySiteSettings.current()                        # outside a request: SITE_ID's site
MySiteSettings.for_site(site)                   # one particular site
```

The current site is `request.site` when `CurrentSiteMiddleware` is installed, else the site
the sites framework finds for the request, and the site `SITE_ID` names when there is no
request, such as in a management command or an email.

Always read a record through these. They create it when it is missing and keep it in the
cache, so reading it on every page makes no query. Saving or deleting a record clears its
cached copy. A change made with `QuerySet.update()` skips that, and shows once the cached
copy expires (the cache's `TIMEOUT`, five minutes by default). With several server processes,
use a cache they share, such as Redis or Memcached, so a save clears every process's copy.

## Translated fields

A project that translates its site's name or description can build the model with
django-parler's `TranslatableModel` and `TranslatedFields` alongside `SiteSettings`, and
register it with an admin that combines `SiteSettingsAdmin` with parler's
`TranslatableAdmin`. django-mvp does not depend on django-parler, and its own tests do not
cover that combination.
