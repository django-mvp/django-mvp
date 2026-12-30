"""App config for the models the package's tests build on."""

from django.apps import AppConfig


class TestAppModelsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "tests.testapp_models"
    label = "testapp_models"
    verbose_name = "Test App Models"
