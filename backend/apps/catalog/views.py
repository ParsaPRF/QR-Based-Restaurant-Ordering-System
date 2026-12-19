from django.db.models import Prefetch
from django.shortcuts import get_object_or_404

from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    Category,
    MenuItem,
    MenuItemAddon,
    MenuItemIngredient,
)
from .serializers import (
    CategorySerializer,
    MenuItemSerializer,
    PublicMenuSerializer,
)

from drf_spectacular.utils import OpenApiResponse, extend_schema

def get_public_menu_items():
    available_addons = (
        MenuItemAddon.objects
        .filter(
            is_available=True,
            addon__is_active=True,
        )
        .select_related("addon")
        .order_by("sort_order", "addon__name")
    )
    active_ingredients = (
        MenuItemIngredient.objects
        .filter(ingredient__is_active=True)
        .select_related("ingredient")
        .order_by("sort_order", "ingredient__name")
    )

    return (
        MenuItem.objects
        .filter(
            is_available=True,
            category__is_active=True,
        )
        .select_related("category")
        .prefetch_related(
            Prefetch(
                "addon_links",
                queryset=available_addons,
            ),
            Prefetch(
                "ingredient_links",
                queryset=active_ingredients,
            ),
        )
    )


class PublicMenuView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="catalog_public_menu_retrieve",
        tags=["Catalog"],
        responses={200: PublicMenuSerializer},
    )
    def get(self, request):
        categories = Category.objects.filter(is_active=True)
        items = get_public_menu_items()
        data = {
            "categories": CategorySerializer(categories, many=True).data,
            "items": MenuItemSerializer(
                items,
                many=True,
                context={"request": request},
            ).data,
        }
        return Response(data)


class PublicMenuItemDetailView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    @extend_schema(operation_id="catalog_public_menu_item_detail_retrieve",responses={200: MenuItemSerializer},)
    def get(self, request, pk):
        item = get_object_or_404(get_public_menu_items(), pk=pk)
        serializer = MenuItemSerializer(
            item,
            context={"request": request},
        )
        return Response(serializer.data)
