"""The host URLconf that mounts both apps of ``urls_unguarded_mounts``."""

from mvp.mounted import mount
from tests.urls_unguarded_mounts import OpenApp, StaffApp

urlpatterns = [mount("open-app/", OpenApp()), mount("staff-app/", StaffApp())]
