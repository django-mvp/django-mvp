"""Demo App URL configuration."""

from django.conf import settings
from django.contrib import admin
from django.urls import include, path

from mvp.mounted import mount
from mvp.utils import app_is_installed

from . import nav_picker, playgrounds, views
from .library.mounted import library
from .views import (
    E400,
    E403,
    E404,
    E500,
    ArticleDetailView,
    CategoryDeleteWithRelatedView,
    CategoryDeleteWithRelatedWarningView,
    CategoryUpdateView,
    ComplexFormDemoView,
    DemoHomeView,
    ProductCreateView,
    ProductDeleteView,
    ProductDeleteWithConfirmView,
    ProductDeleteWithRelatedView,
    ProductDetailView,
    ProductListView,
    ProductOrderLinesRowsOnlyView,
    ProductOrderLinesView,
    ProductUpdateView,
    ProjectCreateView,
)

urlpatterns = [
    path("", DemoHomeView.as_view(), name="home"),
    path("admin/", admin.site.urls),
    path("", include("mvp.urls")),
    path("search/", include("mvp.search.urls")),
    mount("library/", library),
    path("layout/", views.layout_demo, name="layout"),
    path("layout/sidebar/", views.layout_sidebar_demo, name="layout-sidebar"),
    path("layout/header/", views.layout_header_demo, name="layout-header"),
    path("layout/side/", views.page_side_demo, name="layout-side"),
    path("layout/title/", views.page_title_demo, name="layout-title"),
    path("theme/", views.theme_customization_demo, name="customization"),
    path("theme/preview/", views.theme_preview_demo, name="theme-preview"),
    path("components/", views.components_demo, name="custom-components"),
    path(
        "components/reorder/",
        views.ReorderDemoView.as_view(),
        {"slug": "reorder"},
        name="component-doc-reorder",
    ),
    path(
        "components/reorder/live/",
        views.ReorderDemoSaveView.as_view(pinned=True),
        name="reorder-demo-live",
    ),
    path(
        "components/reorder/mode/",
        views.ReorderDemoSaveView.as_view(pinned=False),
        name="reorder-demo-mode",
    ),
    path(
        "components/sheet/step/",
        views.SheetDemoStepView.as_view(),
        name="sheet-demo-step",
    ),
    path(
        "components/list-row/answer/",
        views.ListRowDemoAnswerView.as_view(),
        name="list-row-demo-answer",
    ),
    path(
        "components/list-row/fail/",
        views.ListRowDemoFailView.as_view(),
        name="list-row-demo-fail",
    ),
    path(
        "components/nav-picker/search/",
        nav_picker.project_search,
        name="nav-picker-search",
    ),
    path(
        "components/<slug:slug>/",
        views.ComponentDocView.as_view(),
        name="component-doc",
    ),
    path("utility-classes/", views.utility_classes_demo, name="utility-classes"),
    path("playground/page/", playgrounds.BasicPlayground.as_view(), name="playground-page"),
    path("playground/list/", playgrounds.ListPlayground.as_view(), name="playground-list"),
    path("playground/form/", playgrounds.FormPlayground.as_view(), name="playground-form"),
    path("playground/detail/", playgrounds.DetailPlayground.as_view(), name="playground-detail"),
    path("playground/delete/", playgrounds.DeletePlayground.as_view(), name="playground-delete"),
    path("products/", ProductListView.as_view(), name="product-list"),
    path(
        "products/many/",
        views.ProductManyPagesListView.as_view(),
        name="product-list-many",
    ),
    path(
        "products/none/", views.ProductNoneListView.as_view(), name="product-list-none"
    ),
    path(
        "products/plain/",
        views.ProductPlainListView.as_view(),
        name="product-list-plain",
    ),
    path(
        "products/quick/",
        views.ProductQuickListView.as_view(),
        name="product-list-quick",
    ),
    path(
        "products/panel-only/",
        views.ProductPanelOnlyListView.as_view(),
        name="product-list-panel-only",
    ),
    path("products/create/", ProductCreateView.as_view(), name="product-create"),
    path("products/<int:pk>/", ProductDetailView.as_view(), name="product-detail"),
    path("products/<int:pk>/edit/", ProductUpdateView.as_view(), name="product-update"),
    path(
        "products/<int:pk>/order-lines/",
        ProductOrderLinesView.as_view(),
        name="product-order-lines",
    ),
    path(
        "products/<int:pk>/order-lines/rows-only/",
        ProductOrderLinesRowsOnlyView.as_view(),
        name="product-order-lines-rows-only",
    ),
    path(
        "products/<int:pk>/delete/", ProductDeleteView.as_view(), name="product-delete"
    ),
    path(
        "products/<int:pk>/delete/related/",
        ProductDeleteWithRelatedView.as_view(),
        name="product-delete-related",
    ),
    path(
        "products/<int:pk>/delete/confirm/",
        ProductDeleteWithConfirmView.as_view(),
        name="product-delete-confirm",
    ),
    # Category CRUD (partial — update only, no delete, used for US4 E2E verification)
    path(
        "categories/<int:pk>/edit/",
        CategoryUpdateView.as_view(),
        name="category-update",
    ),
    path(
        "categories/<int:pk>/delete/related/",
        CategoryDeleteWithRelatedView.as_view(),
        name="category-delete-related",
    ),
    path(
        "categories/<int:pk>/delete/related/warning/",
        CategoryDeleteWithRelatedWarningView.as_view(),
        name="category-delete-related-warning",
    ),
    path("articles/<int:pk>/", ArticleDetailView.as_view(), name="article-detail"),
    path("projects/create/", ProjectCreateView.as_view(), name="project-create"),
    path("forms/complex/", ComplexFormDemoView.as_view(), name="complex-form-demo"),
    path("errors/400/", E400, name="error-preview-400"),
    path("errors/403/", E403, name="error-preview-403"),
    path("errors/404/", E404, name="error-preview-404"),
    path("errors/500/", E500, name="error-preview-500"),
    path("i18n/", include("django.conf.urls.i18n")),
]


if settings.DEBUG:
    urlpatterns.append(path("__reload__/", include("django_browser_reload.urls")))

# Django error handlers — must be set on root URLconf module
handler400 = "mvp.views.error.bad_request"
handler403 = "mvp.views.error.permission_denied"
handler404 = "mvp.views.error.not_found"
handler500 = "mvp.views.error.server_error"

# The placeholder Account Center pages, only where the app that adds them to the
# menu is installed: the demo site, not the test suite.
if app_is_installed("demo.account_showcase"):
    urlpatterns.append(path("account/demo/", include("demo.account_showcase.urls")))
