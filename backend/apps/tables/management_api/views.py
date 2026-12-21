from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.identity.permissions import IsManager
from apps.tables.management_api.pagination import ManagementTablePagination
from apps.tables.management_api.serializers import (
    ManagementTableOneTimeSecretResponseSerializer,
    ManagementTablePageSerializer,
    ManagementTableQRRevokeAllResponseSerializer,
    ManagementTableReadSerializer,
    TableAccessCodeResetSerializer,
    TableCreateSerializer,
    TableUpdateSerializer,
)
from apps.tables.management_api.services import (
    TableNumberConflict,
    create_management_table,
    management_table_queryset,
    reset_management_table_access_code,
    revoke_all_management_table_qrs,
    revoke_management_table_qr,
    rotate_management_table_qr,
    set_management_table_active,
    update_management_table,
)


class ManagementTableListCreateView(APIView):
    permission_classes = [IsManager]

    @extend_schema(
        operation_id="management_tables_list",
        tags=["Management - Tables"],
        parameters=[
            OpenApiParameter("search", str, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("is_active", bool, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("page", int, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("page_size", int, OpenApiParameter.QUERY, required=False),
        ],
        responses={200: ManagementTablePageSerializer},
    )
    def get(self, request):
        queryset = management_table_queryset()

        search = request.query_params.get("search", "").strip()
        if search:
            queryset = queryset.filter(table_number__icontains=search)

        active_filter = request.query_params.get("is_active")
        if active_filter is not None:
            normalized = active_filter.strip().lower()
            if normalized not in {"true", "false"}:
                raise ValidationError(
                    {"is_active": "مقدار باید true یا false باشد."}
                )
            queryset = queryset.filter(is_active=(normalized == "true"))

        paginator = ManagementTablePagination()
        page = paginator.paginate_queryset(queryset, request, view=self)
        serializer = ManagementTableReadSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    @extend_schema(
        operation_id="management_tables_create",
        tags=["Management - Tables"],
        request=TableCreateSerializer,
        responses={
            201: ManagementTableOneTimeSecretResponseSerializer,
            400: OpenApiResponse(description="Invalid table data."),
            409: OpenApiResponse(description="Table number already exists."),
        },
    )
    def post(self, request):
        serializer = TableCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            table, access_code, qr_payload = create_management_table(
                table_number=serializer.validated_data["table_number"],
                access_code=serializer.validated_data["access_code"],
            )
        except TableNumberConflict:
            return Response(
                {"detail": "این شماره میز قبلاً ثبت شده است."},
                status=status.HTTP_409_CONFLICT,
            )

        return Response(
            {
                "table": ManagementTableReadSerializer(table).data,
                "access_code": access_code,
                **qr_payload,
            },
            status=status.HTTP_201_CREATED,
        )


class ManagementTableDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsManager]
    lookup_field = "id"
    lookup_url_kwarg = "table_id"
    http_method_names = ["get", "patch", "head", "options"]

    def get_queryset(self):
        return management_table_queryset()

    def get_serializer_class(self):
        if self.request.method == "GET":
            return ManagementTableReadSerializer
        return TableUpdateSerializer

    @extend_schema(
        operation_id="management_tables_retrieve",
        tags=["Management - Tables"],
        responses={200: ManagementTableReadSerializer},
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        operation_id="management_tables_update",
        tags=["Management - Tables"],
        request=TableUpdateSerializer,
        responses={
            200: ManagementTableReadSerializer,
            400: OpenApiResponse(description="Invalid table data."),
            404: OpenApiResponse(description="Table not found."),
            409: OpenApiResponse(description="Table number already exists."),
        },
    )
    def patch(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = TableUpdateSerializer(
            instance,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)

        try:
            table = update_management_table(
                instance,
                table_number=serializer.validated_data["table_number"],
            )
        except TableNumberConflict:
            return Response(
                {"detail": "این شماره میز قبلاً ثبت شده است."},
                status=status.HTTP_409_CONFLICT,
            )

        return Response(ManagementTableReadSerializer(table).data)


class ManagementTableAccessCodeResetView(generics.GenericAPIView):
    permission_classes = [IsManager]
    serializer_class = TableAccessCodeResetSerializer
    lookup_field = "id"
    lookup_url_kwarg = "table_id"

    def get_queryset(self):
        return management_table_queryset()

    @extend_schema(
        operation_id="management_tables_access_code_reset",
        tags=["Management - Tables"],
        request=TableAccessCodeResetSerializer,
        responses={
            200: ManagementTableOneTimeSecretResponseSerializer,
            400: OpenApiResponse(description="Access code must contain six digits."),
            404: OpenApiResponse(description="Table not found."),
        },
    )
    def post(self, request, *args, **kwargs):
        table = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        table, access_code = reset_management_table_access_code(
            table,
            serializer.validated_data["access_code"],
        )
        return Response(
            {
                "table": ManagementTableReadSerializer(table).data,
                "access_code": access_code,
            }
        )


class ManagementTableQRRotateView(generics.GenericAPIView):
    permission_classes = [IsManager]
    serializer_class = ManagementTableReadSerializer
    lookup_field = "id"
    lookup_url_kwarg = "table_id"

    def get_queryset(self):
        return management_table_queryset()

    @extend_schema(
        operation_id="management_tables_qr_rotate",
        tags=["Management - Tables"],
        request=None,
        responses={
            200: ManagementTableOneTimeSecretResponseSerializer,
            404: OpenApiResponse(description="Table not found."),
        },
    )
    def post(self, request, *args, **kwargs):
        table = self.get_object()
        table, qr_payload = rotate_management_table_qr(table)
        return Response(
            {
                "table": ManagementTableReadSerializer(table).data,
                **qr_payload,
            }
        )


class ManagementTableQRRevokeView(generics.GenericAPIView):
    permission_classes = [IsManager]
    serializer_class = ManagementTableReadSerializer
    lookup_field = "id"
    lookup_url_kwarg = "table_id"

    def get_queryset(self):
        return management_table_queryset()

    @extend_schema(
        operation_id="management_tables_qr_revoke",
        tags=["Management - Tables"],
        request=None,
        responses={
            200: ManagementTableReadSerializer,
            404: OpenApiResponse(description="Table not found."),
        },
    )
    def post(self, request, *args, **kwargs):
        table = self.get_object()
        table = revoke_management_table_qr(table)
        return Response(ManagementTableReadSerializer(table).data)


class ManagementTableQRRevokeAllView(APIView):
    permission_classes = [IsManager]

    @extend_schema(
        operation_id="management_tables_qr_revoke_all",
        tags=["Management - Tables"],
        request=None,
        responses={200: ManagementTableQRRevokeAllResponseSerializer},
    )
    def post(self, request):
        revoked_count, revoked_at = revoke_all_management_table_qrs()
        return Response(
            {
                "revoked_count": revoked_count,
                "revoked_at": revoked_at,
            }
        )


class _ManagementTableActivationView(generics.GenericAPIView):
    permission_classes = [IsManager]
    serializer_class = ManagementTableReadSerializer
    lookup_field = "id"
    lookup_url_kwarg = "table_id"

    def get_queryset(self):
        return management_table_queryset()

    def update_state(self, request, *, is_active):
        table = self.get_object()
        table = set_management_table_active(table, is_active=is_active)
        return Response(ManagementTableReadSerializer(table).data)


class ManagementTableActivateView(_ManagementTableActivationView):
    @extend_schema(
        operation_id="management_tables_activate",
        tags=["Management - Tables"],
        request=None,
        responses={200: ManagementTableReadSerializer},
    )
    def post(self, request, *args, **kwargs):
        return self.update_state(request, is_active=True)


class ManagementTableDeactivateView(_ManagementTableActivationView):
    @extend_schema(
        operation_id="management_tables_deactivate",
        tags=["Management - Tables"],
        request=None,
        responses={200: ManagementTableReadSerializer},
    )
    def post(self, request, *args, **kwargs):
        return self.update_state(request, is_active=False)
