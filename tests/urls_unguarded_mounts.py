"""A URLconf that mounts apps whose pages include an open create view."""

from django.urls import path

from mvp.mounted import MountedApp
from tests.urls_unguarded import OpenCreate


class OpenApp(MountedApp):
    """An app that lets everyone in, so its open view is reachable by anyone."""

    name = "Open"
    urls = "tests.urls_unguarded_mounts"


class StaffApp(OpenApp):
    """The same pages behind a staff-only check."""

    name = "Staff"

    def check(request):
        return request.user.is_staff


urlpatterns = [path("create/", OpenCreate.as_view())]
