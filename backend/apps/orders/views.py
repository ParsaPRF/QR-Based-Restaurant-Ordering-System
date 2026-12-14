from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.orders.serializers import (
    CheckoutInputSerializer,
    OrderSerializer,
    PaymentSummarySerializer,
)
from apps.orders.services import (
    IdempotencyConflict,
    OrderingClosed,
    create_order_from_checkout,
)
from apps.tables.services.sessions import InvalidTableSession


class CheckoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        idempotency_key = request.headers.get("Idempotency-Key", "").strip()
        if not idempotency_key or len(idempotency_key) > 128:
            return Response(
                {"detail": "A valid Idempotency-Key header is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = CheckoutInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            order, payment, created = create_order_from_checkout(
                customer=request.user,
                raw_table_session_token=request.headers.get(
                    "X-Table-Session",
                    "",
                ),
                idempotency_key=idempotency_key,
                items_data=serializer.validated_data["items"],
                customer_note=serializer.validated_data.get(
                    "customer_note",
                    "",
                ),
            )
        except OrderingClosed:
            return Response(
                {
                    "detail": "The restaurant is currently not accepting new orders.",
                    "code": "ordering_closed",
                },
                status=status.HTTP_409_CONFLICT,
            )
        except InvalidTableSession:
            return Response(
                {"detail": "A valid, active table session is required."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        except IdempotencyConflict:
            return Response(
                {
                    "detail": (
                        "This Idempotency-Key has already been used "
                        "with a different checkout request."
                    )
                },
                status=status.HTTP_409_CONFLICT,
            )

        return Response(
            {
                "order": OrderSerializer(order).data,
                "payment": PaymentSummarySerializer(payment).data,
            },
            status=(
                status.HTTP_201_CREATED
                if created
                else status.HTTP_200_OK
            ),
        )
