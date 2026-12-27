"""
Test-specific Django settings.

The full application configuration (INSTALLED_APPS, MIDDLEWARE, TEMPLATES,
EASY_ICONS, FLEX_MENUS, …) lives in ``demo/settings.py`` and is inherited here.
This module only *pins* the handful of ``MVP_CONFIG`` values the test suite
asserts on, so experimenting with the demo (``demo/settings.py``) can never
break the tests.
"""

"""
Test-specific Django settings.

These settings stand alone: nothing here is read from ``demo/settings.py``, so
changing the demo's settings, middleware or templates for presentation never
changes what the test suite sees. The apps, middleware and templates listed
below are the smallest set the packaged pages need. The demo's own apps are
installed because the demo's models, URLs and pages are still what most tests
build on, and ``tests/test_demo/`` tests the demo itself.
"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve(strict=True).parent.parent
SECRET_KEY = "test-secret-key-for-testing-only"
DEBUG = True
ALLOWED_HOSTS = ["*"]
USE_I18N = True
SITE_ID = 1
AUTH_USER_MODEL = "users.User"
X_FRAME_OPTIONS = "SAMEORIGIN"

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.sites",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    "demo",
    "demo.library",
    "demo.users",
    "mvp",
    "mvp_layout",
    "daisy_cotton",
    "daisy_cotton_ext",
    "easy_icons",
    "crispy_forms",
    "mvp_forms",
    "flex_menu",
    "django_cotton",
    "object_preferences",
    "django_filters",
    "modelsearch",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django_htmx.middleware.HtmxMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "mvp.middleware.PreferencesMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django.middleware.common.CommonMiddleware",
]

ROOT_URLCONF = "demo.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # Templates that exist only for tests, at tests/templates/tests/.
        "DIRS": [BASE_DIR / "tests" / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "mvp.context_processors.mvp_config",
            ],
        },
    },
]

DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}

AUTH_PASSWORD_VALIDATORS = []
LOGIN_URL = "account_login"
LOGIN_REDIRECT_URL = "/"

STATIC_URL = "/static/"
STATIC_ROOT = str(BASE_DIR / "static")
STATICFILES_FINDERS = (
    "django.contrib.staticfiles.finders.FileSystemFinder",
    "django.contrib.staticfiles.finders.AppDirectoriesFinder",
)
STORAGES = {
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}

CRISPY_ALLOWED_TEMPLATE_PACKS = ["daisyui"]
CRISPY_TEMPLATE_PACK = "daisyui"

EASY_ICONS = {
    "default": {
        "renderer": "easy_icons.renderers.ProviderRenderer",
        "config": {"tag": "i"},
        "packs": ["mvp.utils.BS5_ICONS"],
        "icons": {
            "pin": "bi bi-pin-angle",
            "arrow-down-up": "bi bi-arrow-down-up",
            "inbox": "bi bi-inbox",
            "send": "bi bi-send",
            "file": "bi bi-file-earmark",
            "gear": "bi bi-gear",
            "person": "bi bi-person",
            "palette": "bi bi-palette",
            "shield": "bi bi-shield-check",
            "funnel": "bi bi-funnel",
            "x": "bi bi-x-lg",
            "paperclip": "bi bi-paperclip",
            "reply": "bi bi-reply",
            "tag": "bi bi-tag",
            "check": "bi bi-check-lg",
            "people": "bi bi-people",
            "clock": "bi bi-clock",
            "lock": "bi bi-lock",
            "envelope": "bi bi-envelope",
            "download": "bi bi-download",
            "kanban": "bi bi-kanban",
            "file-text": "bi bi-file-earmark-text",
            "key": "bi bi-key",
            "credit-card": "bi bi-credit-card",
            "three-dots": "bi bi-three-dots",
            "flag": "bi bi-flag",
            "journal": "bi bi-journal-text",
            "image-file": "bi bi-file-earmark-image",
            "pdf": "bi bi-file-earmark-pdf",
            "sheet": "bi bi-file-earmark-spreadsheet",
            "cloud": "bi bi-cloud",
            "sliders": "bi bi-sliders",
            "add": "bi bi-plus-circle",
            "arrow-left": "bi bi-arrow-left",
            "search": "bi bi-search",
            "bell": "bi bi-bell",
            "bicycle": "bi bi-bicycle",
            "chart-bar": "bi bi-bar-chart",
            "tasks": "bi bi-list-check",
            "book": "bi bi-book",
            "box-seam": "bi bi-box-seam",
            "briefcase": "bi bi-briefcase",
            "bug": "bi bi-bug",
            "calendar-event": "bi bi-calendar-event",
            "calendar": "bi bi-calendar3",
            "cancel": "bi bi-x-lg",
            "cart": "bi bi-cart-fill",
            "check-circle-fill": "bi bi-check-circle-fill",
            "check2-square": "bi bi-check2-square",
            "chevron_right": "bi bi-chevron-right",
            "code-slash": "bi bi-code-slash",
            "cpu": "bi bi-cpu",
            "database-fill": "bi bi-database-fill",
            "documentation": "bi bi-book",
            "dollar": "bi bi-currency-dollar",
            "email": "bi bi-envelope",
            "exclamation-circle": "bi bi-exclamation-circle",
            "eye": "bi bi-eye",
            "folder": "bi bi-folder",
            "form": "bi bi-journal-text",
            "graph-up": "bi bi-graph-up-arrow",
            "grid": "bi bi-grid-3x3-gap",
            "gears": "bi bi-gear",
            "heart": "bi bi-heart",
            "home": "bi bi-house",
            "home-filled": "bi bi-house-fill",
            "image": "bi bi-image",
            "info-circle": "bi bi-info-circle",
            "input-cursor": "bi bi-input-cursor-text",
            "laptop": "bi bi-laptop",
            "layout-wtf": "bi bi-layout-wtf",
            "layout": "bi bi-layout-text-window-reverse",
            "link": "bi bi-link-45deg",
            "list-ul": "bi bi-list-ul",
            "list": "bi bi-card-list",
            "map": "bi bi-map",
            "newspaper": "bi bi-newspaper",
            "notification": "bi bi-bell-fill",
            "person-circle": "bi bi-person-circle",
            "plus": "bi bi-plus-lg",
            "shield-x": "bi bi-shield-x",
            "shirt": "bi bi-shirt",
            "star": "bi bi-star-fill",
            "sidebar-left": "bi bi-layout-sidebar",
            "sidebar-right": "bi bi-layout-sidebar-reverse",
            "submit": "bi bi-check-lg",
            "support": "bi bi-life-preserver",
            "pencil": "bi bi-pencil",
            "trash": "bi bi-trash",
        },
    },
}

FLEX_MENUS = {
    "renderers": {
        "sidebar": "mvp.renderers.SidebarRenderer",
        "local": "mvp.renderers.LocalNavigationRenderer",
    },
    "log_url_failures": DEBUG,
}

# The Account Center fixture app (US-2, tests/testapp_account/): proves a page
# outside mvp can add a menu entry and a page. Appended here rather than in
# demo/settings.py because it exists only to be exercised by the test suite.
INSTALLED_APPS = [*INSTALLED_APPS, "tests.testapp_account"]

# The mounted-app fixture (FS-014, tests/testapp_mounted/): two pages and a menu
# of its own, mounted through test URLconfs the way a host project would.
INSTALLED_APPS = [*INSTALLED_APPS, "tests.testapp_mounted"]

# The stand-in for a third-party package that sends email (FS-021,
# tests/testapp_email/): proves a project's override of its HTML template gives
# its email the project's look with the package's code unchanged.
INSTALLED_APPS = [*INSTALLED_APPS, "tests.testapp_email"]

# An installed app that adds its own preference group to the user model
# (FS-013, tests/testapp_preferences/): proves the group appears on the
# preferences page and saves with the others with no wiring in django-mvp.
INSTALLED_APPS = [*INSTALLED_APPS, "tests.testapp_preferences"]

# An indexed model for the search's model kind (FS-016, tests/testapp_search/).
INSTALLED_APPS = [*INSTALLED_APPS, "tests.testapp_search"]

# django-mvp layout config the test suite asserts on. Defined here — NOT read
# from demo/settings.py — so visual tweaks to the demo don't ripple into tests.
# See tests/test_components/test_layout_config.py.
MVP_CONFIG = {
    "layout": {
        "navbar": {
            "actions": [
                "mvp.actions.theme-controller",
                "mvp.actions.language-switcher",
            ],
        },
    },
}

# A fast password hasher: every test that creates a user hashes a password, and
# the default hasher is slow on purpose. Nothing here needs a strong hash.
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
