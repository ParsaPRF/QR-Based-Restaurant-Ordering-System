from django.db.models import Q
from drf_spectacular.utils import extend_schema
from rest_framework import generics
from rest_framework.exceptions import ValidationError
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser

from apps.catalog.models import Addon, Category, MenuItem
from apps.identity.permissions import IsManager
from apps.management.catalog_serializers import (
    ManagementAddonSerializer,
    ManagementCategorySerializer,
    ManagementMenuItemSerializer,
)


class ManagementCatalogItemListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsManager]
    serializer_class = ManagementMenuItemSerializer
    pagination_class = None
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get_queryset(self):
        queryset = (
            MenuItem.objects.select_related("category")
            .prefetch_related(
                "addon_links__addon",
                "ingredient_links__ingredient",
            )
            .order_by("sort_order", "name", "pk")
        )

        search = self.request.query_params.get("search", "").strip()
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
                | Q(description__icontains=search)
                | Q(category__name__icontains=search)
            )

        category_id = self.request.query_params.get("category_id")
        if category_id:
            try:
                category_id = int(category_id)
            except (TypeError, ValueError):
                raise ValidationError({"category_id": "شناسه دسته‌بندی معتبر نیست."})
            queryset = queryset.filter(category_id=category_id)

        availability = self.request.query_params.get("is_available")
        if availability is not None:
            normalized = availability.strip().lower()
            if normalized not in {"true", "false"}:
                raise ValidationError(
                    {"is_available": "مقدار باید true یا false باشد."}
                )
            queryset = queryset.filter(is_available=(normalized == "true"))

        return queryset

    @extend_schema(tags=["Management - Catalog"])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(tags=["Management - Catalog"])
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class ManagementCatalogItemDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsManager]
    serializer_class = ManagementMenuItemSerializer
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    http_method_names = ["get", "put", "patch", "head", "options"]

    queryset = (
        MenuItem.objects.select_related("category")
        .prefetch_related(
            "addon_links__addon",
            "ingredient_links__ingredient",
        )
    )

    @extend_schema(tags=["Management - Catalog"])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(tags=["Management - Catalog"])
    def patch(self, request, *args, **kwargs):
        return super().patch(request, *args, **kwargs)

    @extend_schema(tags=["Management - Catalog"])
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)


class ManagementAddonListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsManager]
    serializer_class = ManagementAddonSerializer
    pagination_class = None
    queryset = Addon.objects.all().order_by("name", "pk")

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.query_params.get("search", "").strip()
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(description__icontains=search)
            )

        is_active = self.request.query_params.get("is_active")
        if is_active is not None:
            normalized = is_active.strip().lower()
            if normalized not in {"true", "false"}:
                raise ValidationError(
                    {"is_active": "مقدار باید true یا false باشد."}
                )
            queryset = queryset.filter(is_active=(normalized == "true"))
        return queryset

    @extend_schema(tags=["Management - Catalog"])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(tags=["Management - Catalog"])
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class ManagementAddonDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsManager]
    serializer_class = ManagementAddonSerializer
    http_method_names = ["get", "patch", "head", "options"]
    queryset = Addon.objects.all()

    @extend_schema(tags=["Management - Catalog"])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(tags=["Management - Catalog"])
    def patch(self, request, *args, **kwargs):
        return super().patch(request, *args, **kwargs)


class ManagementCategoryListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsManager]
    serializer_class = ManagementCategorySerializer
    pagination_class = None
    queryset = Category.objects.all().order_by("sort_order", "name", "pk")

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.query_params.get("search", "").strip()
        if search:
            queryset = queryset.filter(name__icontains=search)
        return queryset

    @extend_schema(tags=["Management - Catalog"])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(tags=["Management - Catalog"])
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class ManagementCategoryDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsManager]
    serializer_class = ManagementCategorySerializer
    http_method_names = ["get", "put", "patch", "head", "options"]
    queryset = Category.objects.all()

    @extend_schema(tags=["Management - Catalog"])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(tags=["Management - Catalog"])
    def patch(self, request, *args, **kwargs):
        return super().patch(request, *args, **kwargs)

    @extend_schema(tags=["Management - Catalog"])
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)
