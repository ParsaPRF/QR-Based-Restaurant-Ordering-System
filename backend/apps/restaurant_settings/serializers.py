from rest_framework import serializers

from apps.restaurant_settings.models import RestaurantSettings


class PublicRestaurantInfoSerializer(serializers.ModelSerializer):
    logo = serializers.ImageField(read_only=True, allow_null=True)
    hero_image = serializers.ImageField(read_only=True, allow_null=True)
    about_image = serializers.ImageField(read_only=True, allow_null=True)

    class Meta:
        model = RestaurantSettings
        fields = (
            "restaurant_name",
            "logo",
            "tagline",
            "description",
            "about_us",
            "hero_image",
            "about_image",
            "address",
            "phone",
            "email",
            "map_url",
        )
        read_only_fields = fields
