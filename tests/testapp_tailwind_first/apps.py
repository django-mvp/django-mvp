"""App config for an installed app that names a Tailwind stylesheet."""

from django.apps import AppConfig


class TailwindFirstConfig(AppConfig):
    name = "tests.testapp_tailwind_first"
    label = "testapp_tailwind_first"
    verbose_name = "Tailwind Fixture (first)"
    tailwind_css = "tailwind/index.css"
