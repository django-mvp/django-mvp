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
            check_daisy_cotton_app,
            check_email_brand,
            check_layout,
            check_object_preferences_app,
            check_page_title_layout,
            check_preferences_middleware,
            check_theme_choices,
        )
        from .mounted import check_mounted_apps
        from .search.checks import check_search

        checks.register(check_mounted_apps, checks.Tags.urls)
        checks.register(check_daisy_cotton_app)
        checks.register(check_page_title_layout)
        checks.register(check_layout)
        checks.register(check_theme_choices)
        checks.register(check_email_brand)
        checks.register(check_search, checks.Tags.urls)
        checks.register(check_object_preferences_app)
        checks.register(check_preferences_middleware)
