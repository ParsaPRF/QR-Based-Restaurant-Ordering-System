from django.urls import path

from apps.management.views import ManagementDashboardView


app_name = "management"

urlpatterns = [
    path("dashboard/", ManagementDashboardView.as_view(), name="dashboard"),
]
