"""The package's URLs.

A project includes this once, at the site root::

    from django.urls import include, path

    urlpatterns = [
        path("", include("mvp.urls")),
    ]

Each route here chooses its own address, so a project never has to put the
package's pages behind a prefix it picked for one of them. The Account
Center's pages live under ``account/``. The installable-app files sit at the
root, where a service worker has to be served from to control every page.

The landing page's URL name is left un-namespaced, ``account-center`` (FS-013):
the shell's own user menu already reverses that bare name, and namespacing it
would break every page already written against it. Do not add an ``app_name``
here.

Mounting this also registers ``account_login`` and ``account_logout`` — a
development-only sign-in and sign-out, so a page guarded by
``LoginRequiredMixin`` is reachable before a project installs an
account-management app. See docs/account-center.md.

While ``MVP_CONFIG["pwa"]`` is set, mounting this also serves the
installable-app files, ``manifest.webmanifest`` and ``sw.js``, and the page that
tells a visitor how to install the site, ``install/``. With the setting off
those three routes do not exist. See docs/installable-app.md.

While ``MVP_CONFIG["seo"]`` is set, mounting this also serves ``robots.txt``
and ``sitemap.xml``. With the setting off neither route exists, so a project
serving its own files at those addresses keeps them. See
docs/developer/search-engines.md.

Once django-mvp-accounts (``mvp_accounts``) is installed, this URLconf
contributes neither name: that package's sign-in and sign-out pages answer
them, and which view answers those two addresses never depends on the order
two URLconfs were mounted in. The reasoning is in
docs/adr/0024-a-stand-in-page-withdraws-when-the-real-app-arrives.md.
"""

from django.urls import URLPattern, URLResolver, path

from .config import MVP_CONFIG
from .mounted import mount
from .pwa.views import InstallView, manifest, service_worker
from .seo import robots_txt, sitemap
from .utils import app_is_installed
from .views.account import SignInView, SignOutView, account_center
from .views.preferences import set_language

urlpatterns: list[URLPattern | URLResolver] = [
    path("account/preferences/language/", set_language, name="mvp-set-language"),
    mount("account/", account_center),
]

if MVP_CONFIG["pwa"]:
    urlpatterns += [
        path("manifest.webmanifest", manifest, name="mvp-pwa-manifest"),
        path("sw.js", service_worker, name="mvp-pwa-service-worker"),
        path("install/", InstallView.as_view(), name="mvp-pwa-install"),
    ]

if MVP_CONFIG["seo"]:
    urlpatterns += [
        path("robots.txt", robots_txt, name="mvp-seo-robots"),
        path("sitemap.xml", sitemap, name="mvp-seo-sitemap"),
    ]

if not app_is_installed("mvp_accounts"):
    urlpatterns += [
        path("account/login/", SignInView.as_view(), name="account_login"),
        path("account/logout/", SignOutView.as_view(), name="account_logout"),
    ]
