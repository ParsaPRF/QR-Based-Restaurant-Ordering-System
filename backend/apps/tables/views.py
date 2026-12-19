from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from drf_spectacular.utils import (
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
)

from apps.tables.serializers import (
    ManualTableAccessSerializer,
    QRResolveSerializer,
    TableSessionSummarySerializer,
    TableSummarySerializer,
    TableErrorResponseSerializer,
    TableSessionCreatedResponseSerializer,
)
from apps.tables.services.rate_limiter import (
    TableRateLimiterUnavailable,
)
from apps.tables.services.sessions import (
    InactiveTableError,
    InvalidTableSession,
    attach_customer_to_session,
    create_table_session,
    get_valid_table_session,
    revoke_table_session,
)
from apps.tables.services.verification import (
    InvalidTableCredentials,
    TableAccessRateLimited,
    TableUnavailable,
    resolve_qr_table,
    verify_manual_table_access,
)


def get_client_ip(request):
    # Use REMOTE_ADDR unless a trusted reverse proxy is explicitly configured.
    return request.META.get("REMOTE_ADDR", "")


def build_session_response(table, session, raw_token):
    return Response(
        {
            "table": TableSummarySerializer(table).data,
            "session": TableSessionSummarySerializer(session).data,
            "table_session_token": raw_token,
        },
        status=status.HTTP_201_CREATED,
    )


class QRResolveView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="tables_qr_resolve",
        tags=["Tables"],
        request=QRResolveSerializer,
        responses={
            201: TableSessionCreatedResponseSerializer,
            400: OpenApiResponse(description="Invalid request data."),
            404: TableErrorResponseSerializer,
            409: TableErrorResponseSerializer,
        },
    )
    def post(self, request):
        serializer = QRResolveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            table = resolve_qr_table(
                serializer.validated_data["token"]
            )
            session, raw_token = create_table_session(table)

        except InvalidTableCredentials:
            return Response(
                {"detail": "QR code is invalid."},
                status=status.HTTP_404_NOT_FOUND,
            )

        except (TableUnavailable, InactiveTableError):
            return Response(
                {"detail": "This table is currently unavailable."},
                status=status.HTTP_409_CONFLICT,
            )
        return build_session_response(table, session, raw_token)


class ManualTableVerificationView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="tables_manual_verify",
        tags=["Tables"],
        request=ManualTableAccessSerializer,
        responses={
            201: TableSessionCreatedResponseSerializer,
            400: OpenApiResponse(description="Invalid table number or access code."),
            409: TableErrorResponseSerializer,
            429: TableErrorResponseSerializer,
            503: TableErrorResponseSerializer,
        },
    )
    def post(self, request):
        serializer = ManualTableAccessSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            table = verify_manual_table_access(
                table_number=serializer.validated_data["table_number"],
                access_code=serializer.validated_data["access_code"],
                client_ip=get_client_ip(request),
            )

            session, raw_token = create_table_session(table)

        except TableAccessRateLimited as exc:
            response = Response(
                {"detail": "Too many attempts. Try again later."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )
            response["Retry-After"] = str(exc.retry_after)
            return response

        except TableRateLimiterUnavailable:
            return Response(
                {"detail": "Table verification is temporarily unavailable."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        except InvalidTableCredentials:
            return Response(
                {"detail": "Table number or access code is invalid."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        except (TableUnavailable, InactiveTableError):
            return Response(
                {"detail": "This table is currently unavailable."},
                status=status.HTTP_409_CONFLICT,
            )

        return build_session_response(table, session, raw_token)


class CurrentTableSessionView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get_session(self, request):
        raw_token = request.headers.get("X-Table-Session", "")

        if not raw_token:
            return None

        return get_valid_table_session(raw_token)

    @extend_schema(
        operation_id="tables_current_session_retrieve",
        tags=["Tables"],
        request=None,
        parameters=[
            OpenApiParameter(
                name="X-Table-Session",
                type=str,
                location=OpenApiParameter.HEADER,
                required=True,
                description="Current table-session token.",
            ),
        ],
        responses={
            200: TableSessionSummarySerializer,
            401: TableErrorResponseSerializer,
        },
    )
    def get(self, request):
        session = self.get_session(request)

        if session is None:
            return Response(
                {"detail": "Table session is missing or invalid."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        return Response(
            TableSessionSummarySerializer(session).data,
        )

    @extend_schema(
        operation_id="tables_current_session_revoke",
        tags=["Tables"],
        request=None,
        parameters=[
            OpenApiParameter(
                name="X-Table-Session",
                type=str,
                location=OpenApiParameter.HEADER,
                required=True,
                description="Current table-session token.",
            ),
        ],
        responses={
            204: OpenApiResponse(description="Table session revoked."),
            401: TableErrorResponseSerializer,
        },
    )
    def delete(self, request):
        raw_token = request.headers.get("X-Table-Session", "")

        if not raw_token or not revoke_table_session(raw_token):
            return Response(
                {"detail": "Table session is missing or invalid."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        return Response(status=status.HTTP_204_NO_CONTENT)


class AttachCustomerToTableSessionView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        operation_id="tables_attach_customer",
        tags=["Tables"],
        request=None,
        parameters=[
            OpenApiParameter(
                name="X-Table-Session",
                type=str,
                location=OpenApiParameter.HEADER,
                required=True,
                description="Current table-session token to attach to the authenticated customer.",
            ),
        ],
        responses={
            200: TableSessionSummarySerializer,
            401: TableErrorResponseSerializer,
        },
    )
    def post(self, request):
        raw_token = request.headers.get("X-Table-Session", "")

        try:
            session = attach_customer_to_session(
                raw_token,
                request.user,
            )
        except InvalidTableSession:
            return Response(
                {"detail": "Table session is missing or invalid."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        return Response(
            TableSessionSummarySerializer(session).data,
            status=status.HTTP_200_OK,
        )