from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from rest_framework import serializers

from apps.restaurant_settings.models import RestaurantSettings


IMAGE_FIELDS = ("logo", "hero_image", "about_image")


class ManagementRestaurantSettingsSerializer(serializers.ModelSerializer):
    logo = serializers.ImageField(required=False, write_only=True)
    logo_url = serializers.SerializerMethodField(read_only=True)
    clear_logo = serializers.BooleanField(required=False, write_only=True)

    hero_image = serializers.ImageField(required=False, write_only=True)
    hero_image_url = serializers.SerializerMethodField(read_only=True)
    clear_hero_image = serializers.BooleanField(required=False, write_only=True)

    about_image = serializers.ImageField(required=False, write_only=True)
    about_image_url = serializers.SerializerMethodField(read_only=True)
    clear_about_image = serializers.BooleanField(required=False, write_only=True)

    currently_accepting_orders = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = RestaurantSettings
        fields = (
            "restaurant_name",
            "tagline",
            "description",
            "about_us",
            "logo",
            "logo_url",
            "clear_logo",
            "hero_image",
            "hero_image_url",
            "clear_hero_image",
            "about_image",
            "about_image_url",
            "clear_about_image",
            "address",
            "phone",
            "email",
            "map_url",
            "opening_time",
            "closing_time",
            "orders_enabled",
            "timezone",
            "currently_accepting_orders",
            "updated_at",
        )
        read_only_fields = (
            "logo_url",
            "hero_image_url",
            "about_image_url",
            "currently_accepting_orders",
            "updated_at",
        )

    def _image_url(self, instance, field_name):
        image = getattr(instance, field_name)
        if not image:
            return None

        try:
            url = image.url
        except (ValueError, AttributeError):
            return None

        request = self.context.get("request")
        return request.build_absolute_uri(url) if request else url

    def get_logo_url(self, instance) -> str | None:
        return self._image_url(instance, "logo")

    def get_hero_image_url(self, instance) -> str | None:
        return self._image_url(instance, "hero_image")

    def get_about_image_url(self, instance) -> str | None:
        return self._image_url(instance, "about_image")

    def get_currently_accepting_orders(self, instance) -> bool:
        return instance.can_accept_new_orders()

    def validate(self, attrs):
        for field_name in IMAGE_FIELDS:
            clear_name = f"clear_{field_name}"
            if attrs.get(clear_name) and field_name in attrs:
                raise serializers.ValidationError({
                    field_name: "Upload a replacement or clear the current image, not both."
                })

        candidate = self.instance or RestaurantSettings.get_solo()
        for field_name, value in attrs.items():
            if field_name not in {
                "clear_logo",
                "clear_hero_image",
                "clear_about_image",
            }:
                setattr(candidate, field_name, value)

        try:
            candidate.clean()
        except DjangoValidationError as exc:
            if hasattr(exc, "message_dict"):
                raise serializers.ValidationError(exc.message_dict) from exc
            raise serializers.ValidationError({"non_field_errors": exc.messages}) from exc

        return attrs

    def update(self, instance, validated_data):
        old_files = {}

        for field_name in IMAGE_FIELDS:
            clear_requested = validated_data.pop(f"clear_{field_name}", False)
            replacement_uploaded = field_name in validated_data
            if clear_requested or replacement_uploaded:
                current_file = getattr(instance, field_name)
                if current_file and current_file.name:
                    old_files[field_name] = (
                        current_file.storage,
                        current_file.name,
                    )

            if clear_requested:
                setattr(instance, field_name, "")

        instance = super().update(instance, validated_data)

        for field_name, (storage, old_name) in old_files.items():
            current_file = getattr(instance, field_name)
            current_name = current_file.name if current_file else ""
            if old_name != current_name:
                transaction.on_commit(
                    lambda storage=storage, name=old_name: storage.delete(name)
                )

        return instance
