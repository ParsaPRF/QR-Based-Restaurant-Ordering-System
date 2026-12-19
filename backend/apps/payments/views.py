import uuid
from urllib.parse import urlencode

from django.conf import settings
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone

from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from drf_spectacular.utils import (
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
)

from apps.orders.models import Order, OrderItem
from apps.payments.gateways.zarinpal import (
    GatewayRejected,
    GatewayTransportError,
    payment_url,
    request_payment,
    verify_payment,
)
from apps.payments.models import Payment, PaymentAttempt

from apps.payments.openapi_serializers import (
    PaymentErrorResponseSerializer,
    PaymentRequestResponseSerializer,
)


def _frontend_result(order_id, result):
    base_url = getattr(settings, 'FRONTEND_BASE_URL', 'http://localhost:5173').rstrip('/')
    query = urlencode({'status': result, 'order_id': str(order_id)})
    return redirect(f'{base_url}/payment/result?{query}')


def _payment_response(payment, attempt, created=False):
    return Response({
        'payment_id': str(payment.pk),
        'order_id': str(payment.order_id),
        'attempt_number': attempt.attempt_number,
        'payment_url': payment_url(attempt.provider_authority),
    }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class PaymentRequestView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        operation_id="payments_request",
        tags=["Payments"],
        request=None,
        responses={
            200: PaymentRequestResponseSerializer,
            201: PaymentRequestResponseSerializer,
            401: OpenApiResponse(description="Authentication is required."),
            404: OpenApiResponse(description="Payment not found for this customer."),
            409: PaymentErrorResponseSerializer,
            502: PaymentErrorResponseSerializer,
            503: PaymentErrorResponseSerializer,
        },
    )
    def post(self, request, payment_id):

        payment_ref = get_object_or_404(
                Payment.objects.filter(order__customer=request.user).only('order_id'),
                pk=payment_id,
        )

        if not settings.ZARINPAL_MERCHANT_ID:
            return Response(
                {'detail': 'ZarinPal sandbox merchant ID is not configured.'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        with transaction.atomic():
            Order.objects.select_for_update().get(pk=payment_ref.order_id)
            payment = Payment.objects.select_for_update().get(pk=payment_id)

            if payment.status == Payment.Status.SUCCESS:
                return Response(
                    {'detail': 'This order has already been paid.'},
                    status=status.HTTP_409_CONFLICT,
                )

            if payment.status in (Payment.Status.UNKNOWN, Payment.Status.CANCELLED):
                return Response(
                    {'detail': 'Payment must be reconciled before another attempt.'},
                    status=status.HTTP_409_CONFLICT,
                )

            latest_attempt = (
                PaymentAttempt.objects.select_for_update()
                .filter(payment=payment)
                .order_by('-attempt_number')
                .first()
            )

            if latest_attempt and latest_attempt.status in (
                PaymentAttempt.Status.INITIATED,
                PaymentAttempt.Status.REDIRECTED,
                PaymentAttempt.Status.VERIFYING,
            ):
                if latest_attempt.provider_authority:
                    return _payment_response(payment, latest_attempt)
                return Response(
                    {'detail': 'A payment request is already being processed.'},
                    status=status.HTTP_409_CONFLICT,
                )

            if latest_attempt and latest_attempt.status == PaymentAttempt.Status.UNKNOWN:
                return Response(
                    {'detail': 'The previous attempt has an unknown result and must be reconciled.'},
                    status=status.HTTP_409_CONFLICT,
                )

            attempt_number = (latest_attempt.attempt_number + 1) if latest_attempt else 1
            amount_rial = int(payment.amount) * 10
            attempt = PaymentAttempt.objects.create(
                payment=payment,
                attempt_number=attempt_number,
                idempotency_key=uuid.uuid4().hex,
                provider='zarinpal',
                provider_amount=amount_rial,
                provider_amount_unit='RIAL',
                status=PaymentAttempt.Status.INITIATED,
                request_payload_redacted={
                    'amount': amount_rial,
                    'amount_unit': 'RIAL',
                    'description': f'Order {payment.order_id}',
                },
            )
            payment.provider = 'zarinpal'
            payment.status = Payment.Status.PENDING
            payment.save(update_fields=['provider', 'status', 'updated_at'])

        callback_url = request.build_absolute_uri(
            reverse('payments:zarinpal-callback')
        )
        try:
            gateway_result = request_payment(
                amount_toman=payment.amount,
                description=f'Order {payment.order_id}',
                callback_url=callback_url,
                mobile=getattr(request.user, 'phone_number', None),
            )
        except GatewayTransportError:
            PaymentAttempt.objects.filter(pk=attempt.pk).update(
                status=PaymentAttempt.Status.UNKNOWN,
                response_payload_redacted={'result': 'transport_unknown'},
            )
            Payment.objects.filter(pk=payment.pk).update(status=Payment.Status.UNKNOWN)
            return Response(
                {'detail': 'The payment gateway response is unknown. Do not retry until it is reconciled.'},
                status=status.HTTP_502_BAD_GATEWAY,
            )
        except GatewayRejected as exc:
            PaymentAttempt.objects.filter(pk=attempt.pk).update(
                status=PaymentAttempt.Status.FAILED,
                response_payload_redacted={'code': exc.code, 'message': str(exc)[:200]},
            )
            Payment.objects.filter(pk=payment.pk).update(status=Payment.Status.FAILED)
            return Response(
                {'detail': 'ZarinPal rejected the payment request.', 'provider_code': exc.code},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        attempt.provider_authority = gateway_result['authority']
        attempt.status = PaymentAttempt.Status.REDIRECTED
        attempt.response_payload_redacted = {
            'code': gateway_result['code'],
            'message': gateway_result['message'],
        }
        attempt.save(update_fields=[
            'provider_authority',
            'status',
            'response_payload_redacted',
            'updated_at',
        ])

        payment.refresh_from_db()
        return _payment_response(payment, attempt, created=True)


class ZarinpalCallbackView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="payments_zarinpal_callback",
        tags=["Payments"],
        request=None,
        parameters=[
            OpenApiParameter(
                name="Authority",
                type=str,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Payment authority returned by ZarinPal.",
            ),
            OpenApiParameter(
                name="Status",
                type=str,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Payment result status returned by ZarinPal.",
            ),
        ],
        responses={
            302: OpenApiResponse(description="Redirects the browser to the frontend payment-result page."),
        },
    )
    def get(self, request):
        authority = (request.query_params.get('Authority') or '').strip()
        callback_status = (request.query_params.get('Status') or '').strip().upper()

        if not authority:
            return _frontend_result('', 'not_found')

        attempt = (
            PaymentAttempt.objects.select_related('payment', 'payment__order')
            .filter(provider='zarinpal', provider_authority=authority)
            .first()
        )
        if attempt is None:
            return _frontend_result('', 'not_found')

        if attempt.status == PaymentAttempt.Status.SUCCESS or attempt.payment.status == Payment.Status.SUCCESS:
            return _frontend_result(attempt.payment.order_id, 'success')

        if callback_status != 'OK':
            with transaction.atomic():
                Order.objects.select_for_update().get(pk=attempt.payment.order_id)
                payment = Payment.objects.select_for_update().get(pk=attempt.payment_id)
                locked_attempt = PaymentAttempt.objects.select_for_update().get(pk=attempt.pk)
                locked_attempt.status = PaymentAttempt.Status.FAILED
                locked_attempt.response_payload_redacted = {'callback_status': 'NOK'}
                locked_attempt.save(update_fields=['status', 'response_payload_redacted', 'updated_at'])
                latest_attempt_id = (
                    PaymentAttempt.objects.filter(payment=payment)
                    .order_by('-attempt_number')
                    .values_list('pk', flat=True)
                    .first()
                )
                if (
                    payment.status != Payment.Status.SUCCESS
                    and latest_attempt_id == locked_attempt.pk
                ):
                    payment.status = Payment.Status.FAILED
                    payment.save(update_fields=['status', 'updated_at'])
            return _frontend_result(attempt.payment.order_id, 'failed')

        try:
            verification = verify_payment(
                amount_toman=attempt.payment.amount,
                authority=authority,
            )
        except GatewayTransportError:
            PaymentAttempt.objects.filter(pk=attempt.pk).update(
                status=PaymentAttempt.Status.UNKNOWN,
                response_payload_redacted={'result': 'verification_unknown'},
            )
            Payment.objects.filter(pk=attempt.payment_id).exclude(
                status=Payment.Status.SUCCESS,
            ).update(status=Payment.Status.UNKNOWN)
            return _frontend_result(attempt.payment.order_id, 'unknown')
        except GatewayRejected:
            PaymentAttempt.objects.filter(pk=attempt.pk).update(
                status=PaymentAttempt.Status.UNKNOWN,
                response_payload_redacted={'result': 'verification_rejected'},
            )
            Payment.objects.filter(pk=attempt.payment_id).exclude(
                status=Payment.Status.SUCCESS,
            ).update(status=Payment.Status.UNKNOWN)
            return _frontend_result(attempt.payment.order_id, 'unknown')

        if verification['code'] not in (100, 101):
            with transaction.atomic():
                Order.objects.select_for_update().get(pk=attempt.payment.order_id)
                payment = Payment.objects.select_for_update().get(pk=attempt.payment_id)
                locked_attempt = PaymentAttempt.objects.select_for_update().get(pk=attempt.pk)
                locked_attempt.status = PaymentAttempt.Status.FAILED
                locked_attempt.response_payload_redacted = {
                    'verification_code': verification['code'],
                    'message': verification['message'][:200],
                }
                locked_attempt.save(update_fields=['status', 'response_payload_redacted', 'updated_at'])
                latest_attempt_id = (
                    PaymentAttempt.objects.filter(payment=payment)
                    .order_by('-attempt_number')
                    .values_list('pk', flat=True)
                    .first()
                )
                if (
                    payment.status != Payment.Status.SUCCESS
                    and latest_attempt_id == locked_attempt.pk
                ):
                    payment.status = Payment.Status.FAILED
                    payment.save(update_fields=['status', 'updated_at'])
            return _frontend_result(attempt.payment.order_id, 'failed')

        with transaction.atomic():
            order = Order.objects.select_for_update().get(pk=attempt.payment.order_id)
            payment = Payment.objects.select_for_update().get(pk=attempt.payment_id)
            locked_attempt = PaymentAttempt.objects.select_for_update().get(pk=attempt.pk)

            if payment.status != Payment.Status.SUCCESS:
                locked_attempt.status = PaymentAttempt.Status.SUCCESS
                locked_attempt.verified_at = timezone.now()
                if verification.get('ref_id') is not None:
                    locked_attempt.provider_reference = str(verification['ref_id'])
                locked_attempt.response_payload_redacted = {
                    'verification_code': verification['code'],
                    'message': verification['message'][:200],
                }
                locked_attempt.save(update_fields=[
                    'status',
                    'verified_at',
                    'provider_reference',
                    'response_payload_redacted',
                    'updated_at',
                ])
                payment.status = Payment.Status.SUCCESS
                payment.paid_at = timezone.now()
                payment.provider = 'zarinpal'
                payment.save(update_fields=['status', 'paid_at', 'provider', 'updated_at'])
                order.status = Order.Status.QUEUED
                order.save(update_fields=['status', 'updated_at'])
                order.items.update(status=OrderItem.Status.QUEUED)

        return _frontend_result(attempt.payment.order_id, 'success')
