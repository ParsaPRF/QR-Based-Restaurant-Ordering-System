from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.restaurant_settings.models import RestaurantSettings
from apps.restaurant_settings.serializers import PublicRestaurantInfoSerializer


class PublicRestaurantInfoView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        restaurant = RestaurantSettings.get_solo()
        serializer = PublicRestaurantInfoSerializer(
            restaurant,
            context={"request": request},
        )
        return Response(serializer.data)
