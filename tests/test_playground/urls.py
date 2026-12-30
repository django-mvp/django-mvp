"""Routes of the playground test views."""

from django.urls import include, path

from tests.test_playground import views

urlpatterns = [
    path("basic/", views.BasicPlayground.as_view(), name="basic"),
    path("getter/", views.GetterPlayground.as_view(), name="getter"),
    path("preset/", views.PresetPlayground.as_view(), name="preset"),
    path("info/", views.InfoPlayground.as_view(), name="info"),
    path("template/", views.TemplatePlayground.as_view(), name="template"),
    path("plain/", views.PlainBasic.as_view(), name="plain"),
    path("unconfigured/", views.UnconfiguredBasic.as_view(), name="unconfigured"),
    path("stray/", views.StrayContextBasic.as_view(), name="stray"),
    path("guide/", views.ProductListPlayground.as_view(), name="guide"),
    path("products/", views.ListPlayground.as_view(), name="list"),
    path("products/add/", views.FormPlayground.as_view(), name="form"),
    path("products/<int:pk>/", views.DetailPlayground.as_view(), name="detail"),
    path("products/<int:pk>/delete/", views.DeletePlayground.as_view(), name="delete"),
    path("", include("tests.urls")),
]
