from django.urls import path

from .views import PublicMenuItemDetailView, PublicMenuView


app_name = "catalog"

urlpatterns = [
    path(
        "menu/",
        PublicMenuView.as_view(),
        name="public-menu",
    ),
    path(
        "items/<int:pk>/",
        PublicMenuItemDetailView.as_view(),
        name="public-menu-item-detail",
    ),
]