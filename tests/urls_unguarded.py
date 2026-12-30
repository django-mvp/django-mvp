"""A URLconf of create, update and delete pages, some open and some guarded."""

from django.contrib.auth.decorators import login_not_required, login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import path
from django.utils.decorators import method_decorator

from mvp.views import MVPCreateView, MVPDeleteView, MVPUpdateView
from tests.testapp_models.models import Product


class OpenCreate(MVPCreateView):
    model = Product
    fields = ["name"]


class OpenUpdate(MVPUpdateView):
    model = Product
    fields = ["name"]


class OpenDelete(MVPDeleteView):
    model = Product


class GuardedCreate(LoginRequiredMixin, MVPCreateView):
    model = Product
    fields = ["name"]


@method_decorator(login_not_required, name="dispatch")
class PublicCreate(MVPCreateView):
    model = Product
    fields = ["name"]


@method_decorator(login_required, name="dispatch")
class DecoratedCreate(MVPCreateView):
    model = Product
    fields = ["name"]


urlpatterns = [
    path("open/create/", OpenCreate.as_view()),
    path("decorated/create/", DecoratedCreate.as_view()),
    path("wrapped/create/", login_required(OpenCreate.as_view())),
    path("open/update/<int:pk>/", OpenUpdate.as_view()),
    path("open/delete/<int:pk>/", OpenDelete.as_view()),
    path("guarded/create/", GuardedCreate.as_view()),
    path("public/create/", PublicCreate.as_view()),
]
