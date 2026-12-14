from django.urls import path

from apps.payments.views import PaymentRequestView, ZarinpalCallbackView

app_name = 'payments'

urlpatterns = [
    path('zarinpal/callback/', ZarinpalCallbackView.as_view(), name='zarinpal-callback'),
    path('<uuid:payment_id>/request/', PaymentRequestView.as_view(), name='request'),
]
