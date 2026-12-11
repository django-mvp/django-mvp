"""App config for an installed app that names a Tailwind stylesheet."""

from django.apps import AppConfig


class TailwindSecondConfig(AppConfig):
    name = "tests.testapp_tailwind_second"
    label = "testapp_tailwind_second"
    verbose_name = "Tailwind Fixture (second)"
    tailwind_css = "tailwind/index.css"
