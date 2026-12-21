from django.db.models import Q
from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import serializers, status
from rest_framework.exceptions import ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.identity.management_api.serializers import (
    STAFF_ROLES,
    StaffCreateSerializer,
    StaffPageResponseSerializer,
    StaffReadSerializer,
    StaffUpdateSerializer,
)
from apps.identity.management_api.services import (
    StaffPhoneConflict,
    create_staff_account,
    get_managed_staff_queryset,
    update_staff_account,
)
from apps.identity.permissions import IsManager


class StaffPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class StaffListCreateView(APIView):
    permission_classes = [IsAuthenticated, IsManager]
    pagination_class = StaffPagination

    @extend_schema(
        operation_id="management_staff_list",
        tags=["Management - Staff"],
        parameters=[
            OpenApiParameter("search", OpenApiTypes.STR, OpenApiParameter.QUERY),
            OpenApiParameter(
                "staff_role",
                OpenApiTypes.STR,
                OpenApiParameter.QUERY,
                enum=list(STAFF_ROLES),
            ),
            OpenApiParameter("is_active", OpenApiTypes.BOOL, OpenApiParameter.QUERY),
            OpenApiParameter("page", OpenApiTypes.INT, OpenApiParameter.QUERY),
            OpenApiParameter("page_size", OpenApiTypes.INT, OpenApiParameter.QUERY),
        ],
        responses={200: StaffPageResponseSerializer},
    )
    def get(self, request):
        queryset = get_managed_staff_queryset()

        search = request.query_params.get("search", "").strip()
        if search:
            queryset = queryset.filter(
                Q(phone_number__icontains=search)
                | Q(first_name__icontains=search)
                | Q(last_name__icontains=search)
            )

        role = request.query_params.get("staff_role")
        if role:
            if role not in STAFF_ROLES:
                raise ValidationError({"staff_role": "Unsupported staff role."})
            queryset = queryset.filter(staff_role=role)

        is_active = request.query_params.get("is_active")
        if is_active is not None:
            normalized = is_active.strip().lower()
            if normalized not in ("true", "false"):
                raise ValidationError({"is_active": "Use true or false."})
            queryset = queryset.filter(is_active=(normalized == "true"))

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(queryset, request, view=self)
        serializer = StaffReadSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    @extend_schema(
        operation_id="management_staff_create",
        tags=["Management - Staff"],
        request=StaffCreateSerializer,
        responses={201: StaffReadSerializer},
    )
    def post(self, request):
        serializer = StaffCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            staff_user = create_staff_account(**serializer.validated_data)
        except StaffPhoneConflict:
            return Response(
                {"detail": "This phone number is already registered."},
                status=status.HTTP_409_CONFLICT,
            )

        return Response(
            StaffReadSerializer(staff_user).data,
            status=status.HTTP_201_CREATED,
        )


class StaffDetailView(APIView):
    permission_classes = [IsAuthenticated, IsManager]

    def get_staff_user(self, user_id):
        return get_object_or_404(get_managed_staff_queryset(), pk=user_id)

    @extend_schema(
        operation_id="management_staff_retrieve",
        tags=["Management - Staff"],
        responses={200: StaffReadSerializer},
    )
    def get(self, request, user_id):
        staff_user = self.get_staff_user(user_id)
        return Response(StaffReadSerializer(staff_user).data)

    @extend_schema(
        operation_id="management_staff_partial_update",
        tags=["Management - Staff"],
        request=StaffUpdateSerializer,
        responses={200: StaffReadSerializer},
    )
    def patch(self, request, user_id):
        staff_user = self.get_staff_user(user_id)
        serializer = StaffUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        staff_user = update_staff_account(
            staff_user_id=staff_user.pk,
            changes=serializer.validated_data,
        )
        return Response(StaffReadSerializer(staff_user).data)
