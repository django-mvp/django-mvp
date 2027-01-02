"""Django app configuration for the mvp package."""

from django.apps import AppConfig
from django.core import checks


class MvpConfig(AppConfig):
    """Django app configuration for Django MVP."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "mvp"
    verbose_name = "Django MVP"
    tailwind_css = "tailwind/index.css"

    def ready(self):
        """Register the system checks."""
        from .checks import (
            check_brand_resolvers,
            check_config_shape,
            check_context_processors,
            check_daisy_cotton_app,
            check_email_brand,
            check_icons_menus_form,
            check_layout,
            check_navbar_widgets,
            check_object_preferences_app,
            check_preferences_middleware,
            check_pwa,
            check_required_apps,
            check_site_settings,
            check_seo,
            check_theme_choices,
            check_unguarded_views,
        )
        from .mounted import check_mounted_apps
        from .search.checks import check_search

        checks.register(check_mounted_apps, checks.Tags.urls)
        checks.register(check_daisy_cotton_app)
        checks.register(check_layout)
        checks.register(check_theme_choices)
        checks.register(check_email_brand)
        checks.register(check_search, checks.Tags.urls)
        checks.register(check_object_preferences_app)
        checks.register(check_preferences_middleware)
        checks.register(check_required_apps)
        checks.register(check_context_processors)
        checks.register(check_icons_menus_form)
        checks.register(check_config_shape)
        checks.register(check_brand_resolvers)
        checks.register(check_navbar_widgets)
        checks.register(check_pwa)
        checks.register(check_site_settings)
        checks.register(check_seo)
        checks.register(check_unguarded_views, checks.Tags.urls)
