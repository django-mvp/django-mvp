"""The tests' root URLconf: the test models' pages, then the demo's other pages.

The test models' routes come first and keep the paths and names the demo gives
its catalogue pages, so a test reaches ``product-list`` and the rest on the
test models. Everything else still comes from ``demo.urls``. A test that
builds its own URLconf spreads these patterns into it.
"""

from demo.urls import urlpatterns as demo_patterns
from tests.testapp_models.urls import urlpatterns as model_patterns

urlpatterns = [*model_patterns, *demo_patterns]

handler400 = "mvp.views.error.bad_request"
handler403 = "mvp.views.error.permission_denied"
handler404 = "mvp.views.error.not_found"
handler500 = "mvp.views.error.server_error"
