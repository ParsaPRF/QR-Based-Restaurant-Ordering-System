from django.urls import path

from apps.tables.views import (
    AttachCustomerToTableSessionView,
    CurrentTableSessionView,
    ManualTableVerificationView,
    QRResolveView,
)


app_name = "tables"

urlpatterns = [
    path(
        "qr/resolve/",
        QRResolveView.as_view(),
        name="qr-resolve",
    ),
    path(
        "manual/verify/",
        ManualTableVerificationView.as_view(),
        name="manual-verify",
    ),
    path(
        "sessions/current/",
        CurrentTableSessionView.as_view(),
        name="current-session",
    ),
    path(
        "sessions/current/attach-customer/",
        AttachCustomerToTableSessionView.as_view(),
        name="attach-customer",
    ),
]