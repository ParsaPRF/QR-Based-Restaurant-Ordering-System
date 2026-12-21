import json
from uuid import uuid4

from django.db import transaction
from django.utils.text import slugify
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.catalog.models import Addon, Category, MenuItem, MenuItemAddon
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


class ManagementAddonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Addon
        fields = (
            "id",
            "name",
            "description",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("نام افزودنی را وارد کن.")
        return value


@extend_schema_field({
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "addon_id": {"type": "integer"},
            "price": {"type": "string"},
            "is_available": {"type": "boolean"},
            "sort_order": {"type": "integer"},
        },
        "required": ["addon_id", "price"],
    },
})
class AddonLinksInputField(serializers.Field):
    default_error_messages = {
        "invalid": "فهرست افزودنی‌ها باید یک آرایه JSON معتبر باشد."
    }

    def to_internal_value(self, data):
        if isinstance(data, str):
            try:
                data = json.loads(data)
            except (TypeError, ValueError):
                self.fail("invalid")
        if not isinstance(data, list):
            self.fail("invalid")
        return data


class ManagementMenuItemAddonInputSerializer(serializers.Serializer):
    addon_id = serializers.PrimaryKeyRelatedField(
        source="addon",
        queryset=Addon.objects.all(),
    )
    price = serializers.DecimalField(
        max_digits=12,
        decimal_places=0,
        min_value=0,
    )
    is_available = serializers.BooleanField(required=False, default=True)
    sort_order = serializers.IntegerField(required=False, min_value=0, default=0)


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
    addon_links = AddonLinksInputField(write_only=True, required=False)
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
            "addon_links",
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

    def validate_addon_links(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("فهرست افزودنی‌ها معتبر نیست.")

        nested = ManagementMenuItemAddonInputSerializer(data=value, many=True)
        nested.is_valid(raise_exception=True)
        validated_links = nested.validated_data

        addon_ids = [row["addon"].pk for row in validated_links]
        if len(addon_ids) != len(set(addon_ids)):
            raise serializers.ValidationError(
                "هر افزودنی فقط یک‌بار می‌تواند به یک غذا متصل شود."
            )
        return validated_links

    @staticmethod
    def _sync_addon_links(menu_item, addon_links):
        existing_links = {
            link.addon_id: link
            for link in MenuItemAddon.objects.select_for_update().filter(
                menu_item=menu_item
            )
        }
        submitted_addon_ids = {row["addon"].pk for row in addon_links}

        # Keep old through rows because historical OrderItemAddon records may
        # protect them. Removing a selection therefore disables the link.
        for addon_id, link in existing_links.items():
            if addon_id not in submitted_addon_ids and link.is_available:
                link.is_available = False
                link.save(update_fields=["is_available", "updated_at"])

        for row in addon_links:
            addon = row["addon"]
            link = existing_links.get(addon.pk)
            values = {
                "price": row["price"],
                "is_available": row.get("is_available", True),
                "sort_order": row.get("sort_order", 0),
            }

            if link is None:
                MenuItemAddon.objects.create(
                    menu_item=menu_item,
                    addon=addon,
                    **values,
                )
                continue

            changed_fields = []
            for field, value in values.items():
                if getattr(link, field) != value:
                    setattr(link, field, value)
                    changed_fields.append(field)
            if changed_fields:
                link.save(update_fields=[*changed_fields, "updated_at"])

    @transaction.atomic
    def create(self, validated_data):
        addon_links = validated_data.pop("addon_links", [])
        menu_item = super().create(validated_data)
        self._sync_addon_links(menu_item, addon_links)
        return menu_item

    @transaction.atomic
    def update(self, instance, validated_data):
        addon_links = validated_data.pop("addon_links", None)
        menu_item = super().update(instance, validated_data)
        if addon_links is not None:
            self._sync_addon_links(menu_item, addon_links)
        return menu_item
