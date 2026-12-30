"""The test models' pages, at the paths and names the demo used for them."""

from django.urls import path

from .views import (
    ArticleDetailView,
    CategoryDeleteWithRelatedView,
    CategoryDeleteWithRelatedWarningView,
    CategoryUpdateView,
    ProductCreateView,
    ProductDeleteView,
    ProductDeleteWithConfirmView,
    ProductDeleteWithRelatedView,
    ProductDetailView,
    ProductListView,
    ProductOrderLinesRowsOnlyView,
    ProductOrderLinesView,
    ProductUpdateView,
)

urlpatterns = [
    path("products/", ProductListView.as_view(), name="product-list"),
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
]
