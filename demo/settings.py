"""Demo / development Django settings.

This is the configuration `manage.py runserver` uses to run the demo app. It is
the place to experiment: tweak ``MVP_CONFIG``, swap widgets, try layouts. The
test suite does NOT read this module directly — ``tests/settings.py`` inherits
from it and pins the handful of ``MVP_CONFIG`` values it asserts, so visual
changes here won't break tests.
"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve(strict=True).parent.parent
NPM_BIN_PATH = r"C:\Program Files\nodejs\npm.cmd"
SECRET_KEY = "test-secret-key-for-testing-only"

DEBUG = True

ALLOWED_HOSTS = ["*"]

USE_I18N = True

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
    "demo.account_showcase",
    "demo.library",
    "demo.users",
    "mvp",
    "mvp_layout",
    "daisy_cotton",
    # Page blocks the landing page is built from. Below mvp and daisy_cotton,
    # so a component either of them has keeps its name.
    "daisy_cotton_ext",
    "easy_icons",
    "crispy_forms",
    "mvp_forms",
    "flex_menu",
    "django_cotton",
    "object_preferences",
    "django_filters",
    "django_browser_reload",
    "django_watchfiles",
    "modelsearch",
]


SITE_ID = 1

AUTH_USER_MODEL = "users.User"

# The landing page shows a live page of this site inside a phone frame.
X_FRAME_OPTIONS = "SAMEORIGIN"

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sites.middleware.CurrentSiteMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django_htmx.middleware.HtmxMiddleware",
    "django.middleware.locale.LocaleMiddleware",  # MUST be here
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "mvp.middleware.PreferencesMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django_browser_reload.middleware.BrowserReloadMiddleware",
]

ROOT_URLCONF = "demo.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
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

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": str(BASE_DIR / "db.sqlite3"),  # Use persistent database file
    }
}

AUTH_PASSWORD_VALIDATORS = []

LOGIN_URL = "account_login"
LOGIN_REDIRECT_URL = "/"

STATIC_URL = "/static/"
STATIC_ROOT = str(BASE_DIR / "static")

STATICFILES_FINDERS = (
    "django.contrib.staticfiles.finders.FileSystemFinder",
    "django.contrib.staticfiles.finders.AppDirectoriesFinder",
)

STATICFILES_DIRS = []

STORAGES = {
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}


CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
    },
}

CRISPY_ALLOWED_TEMPLATE_PACKS = ["daisyui"]
CRISPY_TEMPLATE_PACK = "daisyui"

# django-mvp configuration — demonstrates deep-merge overrides of package
# defaults (mvp/config.py). Unset keys keep their package defaults. Experiment
# freely here; tests pin their own values in tests/settings.py.
# The demo serves static files without a manifest, so the missing installable-app
# images (see below) draw nothing instead of failing a page. A deployment generates
# them, and keeps this check on.
SILENCED_SYSTEM_CHECKS = ["mvp.W009"]

MVP_CONFIG = {
    # App images are a deployment step (`manage.py mvp_pwa_icons`), never
    # committed — see docs/installable-app.md. Colour matches the demo's own
    # light theme, since the package has no theme colour of its own to read.
    "pwa": {"theme_color": "#f8f6f2"},
    "theme": {
        # Named here because the package applies a prebuilt DaisyUI theme
        # unless a project says otherwise — a worked example of
        # docs/theming.md, defined in demo/static/css/themes.css.
        "default": "mvp",
        "dark": "mvp-dark",
        # Site pair first so the demo opens in the brand. The next four are
        # the same two palettes with the shell coloured, then a theme with
        # text values and fonts of its own, then three prebuilt themes the demo
        # adds shell colours to, then prebuilt themes left exactly as daisyUI
        # ships them. All in demo/static/css/themes.css.
        "choices": [
            "mvp",
            "mvp-dark",
            "mvp-ink",
            "mvp-steel",
            "mvp-dark-deep",
            "amber",
            "nord",
            "retro",
            "business",
            "light",
            "dark",
            "cupcake",
            "corporate",
            "dracula",
            "synthwave",
        ],
    },
    "search": {"kinds": ["products", "articles", "components"]},
    "layout": {
        "navbar": {
            "end": ["mvp.actions.search"],
            "actions": [
                "mvp.actions.theme-cycle",
                "mvp.actions.language-switcher-modal",
            ],
        },
        "sidebar": {
            "title": "DjangoMVP",
            "resizable": True,
        },
        "secondary_sidebar": {
            "resizable": True,
        },
    },
}

EASY_ICONS = {
    "default": {
        "renderer": "easy_icons.renderers.ProviderRenderer",
        "config": {"tag": "i"},
        "packs": [
            "mvp.utils.BS5_ICONS",
        ],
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

INTERNAL_IPS = ["127.0.0.1"]
