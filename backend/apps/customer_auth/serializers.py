from django.core.exceptions import ValidationError as DjangoValidationError

from rest_framework import serializers

from apps.identity.validators import phone_number_validator

from django.contrib.auth import get_user_model

from rest_framework.exceptions import AuthenticationFailed

from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.settings import api_settings

User = get_user_model()

class OTPRequestSerializer(serializers.Serializer):
    phone_number = serializers.CharField(
        max_length=16,
        trim_whitespace=True,
    )

    def validate_phone_number(self, value):
        # Validate the phone number using the identity app's rule.
        try:
            phone_number_validator(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.messages) from exc

        return value

class OTPVerifySerializer(serializers.Serializer):
    phone_number = serializers.CharField(
        max_length=16,
        trim_whitespace=True,
    )

    otp = serializers.CharField(
        min_length=6,
        max_length=6,
        trim_whitespace=False,
        write_only=True,
    )

    def validate_phone_number(self, value):
        # Validate the phone number using the identity app's rule.
        try:
            phone_number_validator(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.messages) from exc

        return value

    def validate_otp(self, value):
        # Accept exactly six ASCII digits.
        if not value.isascii() or not value.isdigit():
            raise serializers.ValidationError(
                "OTP must contain exactly six digits."
            )

        return value

class TokenVersionRefreshSerializer(TokenRefreshSerializer):
    """
    Refresh tokens only when their token generation matches
    the user's current token generation.
    """

    def validate(self, attrs):
        # Validate the refresh token's signature, type, and blacklist status.
        refresh = self.token_class(attrs["refresh"])

        user_id = refresh.get(api_settings.USER_ID_CLAIM)
        token_version = refresh.get("token_version")

        if user_id is None:
            raise AuthenticationFailed(
                "Refresh token is missing its user identifier."
            )

        User = get_user_model()

        # Retrieve the current token generation from the database.
        user = User.objects.filter(
            **{api_settings.USER_ID_FIELD: user_id}
        ).only("token_version").first()

        if user is None:
            raise AuthenticationFailed(
                "Refresh token belongs to an unavailable account."
            )

        # Reject tokens without a valid generation claim.
        if type(token_version) is not int:
            raise AuthenticationFailed(
                "Refresh token is missing its version."
            )

        # Reject refresh tokens issued before the latest logout-all.
        if token_version != user.token_version:
            raise AuthenticationFailed(
                "Refresh token is no longer valid."
            )

        # Continue with SimpleJWT's normal refresh and rotation process.
        return super().validate(attrs)

# OpenAPI response serializers

class DetailResponseSerializer(serializers.Serializer):
    detail = serializers.CharField()


class OTPRequestRateLimitedResponseSerializer(serializers.Serializer):
    detail = serializers.CharField()
    retry_after = serializers.IntegerField()


class OTPVerifyResponseSerializer(serializers.Serializer):
    detail = serializers.CharField()
    access = serializers.CharField()
    token_type = serializers.ChoiceField(
        choices=("Bearer",),
    )


class AccessTokenResponseSerializer(serializers.Serializer):
    access = serializers.CharField()
    token_type = serializers.ChoiceField(
        choices=("Bearer",),
    )


class StaffProfileResponseSerializer(serializers.Serializer):
    staff_role = serializers.ChoiceField(
        choices=("KITCHEN", "SERVICE", "MANAGER"),
    )
    first_name = serializers.CharField(allow_blank=True)
    last_name = serializers.CharField(allow_blank=True)