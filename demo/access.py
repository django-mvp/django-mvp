"""Who may reach the demo's create, update and delete pages."""

from django.contrib.auth.decorators import login_not_required
from django.utils.decorators import method_decorator


@method_decorator(login_not_required, name="dispatch")
class OpenToEveryone:
    """Mark a view as open to anyone, signed in or not.

    The demo is a showcase that visitors try without signing in, so its create,
    update and delete pages take no access mixin. A project's own pages do: see
    "Who can reach these pages" in ``docs/views.md``. Django's
    ``login_not_required`` also tells the system check and
    ``LoginRequiredMiddleware`` that the page is open on purpose.
    """

    def dispatch(self, request, *args, **kwargs):
        """Hand the request on to the view it is mixed into."""
        return super().dispatch(request, *args, **kwargs)
