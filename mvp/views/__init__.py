"""Public views and error handlers for django-mvp."""

from .account import AccountCenterView
from .base import PageWidth
from .detail import MVPDetailView
from .edit import (
    MVPCreateView,
    MVPDeleteView,
    MVPFormBase,
    MVPFormView,
    MVPModelFormBase,
    MVPUpdateView,
)
from .error import bad_request, not_found, permission_denied, server_error
from .extra import MVPHomeView, MVPTemplateView
from .inline import InlineFormSet
from .list import MVPListView

# The concrete views, the values their settings take, and the error handlers.
# Mixins and everything else public are listed, with their modules, in
# docs/reference/public-api.md.

__all__ = [
    "AccountCenterView",
    "InlineFormSet",
    "MVPCreateView",
    "MVPDeleteView",
    "MVPDetailView",
    "MVPFormBase",
    "MVPFormView",
    "MVPHomeView",
    "MVPListView",
    "MVPModelFormBase",
    "MVPTemplateView",
    "MVPUpdateView",
    "PageWidth",
    "bad_request",
    "not_found",
    "permission_denied",
    "server_error",
]
