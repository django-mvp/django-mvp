"""AppConfig for the demo's own Account Center card.

A separate small app from ``demo``'s own ``DemoConfig`` so ``tests/settings.py``
can exclude it from the test suite's ``INSTALLED_APPS`` without touching the
``demo`` app the rest of the suite depends on for its models and views.
It adds a card to the landing page, through its own ``mvp/account/overview.html``
extending the same name and adding to ``{{ block.super }}``, and a group of
placeholder pages to every section of the Account Center's menu (``menus.py``),
so the sections can be seen in the sidebar. A human
browsing the demo project sees a populated card region because this app is
installed alongside ``demo`` (``demo/settings.py``); the test suite's card
counts stay deterministic because it never is (``tests/settings.py``).
"""

from django.apps import AppConfig


class DemoAccountShowcaseConfig(AppConfig):
    """Contributes a card and placeholder pages to the Account Center."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "demo.account_showcase"
    label = "demo_account_showcase"
    verbose_name = "Demo Account Center Showcase"

    def ready(self):
        """Add the placeholder pages to the Account Center's menu."""
        from . import menus  # noqa: F401
