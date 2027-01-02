"""System checks for a project's apps, middleware, layout, themes and email."""

import difflib
from collections.abc import Mapping, Sequence
from typing import Any

from django.apps import apps
from django.conf import settings
from django.contrib.staticfiles import finders
from django.core import checks
from django.core.checks import CheckMessage
from django.urls import URLPattern, URLResolver, get_resolver
from django.utils.functional import Promise
from django.utils.module_loading import import_string
from mvp_layout.templatetags.mvp_layout import LayoutOptionError, Sidebar
from mvp_layout.view import LayoutView, LayoutViewError

from .config import get_config
from .email.brand import EmailBrand
from .pwa import IMAGE_DIRECTORY, IMAGES

HINT = 'List "daisy_cotton" in INSTALLED_APPS directly below "mvp".'

AUTHENTICATION_MIDDLEWARE = "django.contrib.auth.middleware.AuthenticationMiddleware"
PREFERENCES_MIDDLEWARE = "mvp.middleware.PreferencesMiddleware"
LOGIN_REQUIRED_MIDDLEWARE = "django.contrib.auth.middleware.LoginRequiredMiddleware"

#: The apps a project lists besides ``mvp``, daisy_cotton and object_preferences,
#: each with the line that installs it.
REQUIRED_APPS = {
    "django_cotton": 'List "django_cotton" in INSTALLED_APPS.',
    "easy_icons": 'List "easy_icons" in INSTALLED_APPS.',
    "flex_menu": 'List "flex_menu" in INSTALLED_APPS.',
    "mvp_layout": 'List "mvp_layout" in INSTALLED_APPS directly below "daisy_cotton".',
}

#: The apps only the form pages need: a project with none can leave them out.
FORM_APPS = {
    "crispy_forms": 'List "crispy_forms" in INSTALLED_APPS.',
    "mvp_forms": 'List "mvp_forms" in INSTALLED_APPS.',
}

#: The context processors every page's template engine needs, each with why.
REQUIRED_CONTEXT_PROCESSORS = {
    "mvp.context_processors.mvp_config": "every MVP_CONFIG option is ignored",
    "django.template.context_processors.request": (
        "the components that read the request, such as the language control and the "
        "sign-in button, are drawn without it"
    ),
}


def daisy_cotton_app_messages(app_names: Sequence[str]) -> list[CheckMessage]:
    """Judge where ``daisy_cotton`` sits among the installed apps.

    Args:
        app_names: The names of the installed apps, in the order they are listed.

    Returns:
        An error when ``daisy_cotton`` is missing, a warning when it is listed
        before ``mvp``, and nothing otherwise.
    """
    if "daisy_cotton" not in app_names:
        return [
            checks.Error(
                'The app "daisy_cotton" is not in INSTALLED_APPS.',
                hint=HINT,
                id="mvp.E002",
            )
        ]
    if "mvp" in app_names and app_names.index("daisy_cotton") < app_names.index("mvp"):
        return [
            checks.Warning(
                'The app "daisy_cotton" is listed above "mvp" in INSTALLED_APPS.',
                hint=HINT,
                id="mvp.W001",
            )
        ]
    return []


def check_daisy_cotton_app(app_configs: Any, **kwargs: Any) -> list[CheckMessage]:
    """Tell the project when ``daisy_cotton`` is missing or listed above ``mvp``.

    Args:
        app_configs: The app configs Django asks the check about. Unused.
        **kwargs: Anything else Django passes a check. Unused.

    Returns:
        The messages from :func:`daisy_cotton_app_messages` for the installed apps.
    """
    return daisy_cotton_app_messages([config.name for config in apps.get_app_configs()])


def layout_messages(layout: dict[str, Any]) -> list[CheckMessage]:
    """Judge the layout code and both sidebars' options.

    An empty code passes: the layout package then draws its own default.

    The package that draws the layout decides what it accepts, so each value is
    read with the package's own parser and choices.

    Args:
        layout: The value of ``MVP_CONFIG["layout"]``.

    Returns:
        An ``mvp.E010`` error when the layout code is refused, and an
        ``mvp.E011`` error for each ``behavior``, ``breakpoint`` or ``collapse``
        of either sidebar that is outside the package's choices. Nothing when all
        are accepted.
    """
    messages: list[CheckMessage] = []
    if not isinstance(layout, Mapping):
        return messages
    view = layout.get("view")
    if view and isinstance(view, str):
        try:
            LayoutView.parse(view)
        except LayoutViewError as error:
            messages.append(
                checks.Error(
                    f'MVP_CONFIG["layout"]["view"] is not a layout code. {error}',
                    hint='Fix MVP_CONFIG["layout"]["view"].',
                    id="mvp.E010",
                )
            )
    options = {
        "behavior": Sidebar.BEHAVIORS,
        "breakpoint": Sidebar.BREAKPOINTS,
        "collapse": Sidebar.COLLAPSES,
    }
    for section in ("sidebar", "secondary_sidebar"):
        values = layout.get(section, {})
        if not isinstance(values, Mapping):
            continue
        for option, choices in options.items():
            try:
                Sidebar.choose(option, values.get(option), choices, "")
            except LayoutOptionError as error:
                messages.append(
                    checks.Error(
                        f'MVP_CONFIG["layout"]["{section}"]["{option}"]: {error}',
                        hint=f'Fix MVP_CONFIG["layout"]["{section}"]["{option}"].',
                        id="mvp.E011",
                    )
                )
    return messages


def check_layout(app_configs: Any, **kwargs: Any) -> list[CheckMessage]:
    """Tell the project when the layout code or a sidebar option is refused.

    Args:
        app_configs: The app configs Django asks the check about. Unused.
        **kwargs: Anything else Django passes a check. Unused.

    Returns:
        The messages from :func:`layout_messages` for the merged setting.
    """
    return layout_messages(get_config()["layout"])  # type: ignore[arg-type]


def theme_choices_messages(choices: Sequence[Any]) -> list[CheckMessage]:
    """Judge each entry of ``MVP_CONFIG["theme"]["choices"]``.

    An entry is a theme name, or a ``(name, label)`` pair as Django's own
    ``choices`` take. Theme names are not validated, so nothing else is read.

    Args:
        choices: The value of ``MVP_CONFIG["theme"]["choices"]``.

    Returns:
        An ``mvp.E012`` error for each entry that is neither a string nor a
        sequence of two items. Nothing when every entry is one or the other.
    """
    if isinstance(choices, str):
        return []
    return [
        checks.Error(
            f'MVP_CONFIG["theme"]["choices"] has {entry!r}, which is neither a '
            "theme name nor a (name, label) pair.",
            hint='Write each entry as "name" or ("name", "Label").',
            id="mvp.E012",
        )
        for entry in choices
        if not isinstance(entry, str)
        and not (isinstance(entry, Sequence) and len(entry) == 2)
    ]


def check_theme_choices(app_configs: Any, **kwargs: Any) -> list[CheckMessage]:
    """Tell the project when a theme choice is not a name or a (name, label) pair.

    Args:
        app_configs: The app configs Django asks the check about. Unused.
        **kwargs: Anything else Django passes a check. Unused.

    Returns:
        The messages from :func:`theme_choices_messages` for the merged setting.
    """
    theme = get_config()["theme"]
    choices = None
    if isinstance(theme, Mapping):
        choices = theme.get("choices")
    return theme_choices_messages(choices if isinstance(choices, Sequence) else [])


def check_email_brand(app_configs: Any, **kwargs: Any) -> list[CheckMessage]:
    """Tell the project which theme colours and logos its email cannot use.

    Nothing here stops an email rendering: each problem is a warning, and the
    email takes the package's colour or logo in its place.

    Args:
        app_configs: The app configs Django asks the check about. Unused.
        **kwargs: Anything else Django passes a check. Unused.

    Returns:
        One warning for each problem in :meth:`EmailBrand.problems`, or a single
        warning when the brand cannot be read at all, as when a static file
        manifest does not exist yet.
    """
    if not isinstance(get_config()["theme"], Mapping):
        return []
    try:
        problems = EmailBrand.problems()
    except ValueError as error:
        return [
            checks.Warning(f"The email brand could not be read: {error}", id="mvp.W005")
        ]
    return [
        checks.Warning(problem.message, hint=problem.hint, id=problem.id)
        for problem in problems
    ]


def object_preferences_app_messages(app_names: Sequence[str]) -> list[CheckMessage]:
    """Judge whether ``object_preferences`` is among the installed apps.

    Args:
        app_names: The names of the installed apps.

    Returns:
        An error when ``object_preferences`` is missing, and nothing otherwise.
    """
    if "object_preferences" in app_names:
        return []
    return [
        checks.Error(
            'The app "object_preferences" is not in INSTALLED_APPS.',
            hint=(
                'List "object_preferences" in INSTALLED_APPS, and add '
                "mvp.models.PreferencesMixin to your user model."
            ),
            id="mvp.E004",
        )
    ]


def check_object_preferences_app(app_configs: Any, **kwargs: Any) -> list[CheckMessage]:
    """Tell the project when ``object_preferences`` is not installed.

    Args:
        app_configs: The app configs Django asks the check about. Unused.
        **kwargs: Anything else Django passes a check. Unused.

    Returns:
        The messages from :func:`object_preferences_app_messages` for the installed apps.
    """
    return object_preferences_app_messages(
        [config.name for config in apps.get_app_configs()]
    )


def preferences_middleware_messages(middleware: Sequence[str]) -> list[CheckMessage]:
    """Judge where the preferences middleware sits in ``MIDDLEWARE``.

    Args:
        middleware: The dotted paths in ``MIDDLEWARE``, in order.

    Returns:
        A warning when the preferences middleware is missing or listed before
        the authentication middleware, and nothing otherwise.
    """
    if PREFERENCES_MIDDLEWARE in middleware and (
        AUTHENTICATION_MIDDLEWARE not in middleware
        or middleware.index(PREFERENCES_MIDDLEWARE)
        > middleware.index(AUTHENTICATION_MIDDLEWARE)
    ):
        return []
    return [
        checks.Warning(
            f'"{PREFERENCES_MIDDLEWARE}" is missing from MIDDLEWARE, or listed before the authentication middleware.',
            hint=f'List "{PREFERENCES_MIDDLEWARE}" in MIDDLEWARE below "{AUTHENTICATION_MIDDLEWARE}".',
            id="mvp.W006",
        )
    ]


def check_preferences_middleware(app_configs: Any, **kwargs: Any) -> list[CheckMessage]:
    """Tell the project when the preferences middleware is missing or misplaced.

    Args:
        app_configs: The app configs Django asks the check about. Unused.
        **kwargs: Anything else Django passes a check. Unused.

    Returns:
        The messages from :func:`preferences_middleware_messages` for ``MIDDLEWARE``.
    """
    return preferences_middleware_messages(list(settings.MIDDLEWARE))


def required_apps_messages(app_names: Sequence[str]) -> list[CheckMessage]:
    """Judge whether each app a project must install is installed.

    Args:
        app_names: The names of the installed apps.

    Returns:
        An ``mvp.E014`` error for each app in :data:`REQUIRED_APPS` that is not
        installed, and an ``mvp.W011`` warning for each app in :data:`FORM_APPS`
        that is not, each with the line to add. Nothing when all are installed.
    """
    return [
        *(
            checks.Error(
                f'The app "{name}" is not in INSTALLED_APPS.',
                hint=hint,
                id="mvp.E014",
            )
            for name, hint in REQUIRED_APPS.items()
            if name not in app_names
        ),
        *(
            checks.Warning(
                f'The app "{name}" is not in INSTALLED_APPS, so the list, create, '
                "update, delete and form pages fail when they draw a form.",
                hint=hint,
                id="mvp.W011",
            )
            for name, hint in FORM_APPS.items()
            if name not in app_names
        ),
    ]


def check_required_apps(app_configs: Any, **kwargs: Any) -> list[CheckMessage]:
    """Tell the project which of the apps django-mvp needs are not installed.

    Args:
        app_configs: The app configs Django asks the check about. Unused.
        **kwargs: Anything else Django passes a check. Unused.

    Returns:
        The messages from :func:`required_apps_messages` for the installed apps.
    """
    return required_apps_messages([config.name for config in apps.get_app_configs()])


def context_processor_messages(
    engines: Sequence[Mapping[str, Any]],
) -> list[CheckMessage]:
    """Judge the context processors of each Django template engine.

    Args:
        engines: The ``TEMPLATES`` setting.

    Returns:
        An ``mvp.E015`` error for each context processor in
        :data:`REQUIRED_CONTEXT_PROCESSORS` that a Django template engine does
        not list, saying what stops working without it.
    """
    messages: list[CheckMessage] = []
    for engine in engines:
        if engine.get("BACKEND") != "django.template.backends.django.DjangoTemplates":
            continue
        listed = engine.get("OPTIONS", {}).get("context_processors", [])
        messages.extend(
            checks.Error(
                f'"{processor}" is missing from the context_processors of the '
                f"Django template engine, so {effect}.",
                hint=(
                    f'Add "{processor}" to TEMPLATES[...]["OPTIONS"]'
                    '["context_processors"].'
                ),
                id="mvp.E015",
            )
            for processor, effect in REQUIRED_CONTEXT_PROCESSORS.items()
            if processor not in listed
        )
    return messages


def check_context_processors(app_configs: Any, **kwargs: Any) -> list[CheckMessage]:
    """Tell the project when a context processor the shell needs is missing.

    Args:
        app_configs: The app configs Django asks the check about. Unused.
        **kwargs: Anything else Django passes a check. Unused.

    Returns:
        The messages from :func:`context_processor_messages` for ``TEMPLATES``.
    """
    return context_processor_messages(settings.TEMPLATES)


def icons_menus_form_messages(
    icons: Any, menus: Any, pack: Any, allowed: Any
) -> list[CheckMessage]:
    """Judge the icon, menu and form settings every page reads.

    Args:
        icons: The value of ``EASY_ICONS``, or ``None`` when unset.
        menus: The value of ``FLEX_MENUS``, or ``None`` when unset.
        pack: The value of ``CRISPY_TEMPLATE_PACK``, or ``None`` when unset.
        allowed: The value of ``CRISPY_ALLOWED_TEMPLATE_PACKS``, or ``None``.

    Returns:
        An ``mvp.E016`` error when ``EASY_ICONS`` has no ``"default"`` entry, an
        ``mvp.E017`` error when ``FLEX_MENUS`` registers no ``"sidebar"`` renderer
        and an ``mvp.W012`` warning when the crispy template pack is not
        ``"daisyui"`` or is not allowed, which only the form pages need. Each
        hint is the line to add.
    """
    messages: list[CheckMessage] = []
    if not isinstance(icons, Mapping) or "default" not in icons:
        messages.append(
            checks.Error(
                'EASY_ICONS has no "default" entry, so the first icon on a page '
                "raises.",
                hint=(
                    'Set EASY_ICONS = {"default": {"renderer": '
                    '"easy_icons.renderers.ProviderRenderer", "config": '
                    '{"tag": "i"}, "packs": ["mvp.utils.BS5_ICONS"]}}.'
                ),
                id="mvp.E016",
            )
        )
    renderers = menus.get("renderers") if isinstance(menus, Mapping) else None
    if not isinstance(renderers, Mapping) or "sidebar" not in renderers:
        messages.append(
            checks.Error(
                'FLEX_MENUS["renderers"] has no "sidebar" renderer, so every page '
                "raises when it draws the sidebar.",
                hint=(
                    'Set FLEX_MENUS = {"renderers": {"sidebar": '
                    '"mvp.renderers.SidebarRenderer"}}.'
                ),
                id="mvp.E017",
            )
        )
    if pack != "daisyui":
        messages.append(
            checks.Warning(
                f'CRISPY_TEMPLATE_PACK is {pack!r}, not "daisyui", so the list, '
                "create, update, delete and form pages cannot draw a form.",
                hint='Set CRISPY_TEMPLATE_PACK = "daisyui".',
                id="mvp.W012",
            )
        )
    if (
        not isinstance(allowed, list | tuple | set | frozenset)
        or "daisyui" not in allowed
    ):
        messages.append(
            checks.Warning(
                'CRISPY_ALLOWED_TEMPLATE_PACKS does not allow "daisyui", so the '
                "list, create, update, delete and form pages raise when they draw "
                "a form.",
                hint='Set CRISPY_ALLOWED_TEMPLATE_PACKS = ["daisyui"].',
                id="mvp.W012",
            )
        )
    return messages


def check_icons_menus_form(app_configs: Any, **kwargs: Any) -> list[CheckMessage]:
    """Tell the project when the icon, menu or form settings are missing.

    Args:
        app_configs: The app configs Django asks the check about. Unused.
        **kwargs: Anything else Django passes a check. Unused.

    Returns:
        The messages from :func:`icons_menus_form_messages` for the settings.
    """
    return icons_menus_form_messages(
        getattr(settings, "EASY_ICONS", None),
        getattr(settings, "FLEX_MENUS", None),
        getattr(settings, "CRISPY_TEMPLATE_PACK", None),
        getattr(settings, "CRISPY_ALLOWED_TEMPLATE_PACKS", None),
    )


TEXT = (str, Promise)
OPTIONAL_TEXT = (str, Promise, type(None))
LIST = (list, tuple)

#: The keys of ``MVP_CONFIG`` and what each holds: a dict names a section's keys,
#: a pair is the types a value may have and how to say so.
CONFIG_SHAPE: dict[str, Any] = {
    "view_names": dict.fromkeys(
        ("list", "detail", "create", "update", "delete"), (str, "a string")
    ),
    "brand": {
        "avatar_resolver": (str, "a dotted path"),
        "logo_resolver": (str, "a dotted path"),
        "icon_resolver": (str, "a dotted path"),
    },
    "theme": {
        "default": (str, "a theme name"),
        "dark": (str, "a theme name"),
        "choices": (LIST, "a list"),
    },
    "layout": {
        "view": (str, "a layout code"),
        "sidebar": {
            "behavior": (str, "a string"),
            "width": (str, "a CSS length"),
            "resizable": (bool, "true or false"),
            "breakpoint": (str, "a string"),
            "collapse": (str, "a string"),
            "title": (OPTIONAL_TEXT, "text or None"),
            "boost": (bool, "true or false"),
        },
        "secondary_sidebar": {
            "breakpoint": (str, "a string"),
            "behavior": (str, "a string"),
            "collapse": (str, "a string"),
            "width": (str, "a CSS length"),
            "resizable": (bool, "true or false"),
            "label": (TEXT, "text"),
        },
        "navbar": {
            "end": (LIST, "a list"),
            "actions": (LIST, "a list"),
            "mobile": {"sidebar_toggle": (bool, "true or false")},
            "class": (str, "a string"),
        },
    },
    "search": {"kinds": (LIST, "a list")},
    "icon_stylesheet": (OPTIONAL_TEXT, "a URL, a path or None"),
    "site_name": (OPTIONAL_TEXT, "text or None"),
    "short_name": (OPTIONAL_TEXT, "text or None"),
    "pwa": ((bool, Mapping), "a dict, or False"),
    "seo": ((bool, Mapping), "a dict, True or False"),
    "site_settings": (OPTIONAL_TEXT, "a model label or None"),
}

#: Keys the package no longer reads. Loading the setting already warns of each,
#: so the shape check lets them pass.
REMOVED_KEYS = {
    ("page_title",),
    ("layout", "sidebar", "footer"),
    ("layout", "navbar", "desktop"),
    ("layout", "navbar", "mobile", "end"),
}

#: The lists whose entries are the names of Cotton components or search kinds.
NAME_LISTS = {
    ("layout", "navbar", "end"),
    ("layout", "navbar", "actions"),
    ("search", "kinds"),
}


def config_shape_messages(
    config: Any,
    shape: Mapping[str, Any] = CONFIG_SHAPE,
    path: tuple[str, ...] = (),
) -> list[CheckMessage]:
    """Judge the shape of a project's ``MVP_CONFIG``, section by section.

    Args:
        config: The project's own ``MVP_CONFIG`` setting, or one of its sections.
        shape: What the section may hold.
        path: The keys that lead to the section, for the messages.

    Returns:
        An ``mvp.E019`` error for each value of the wrong type, naming its exact
        path, and an ``mvp.W008`` warning for each key the package does not read,
        with the closest known key when one is near.
    """
    messages: list[CheckMessage] = []
    for key, value in config.items():
        where = (*path, key)
        label = "MVP_CONFIG" + "".join(f"[{part!r}]" for part in where)
        if where in REMOVED_KEYS:
            continue
        if key not in shape:
            near = difflib.get_close_matches(str(key), shape, n=1)
            parent = "MVP_CONFIG" + "".join(f"[{part!r}]" for part in path)
            messages.append(
                checks.Warning(
                    f"{label} is not a setting django-mvp reads, so it is ignored."
                    + (f' Did you mean "{near[0]}"?' if near else ""),
                    hint=f"The keys of {parent} are: {', '.join(sorted(shape))}.",
                    id="mvp.W008",
                )
            )
            continue
        expected = shape[key]
        if isinstance(expected, dict):
            if isinstance(value, Mapping):
                messages.extend(config_shape_messages(value, expected, where))
            else:
                messages.append(
                    checks.Error(
                        f"{label} must be a dict, not {type(value).__name__}.",
                        hint=f"Write {label} = {{...}} with the keys it takes.",
                        id="mvp.E019",
                    )
                )
            continue
        types, described = expected
        if not isinstance(value, types):
            messages.append(
                checks.Error(
                    f"{label} must be {described}, not {type(value).__name__}.",
                    hint=f"Fix {label}.",
                    id="mvp.E019",
                )
            )
        elif where in NAME_LISTS:
            messages.extend(
                checks.Error(
                    f"{label} holds {entry!r}, which is not a name.",
                    hint=f"Write each entry of {label} as a string.",
                    id="mvp.E019",
                )
                for entry in value
                if not isinstance(entry, str)
            )
    return messages


def check_config_shape(app_configs: Any, **kwargs: Any) -> list[CheckMessage]:
    """Tell the project when a ``MVP_CONFIG`` key is misspelled or misshapen.

    Args:
        app_configs: The app configs Django asks the check about. Unused.
        **kwargs: Anything else Django passes a check. Unused.

    Returns:
        The messages from :func:`config_shape_messages` for the project's own
        ``MVP_CONFIG``, or one error when the setting is not a dict.
    """
    config = getattr(settings, "MVP_CONFIG", {})
    if not isinstance(config, Mapping):
        return [
            checks.Error(
                f"MVP_CONFIG must be a dict, not {type(config).__name__}.",
                hint="Write MVP_CONFIG = {...} with the keys it takes.",
                id="mvp.E019",
            )
        ]
    return config_shape_messages(config)


def resolver_messages(brand: Any) -> list[CheckMessage]:
    """Judge that each brand resolver is a callable the project can import.

    Args:
        brand: The value of ``MVP_CONFIG["brand"]``.

    Returns:
        An ``mvp.E020`` error for each resolver whose dotted path does not import
        or names something that cannot be called.
    """
    if not isinstance(brand, Mapping):
        return []
    messages: list[CheckMessage] = []
    for name in ("avatar_resolver", "logo_resolver", "icon_resolver"):
        path = brand.get(name)
        if not isinstance(path, str):
            continue
        problem: str | None
        try:
            resolver = import_string(path)
        except ImportError as error:
            problem = f"cannot be imported: {error}"
        else:
            problem = None if callable(resolver) else "is not callable"
        if problem:
            messages.append(
                checks.Error(
                    f'MVP_CONFIG["brand"]["{name}"] is "{path}", which {problem}.',
                    hint=f'Point MVP_CONFIG["brand"]["{name}"] at a function.',
                    id="mvp.E020",
                )
            )
    return messages


def check_brand_resolvers(app_configs: Any, **kwargs: Any) -> list[CheckMessage]:
    """Tell the project when a brand resolver cannot be imported or called.

    Args:
        app_configs: The app configs Django asks the check about. Unused.
        **kwargs: Anything else Django passes a check. Unused.

    Returns:
        The messages from :func:`resolver_messages` for the merged setting.
    """
    return resolver_messages(get_config()["brand"])


def navbar_widget_messages(navbar: Any, exists: Any) -> list[CheckMessage]:
    """Judge that each navbar widget names a Cotton component.

    Args:
        navbar: The value of ``MVP_CONFIG["layout"]["navbar"]``.
        exists: A function taking a template name and returning whether a
            template of that name can be found.

    Returns:
        An ``mvp.E021`` error for each name in ``end`` or ``actions`` that no
        installed app has a component for.
    """
    if not isinstance(navbar, Mapping):
        return []
    messages: list[CheckMessage] = []
    for section in ("end", "actions"):
        names = navbar.get(section)
        if not isinstance(names, LIST):
            continue
        for name in names:
            if not isinstance(name, str):
                continue
            stem = "cotton/" + name.replace(".", "/").replace("-", "_")
            if not (exists(stem + ".html") or exists(stem + "/index.html")):
                messages.append(
                    checks.Error(
                        f'MVP_CONFIG["layout"]["navbar"]["{section}"] names '
                        f'"{name}", but no installed app has a component of that '
                        "name.",
                        hint=(
                            "Name a Cotton component such as "
                            '"mvp.actions.theme-cycle", or check the spelling.'
                        ),
                        id="mvp.E021",
                    )
                )
    return messages


def check_navbar_widgets(app_configs: Any, **kwargs: Any) -> list[CheckMessage]:
    """Tell the project when a navbar widget names no component.

    Args:
        app_configs: The app configs Django asks the check about. Unused.
        **kwargs: Anything else Django passes a check. Unused.

    Returns:
        The messages from :func:`navbar_widget_messages` for the merged setting.
    """
    from django.template import TemplateDoesNotExist
    from django.template.loader import get_template

    def exists(name: str) -> bool:
        """Return whether a template of this name can be loaded."""
        try:
            get_template(name)
        except TemplateDoesNotExist:
            return False
        return True

    layout = get_config()["layout"]
    navbar = layout.get("navbar") if isinstance(layout, Mapping) else None
    return navbar_widget_messages(navbar, exists)


def pwa_messages(pwa: Any, find: Any = finders.find) -> list[CheckMessage]:
    """Judge the installable app's setting and images.

    Args:
        pwa: The value of ``MVP_CONFIG["pwa"]``.
        find: A function taking a static file path and returning where it is, or
            nothing when it is not found.

    Returns:
        Nothing when ``pwa`` is falsey. An ``mvp.E022`` error when it is not a dict
        with a ``theme_color`` string, and an ``mvp.W009`` warning when any of the
        four images is not found.
    """
    if not pwa:
        return []
    color = pwa.get("theme_color") if isinstance(pwa, Mapping) else None
    if not isinstance(color, str) or not color:
        return [
            checks.Error(
                'MVP_CONFIG["pwa"] must be a dict with a "theme_color" string, '
                f"not {pwa!r}.",
                hint='Set MVP_CONFIG["pwa"] = {"theme_color": "#ffffff"}.',
                id="mvp.E022",
            )
        ]
    missing = [name for name in IMAGES.values() if not find(IMAGE_DIRECTORY + name)]
    if not missing:
        return []
    return [
        checks.Warning(
            f"The installable app's images are not in static files: "
            f"{', '.join(IMAGE_DIRECTORY + name for name in missing)}.",
            hint=(
                "Run python manage.py mvp_pwa_icons before collectstatic, or add "
                "the images to a static files directory."
            ),
            id="mvp.W009",
        )
    ]


def check_pwa(app_configs: Any, **kwargs: Any) -> list[CheckMessage]:
    """Tell the project when the installable app is set up wrongly.

    Args:
        app_configs: The app configs Django asks the check about. Unused.
        **kwargs: Anything else Django passes a check. Unused.

    Returns:
        The messages from :func:`pwa_messages` for the merged setting.
    """
    return pwa_messages(get_config()["pwa"])


def unguarded_view_messages(resolver: URLResolver) -> list[CheckMessage]:
    """Warn of each create, update or delete view that anyone can reach.

    A view is left alone when it has an access mixin, when its dispatch method or
    the route's callback is wrapped by a decorator (``login_required``,
    ``permission_required`` or ``login_not_required``, which the check cannot tell
    apart and takes as deliberate), or when a mounted app whose ``check`` is not
    the default of letting everyone in guards it. None is reported when
    ``LoginRequiredMiddleware`` is installed.

    Args:
        resolver: The URL resolver to walk.

    Returns:
        An ``mvp.W010`` warning for each route to such a view.
    """
    from django.contrib.auth.mixins import AccessMixin

    from .mounted import MountedAppResolver
    from .views import MVPCreateView, MVPDeleteView, MVPUpdateView

    if LOGIN_REQUIRED_MIDDLEWARE in settings.MIDDLEWARE:
        return []
    editing = (MVPCreateView, MVPUpdateView, MVPDeleteView)

    def walk(current: URLResolver, prefix: str) -> list[CheckMessage]:
        """Collect the warnings under one resolver."""
        found: list[CheckMessage] = []
        for pattern in current.url_patterns:
            route = prefix + str(pattern.pattern)
            if isinstance(pattern, URLResolver):
                guarded = (
                    isinstance(pattern, MountedAppResolver)
                    and pattern.app.check is not True
                )
                if not guarded:
                    found.extend(walk(pattern, route))
                continue
            if not isinstance(pattern, URLPattern):
                continue
            view = getattr(pattern.callback, "view_class", None)
            wrapped = hasattr(pattern.callback, "__wrapped__") or hasattr(
                getattr(view, "dispatch", None), "__wrapped__"
            )
            if (
                view is not None
                and issubclass(view, editing)
                and not issubclass(view, AccessMixin)
                and not wrapped
            ):
                found.append(
                    checks.Warning(
                        f'The route "{route}" serves {view.__module__}.'
                        f"{view.__qualname__}, which anyone can reach, signed in "
                        "or not.",
                        hint=(
                            "Add LoginRequiredMixin or PermissionRequiredMixin to "
                            "the view, or add "
                            f'"{LOGIN_REQUIRED_MIDDLEWARE}" to MIDDLEWARE. A '
                            "view meant to be public takes "
                            '@method_decorator(login_not_required, name="dispatch").'
                        ),
                        id="mvp.W010",
                    )
                )
        return found

    return walk(resolver, "")


def check_unguarded_views(app_configs: Any, **kwargs: Any) -> list[CheckMessage]:
    """Tell the project when a create, update or delete page is open to anyone.

    Args:
        app_configs: The app configs Django asks the check about. Unused.
        **kwargs: Anything else Django passes a check. Unused.

    Returns:
        The messages from :func:`unguarded_view_messages` for the root URLconf.
    """
    return unguarded_view_messages(get_resolver())


def seo_messages(seo: Any, installed: bool) -> list[CheckMessage]:
    """Report ``MVP_CONFIG["seo"]`` turned on without ``django.contrib.sitemaps``.

    Args:
        seo: The value of ``MVP_CONFIG["seo"]``.
        installed: Whether ``django.contrib.sitemaps`` is installed.

    Returns:
        An ``mvp.E023`` error when the setting is on and the app is not
        installed, since ``sitemap.xml`` draws from that app's template.
        Nothing otherwise.
    """
    if not seo or installed:
        return []
    return [
        checks.Error(
            'MVP_CONFIG["seo"] is on, but the app "django.contrib.sitemaps" is '
            "not in INSTALLED_APPS, so sitemap.xml fails when it is requested.",
            hint='Add "django.contrib.sitemaps" to INSTALLED_APPS.',
            id="mvp.E023",
        )
    ]


def check_seo(app_configs: Any, **kwargs: Any) -> list[CheckMessage]:
    """Check that ``sitemap.xml`` can be drawn when ``MVP_CONFIG["seo"]`` is on.

    Args:
        app_configs: The app configs Django asks the check about. Unused.
        **kwargs: Anything else Django passes a check. Unused.

    Returns:
        The messages from :func:`seo_messages` for the merged setting.
    """
    return seo_messages(
        get_config()["seo"], apps.is_installed("django.contrib.sitemaps")
    )


def site_settings_messages(label: Any) -> list[CheckMessage]:
    """Report ``MVP_CONFIG["site_settings"]`` naming something it cannot use.

    Args:
        label: The value of ``MVP_CONFIG["site_settings"]``.

    Returns:
        An ``mvp.E024`` error when ``django.contrib.sites`` is not installed or
        the label names no subclass of ``mvp.site_settings.SiteSettings``.
        Nothing when the setting is unset or names such a model.
    """
    from .site_settings import SiteSettings

    if not label or not isinstance(label, str):
        return []
    hint = (
        'Set MVP_CONFIG["site_settings"] to "app_label.ModelName" of a subclass '
        'of mvp.site_settings.SiteSettings, and add "django.contrib.sites" to '
        "INSTALLED_APPS."
    )
    if not apps.is_installed("django.contrib.sites"):
        return [
            checks.Error(
                'MVP_CONFIG["site_settings"] is set, but "django.contrib.sites" '
                "is not in INSTALLED_APPS.",
                hint=hint,
                id="mvp.E024",
            )
        ]
    try:
        model = apps.get_model(label)
    except (LookupError, ValueError):
        model = None
    if model is None or not issubclass(model, SiteSettings):
        return [
            checks.Error(
                f'MVP_CONFIG["site_settings"] is {label!r}, which is not a '
                "model that subclasses mvp.site_settings.SiteSettings.",
                hint=hint,
                id="mvp.E024",
            )
        ]
    return []


def check_site_settings(app_configs: Any, **kwargs: Any) -> list[CheckMessage]:
    """Check the model ``MVP_CONFIG["site_settings"]`` names.

    Args:
        app_configs: The app configs Django asks the check about. Unused.
        **kwargs: Anything else Django passes a check. Unused.

    Returns:
        The messages from :func:`site_settings_messages` for the merged setting.
    """
    return site_settings_messages(get_config()["site_settings"])
