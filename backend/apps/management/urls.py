from django.urls import path

from apps.management.views import ManagementDashboardView
from apps.management.views.catalog import (
    ManagementCatalogItemDetailView,
    ManagementCatalogItemListCreateView,
    ManagementCategoryDetailView,
    ManagementCategoryListCreateView,
)


app_name = "management"

urlpatterns = [
    path("dashboard/", ManagementDashboardView.as_view(), name="dashboard"),
    path(
        "catalog/items/",
        ManagementCatalogItemListCreateView.as_view(),
        name="catalog-items",
    ),
    path(
        "catalog/items/<int:pk>/",
        ManagementCatalogItemDetailView.as_view(),
        name="catalog-item-detail",
    ),
    path(
        "catalog/categories/",
        ManagementCategoryListCreateView.as_view(),
        name="catalog-categories",
    ),
    path(
        "catalog/categories/<int:pk>/",
        ManagementCategoryDetailView.as_view(),
        name="catalog-category-detail",
    ),
]
