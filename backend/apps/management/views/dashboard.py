from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.identity.permissions import IsManager
from apps.management.serializers import ManagementDashboardSerializer
from apps.management.services import ManagementDashboardService


class ManagementDashboardView(APIView):
    permission_classes = [IsManager]

    @extend_schema(
        operation_id="management_dashboard_retrieve",
        tags=["Management"],
        responses={200: ManagementDashboardSerializer},
    )
    def get(self, request):
        summary = ManagementDashboardService.build_summary()
        serializer = ManagementDashboardSerializer(summary)
        return Response(serializer.data)
