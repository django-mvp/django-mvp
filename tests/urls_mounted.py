"""A host URLconf that mounts the fixture app at ``mounted/``."""

from mvp.mounted import mount
from tests.testapp_mounted.mounted import testapp_mounted
from tests.urls import urlpatterns as site_patterns

urlpatterns = [
    *site_patterns,
    mount("mounted/", testapp_mounted),
]

# Django reads the error handlers off the root URLconf module.
handler400 = "mvp.views.error.bad_request"
handler403 = "mvp.views.error.permission_denied"
handler404 = "mvp.views.error.not_found"
handler500 = "mvp.views.error.server_error"
