from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from apps.identity.models import User
from apps.identity.validators import phone_number_validator


STAFF_ROLE_CHOICES = (
    (User.StaffRole.KITCHEN, "Kitchen"),
    (User.StaffRole.SERVICE, "Service"),
)
STAFF_ROLES = tuple(value for value, _label in STAFF_ROLE_CHOICES)


class StrictInputSerializer(serializers.Serializer):
    """Reject fields outside the public contract instead of silently ignoring them."""

    def to_internal_value(self, data):
        if isinstance(data, dict):
            unknown_fields = set(data) - set(self.fields)
            if unknown_fields:
                raise serializers.ValidationError(
                    {
                        field: ["This field is not allowed."]
                        for field in sorted(unknown_fields)
                    }
                )
        return super().to_internal_value(data)


class StaffCreateSerializer(StrictInputSerializer):
    phone_number = serializers.CharField(max_length=16, trim_whitespace=True)
    first_name = serializers.CharField(max_length=150, trim_whitespace=True)
    last_name = serializers.CharField(max_length=150, trim_whitespace=True)
    staff_role = serializers.ChoiceField(choices=STAFF_ROLE_CHOICES)

    def validate_phone_number(self, value):
        try:
            phone_number_validator(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.messages) from exc
        return value

    def validate_first_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("First name is required.")
        return value

    def validate_last_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Last name is required.")
        return value


class StaffUpdateSerializer(StrictInputSerializer):
    first_name = serializers.CharField(max_length=150, required=False, trim_whitespace=True)
    last_name = serializers.CharField(max_length=150, required=False, trim_whitespace=True)
    staff_role = serializers.ChoiceField(choices=STAFF_ROLE_CHOICES, required=False)
    is_active = serializers.BooleanField(required=False)

    def validate(self, attrs):
        if not attrs:
            raise serializers.ValidationError("At least one editable field is required.")
        for field in ("first_name", "last_name"):
            if field in attrs and not attrs[field].strip():
                raise serializers.ValidationError({field: "This field cannot be blank."})
        return attrs


class StaffReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "phone_number",
            "first_name",
            "last_name",
            "staff_role",
            "is_active",
            "phone_verified_at",
            "date_joined",
        )
        read_only_fields = fields


class StaffPageResponseSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    next = serializers.URLField(allow_null=True)
    previous = serializers.URLField(allow_null=True)
    results = StaffReadSerializer(many=True)
