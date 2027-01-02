# Search engines

A project with public pages can let search engines find them. django-mvp serves `robots.txt`,
which tells crawlers which paths to skip, and `sitemap.xml`, which lists the pages to index. Your
project and every [mounted app](../mounted-apps.md) can add their own pages to the sitemap.

Both are off by default, because many sites built on django-mvp are private. With the setting off,
neither address exists, so a project that already serves its own `robots.txt` keeps it.

## Turning it on

```python
# settings.py
INSTALLED_APPS = [
    # ...
    "django.contrib.sitemaps",
]

MVP_CONFIG = {
    "seo": {
        "robots": {
            "disallow": ["/account/", "/admin/"],
            "allow": [],
        },
    },
}
```

`"seo": True` turns both on with no paths in `robots.txt`, which lets crawlers read every page.

`django.contrib.sitemaps` draws the sitemap's XML. Leaving it out of `INSTALLED_APPS` while the
setting is on is reported when the project starts (`mvp.E023`).

Both files are served by `mvp.urls`, the URLconf that serves the Account Center, mounted at the
site root. If your project doesn't mount it yet:

```python
# urls.py
from django.urls import include, path

urlpatterns = [
    path("", include("mvp.urls")),
    # ...
]
```

## robots.txt

`/robots.txt` names every path in `disallow`, then every path in `allow`, for all crawlers, and
ends with the sitemap's address. With both lists empty it disallows nothing.

To write the file differently, override the template `mvp/seo/robots.txt` in your project. It
gets `disallow`, `allow` and `sitemap_url`.

## sitemap.xml

`/sitemap.xml` lists every sitemap your project registers and every sitemap a mounted app
provides. A sitemap is a [`django.contrib.sitemaps.Sitemap`](https://docs.djangoproject.com/en/stable/ref/contrib/sitemaps/):
a `Sitemap` subclass, an instance, or a function that returns an instance.

### Your project's pages

Register a sitemap from an `AppConfig.ready()` or your `urls.py`:

```python
from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from mvp.seo import register


class PageSitemap(Sitemap):
    def items(self):
        return ["home", "about"]

    def location(self, item):
        return reverse(item)


register("pages", PageSitemap)
```

Each name can be registered once. A second registration under the same name raises
`ImproperlyConfigured`.

### A mounted app's pages

A package built on django-mvp sets `sitemap` on its `MountedApp` class, and its pages are listed
under whatever prefix the host mounts it at:

```python
class LiteratureApp(MountedApp):
    name = _("Literature")
    urls = "literature.urls"
    landing = "literature:index"
    sitemap = LiteratureSitemap
```

A host can set or replace it on the instance: `LiteratureApp(sitemap=None)` leaves the app out.
Two mounts of the same app each add their own sitemap. An app whose `check` refuses the request
for the sitemap adds nothing to it, so an app closed to anonymous visitors stays out of the file a
crawler reads.

## Addresses come from the Sites framework

The addresses in `sitemap.xml`, and the sitemap address at the end of `robots.txt`, use the domain
of the current `Site`. With `django.contrib.sites` installed, the `Site` row must hold the real
domain, such as `www.example.org`, or every address points at `example.com`. Without it, the
domain is the request's host.
