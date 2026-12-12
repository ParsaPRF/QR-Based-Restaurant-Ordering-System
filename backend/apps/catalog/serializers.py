from rest_framework import serializers

from .models import Category, MenuItem, MenuItemAddon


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
        )