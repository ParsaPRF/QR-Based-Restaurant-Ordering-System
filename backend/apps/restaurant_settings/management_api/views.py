from django.db import transaction
from drf_spectacular.utils import extend_schema
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.identity.permissions import IsManager
from apps.restaurant_settings.management_api.serializers import (
    ManagementRestaurantSettingsSerializer,
)
from apps.restaurant_settings.models import RestaurantSettings


class ManagementRestaurantSettingsView(APIView):
    permission_classes = [IsManager]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    @extend_schema(
        operation_id="management_settings_retrieve",
        tags=["Management - Settings"],
        responses={200: ManagementRestaurantSettingsSerializer},
    )
    def get(self, request):
        settings = RestaurantSettings.get_solo()
        serializer = ManagementRestaurantSettingsSerializer(
            settings,
            context={"request": request},
        )
        return Response(serializer.data)

    @extend_schema(
        operation_id="management_settings_partial_update",
        tags=["Management - Settings"],
        request=ManagementRestaurantSettingsSerializer,
        responses={200: ManagementRestaurantSettingsSerializer},
    )
    def patch(self, request):
        with transaction.atomic():
            settings, _ = RestaurantSettings.objects.select_for_update().get_or_create(
                pk=1
            )
            serializer = ManagementRestaurantSettingsSerializer(
                settings,
                data=request.data,
                partial=True,
                context={"request": request},
            )
            serializer.is_valid(raise_exception=True)
            settings = serializer.save()
            response_data = ManagementRestaurantSettingsSerializer(
                settings,
                context={"request": request},
            ).data

        return Response(response_data)
