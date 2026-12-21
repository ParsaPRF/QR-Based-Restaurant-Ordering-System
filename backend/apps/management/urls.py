from django.urls import path

from apps.management.views import ManagementDashboardView
from apps.restaurant_settings.management_api.views import ManagementRestaurantSettingsView

from apps.tables.management_api.views import (
    ManagementTableAccessCodeResetView,
    ManagementTableActivateView,
    ManagementTableDeactivateView,
    ManagementTableDetailView,
    ManagementTableListCreateView,
    ManagementTableQRRevokeAllView,
    ManagementTableQRRevokeView,
    ManagementTableQRRotateView,
)

from apps.identity.management_api.views import (
    StaffDetailView,
    StaffListCreateView,
)

from apps.management.views.catalog import (
    ManagementAddonDetailView,
    ManagementAddonListCreateView,
    ManagementCatalogItemDetailView,
    ManagementCatalogItemListCreateView,
    ManagementCategoryDetailView,
    ManagementCategoryListCreateView,
)


app_name = "management"

urlpatterns = [
    path("dashboard/", ManagementDashboardView.as_view(), name="dashboard"),
    path("settings/", ManagementRestaurantSettingsView.as_view(), name="settings"),
    path("tables/", ManagementTableListCreateView.as_view(), name="tables-list"),
    path(
        "tables/qr/revoke-all/",
        ManagementTableQRRevokeAllView.as_view(),
        name="tables-qr-revoke-all",
    ),
    path(
        "tables/<uuid:table_id>/",
        ManagementTableDetailView.as_view(),
        name="tables-detail",
    ),
    path(
        "tables/<uuid:table_id>/access-code/",
        ManagementTableAccessCodeResetView.as_view(),
        name="tables-access-code",
    ),
    path(
        "tables/<uuid:table_id>/qr/rotate/",
        ManagementTableQRRotateView.as_view(),
        name="tables-qr-rotate",
    ),
    path(
        "tables/<uuid:table_id>/qr/revoke/",
        ManagementTableQRRevokeView.as_view(),
        name="tables-qr-revoke",
    ),
    path(
        "tables/<uuid:table_id>/activate/",
        ManagementTableActivateView.as_view(),
        name="tables-activate",
    ),
    path(
        "tables/<uuid:table_id>/deactivate/",
        ManagementTableDeactivateView.as_view(),
        name="tables-deactivate",
    ),
    path("staff/", StaffListCreateView.as_view(), name="staff-list"),
    path(
        "staff/<int:user_id>/",
        StaffDetailView.as_view(),
        name="staff-detail",
    ),
    path(
        "catalog/addons/",
        ManagementAddonListCreateView.as_view(),
        name="catalog-addons",
    ),
    path(
        "catalog/addons/<int:pk>/",
        ManagementAddonDetailView.as_view(),
        name="catalog-addon-detail",
    ),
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
