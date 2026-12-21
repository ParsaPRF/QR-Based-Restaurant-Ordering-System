from uuid import uuid4

from django.utils.text import slugify
from rest_framework import serializers

from apps.catalog.models import Category, MenuItem
from apps.catalog.serializers import (
    MenuItemAddonSerializer,
    MenuItemIngredientSerializer,
)


class ManagementCategorySerializer(serializers.ModelSerializer):
    slug = serializers.SlugField(required=False, allow_blank=True)

    class Meta:
        model = Category
        fields = (
            "id",
            "name",
            "slug",
            "icon",
            "is_active",
            "sort_order",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def _build_unique_slug(self, name):
        base = slugify(name) or "category"
        candidate = base[:80]
        if not Category.objects.filter(slug=candidate).exists():
            return candidate

        # Persian names may not produce an ASCII slug. The suffix also keeps
        # generated slugs unique when two categories share the same name.
        while True:
            candidate = f"{base[:80]}-{uuid4().hex[:8]}"
            if not Category.objects.filter(slug=candidate).exists():
                return candidate

    def create(self, validated_data):
        slug = validated_data.get("slug")
        if not slug:
            validated_data["slug"] = self._build_unique_slug(
                validated_data["name"]
            )
        return super().create(validated_data)

    def update(self, instance, validated_data):
        slug = validated_data.get("slug")
        if slug == "":
            validated_data["slug"] = self._build_unique_slug(
                validated_data.get("name", instance.name)
            )
        return super().update(instance, validated_data)


class ManagementMenuItemSerializer(serializers.ModelSerializer):
    category_id = serializers.PrimaryKeyRelatedField(
        source="category",
        queryset=Category.objects.all(),
    )
    category_name = serializers.CharField(source="category.name", read_only=True)
    image = serializers.ImageField(required=False, allow_null=True, write_only=True)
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
            "category_id",
            "category_name",
            "name",
            "description",
            "price",
            "image",
            "image_url",
            "is_available",
            "sort_order",
            "addons",
            "ingredients",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "category_name",
            "image_url",
            "addons",
            "ingredients",
            "created_at",
            "updated_at",
        )

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("قیمت نمی‌تواند منفی باشد.")
        return value
