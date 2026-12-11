"""App config for an installed app that names a Tailwind stylesheet."""

from django.apps import AppConfig


class TailwindMissingConfig(AppConfig):
    name = "tests.testapp_tailwind_missing"
    label = "testapp_tailwind_missing"
    verbose_name = "Tailwind Fixture (missing)"
    tailwind_css = "tailwind/absent.css"
