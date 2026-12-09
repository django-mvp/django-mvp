"""App config for a stand-in installed app that adds its own preferences (FS-013)."""

from django.apps import AppConfig


class TestAppPreferencesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "tests.testapp_preferences"
    label = "testapp_preferences"
    verbose_name = "Test App Preferences Fixture"
