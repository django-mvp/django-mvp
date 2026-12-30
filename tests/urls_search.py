"""A host URLconf that mounts the search at ``search/`` beside the demo."""

from django.urls import include, path

from tests.urls import urlpatterns as site_patterns

urlpatterns = [
    *site_patterns,
    path("search/", include("mvp.search.urls")),
]

# Django reads the error handlers off the root URLconf module.
handler400 = "mvp.views.error.bad_request"
handler403 = "mvp.views.error.permission_denied"
handler404 = "mvp.views.error.not_found"
handler500 = "mvp.views.error.server_error"
