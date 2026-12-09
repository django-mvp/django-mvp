"""The one view every placeholder Account Center page is served by."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse

from mvp.views.extra import MVPTemplateView


class PlaceholderPageView(LoginRequiredMixin, MVPTemplateView):
    """A page that shows its title and nothing else."""

    template_name = "account_showcase/placeholder.html"
    title = ""

    def get_breadcrumbs(self):
        """Link back to the Account Center, then name this page."""
        return [
            {"text": "Account Center", "href": reverse("account-center")},
            {"text": self.title},
        ]

    def get_context_data(self, **kwargs):
        """Hand the page's title to the template."""
        return super().get_context_data(placeholder_title=self.title, **kwargs)
