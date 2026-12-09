"""URLs for the placeholder Account Center pages, under ``account/demo/``."""

from django.urls import path

from .pages import PAGES
from .views import PlaceholderPageView

app_name = "account_showcase"

urlpatterns = [
    path(f"{slug}/", PlaceholderPageView.as_view(title=label), name=slug)
    for slug, label, _icon, _section in PAGES
]
