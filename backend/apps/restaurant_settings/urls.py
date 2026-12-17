from django.urls import path

from apps.restaurant_settings.views import PublicRestaurantInfoView


app_name = "restaurant_settings"

urlpatterns = [
    path(
        "public-info/",
        PublicRestaurantInfoView.as_view(),
        name="public-info",
    ),
]
