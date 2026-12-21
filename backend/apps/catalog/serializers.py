from rest_framework import serializers

from .models import (
    Category,
    MenuItem,
    MenuItemAddon,
    MenuItemIngredient,
)


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = (
            "id",
            "name",
            "slug",
            "icon",
            "is_active",
        )


class MenuItemAddonSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(
        source="addon_id",
        read_only=True,
    )
    name = serializers.CharField(
        source="addon.name",
        read_only=True,
    )

    class Meta:
        model = MenuItemAddon
        fields = (
            "id",
            "name",
            "price",
            "is_available",
            "sort_order",
        )


class MenuItemIngredientSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(
        source="ingredient_id",
        read_only=True,
    )
    name = serializers.CharField(
        source="ingredient.name",
        read_only=True,
    )
    slug = serializers.SlugField(
        source="ingredient.slug",
        read_only=True,
    )
    description = serializers.CharField(
        source="ingredient.description",
        read_only=True,
    )
    image_url = serializers.ImageField(
        source="ingredient.image",
        read_only=True,
        allow_null=True,
    )

    class Meta:
        model = MenuItemIngredient
        fields = (
            "id",
            "name",
            "slug",
            "description",
            "image_url",
            "quantity",
            "unit",
            "is_optional",
        )


class MenuItemSerializer(serializers.ModelSerializer):
    category_id = serializers.IntegerField(read_only=True)
    image_url = serializers.ImageField(
        source="image",
        read_only=True,
        allow_null=True,
    )
    addons = MenuItemAddonSerializer(
        source="addon_links",
        many=True,
        read_only=True,
    )
    ingredients = MenuItemIngredientSerializer(
        source="ingredient_links",
        many=True,
        read_only=True,
    )

    class Meta:
        model = MenuItem
        fields = (
            "id",
            "name",
            "description",
            "category_id",
            "price",
            "image_url",
            "is_available",
            "addons",
            "ingredients",
        )

class PublicMenuSerializer(serializers.Serializer):
    categories = CategorySerializer(many=True)
    items = MenuItemSerializer(many=True)