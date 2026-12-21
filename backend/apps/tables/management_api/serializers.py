from django.utils import timezone
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.tables.models import RestaurantTable


_DIGIT_TRANSLATION = str.maketrans(
    "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
    "01234567890123456789",
)


class StrictInputSerializer(serializers.Serializer):
    """Reject input fields that are outside the management API contract."""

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


def normalize_table_number(value):
    return value.strip().translate(_DIGIT_TRANSLATION)


def validate_table_number_format(value):
    value = normalize_table_number(value)
    if not value:
        raise serializers.ValidationError("شماره میز الزامی است.")
    if not value.isascii() or not value.isdigit() or not 1 <= len(value) <= 3:
        raise serializers.ValidationError(
            "شماره میز باید یک تا سه رقم باشد."
        )
    return value


class TableCreateSerializer(StrictInputSerializer):
    table_number = serializers.CharField(
        max_length=32,
        trim_whitespace=True,
    )
    access_code = serializers.RegexField(
        regex=r"^\d{6}$",
        write_only=True,
        trim_whitespace=False,
    )

    def validate_table_number(self, value):
        # Duplicate values are handled by the database unique constraint so
        # the API can consistently return HTTP 409, including race conditions.
        return validate_table_number_format(value)


class TableUpdateSerializer(StrictInputSerializer):
    table_number = serializers.CharField(
        max_length=32,
        required=False,
        trim_whitespace=True,
    )

    def validate_table_number(self, value):
        return validate_table_number_format(value)

    def validate(self, attrs):
        if not attrs:
            raise serializers.ValidationError(
                "حداقل یک فیلد قابل ویرایش را ارسال کن."
            )
        return attrs


class TableAccessCodeResetSerializer(StrictInputSerializer):
    access_code = serializers.RegexField(
        regex=r"^\d{6}$",
        write_only=True,
        trim_whitespace=False,
    )


class ManagementTableReadSerializer(serializers.ModelSerializer):
    has_qr_code = serializers.SerializerMethodField()
    qr_status = serializers.SerializerMethodField()
    qr_token_expires_at = serializers.DateTimeField(read_only=True, allow_null=True)
    has_access_code = serializers.SerializerMethodField()
    active_sessions_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = RestaurantTable
        fields = (
            "id",
            "table_number",
            "is_active",
            "deactivated_at",
            "has_qr_code",
            "qr_status",
            "qr_token_expires_at",
            "has_access_code",
            "active_sessions_count",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields

    @extend_schema_field(serializers.BooleanField)
    def get_has_qr_code(self, obj):
        return obj.has_valid_qr_token

    @extend_schema_field(
        serializers.ChoiceField(choices=("active", "expired", "inactive"))
    )
    def get_qr_status(self, obj):
        if not obj.qr_token_digest:
            return "inactive"
        if (
            not obj.qr_token_expires_at
            or obj.qr_token_expires_at <= timezone.now()
        ):
            return "expired"
        return "active"

    @extend_schema_field(serializers.BooleanField)
    def get_has_access_code(self, obj):
        return bool(obj.access_code_hash)


class ManagementTablePageSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    next = serializers.URLField(allow_null=True)
    previous = serializers.URLField(allow_null=True)
    results = ManagementTableReadSerializer(many=True)


class ManagementTableOneTimeSecretResponseSerializer(serializers.Serializer):
    table = ManagementTableReadSerializer()
    access_code = serializers.CharField(required=False)
    qr_url = serializers.CharField(required=False)
    qr_code_data_url = serializers.CharField(required=False)


class ManagementTableQRRevokeAllResponseSerializer(serializers.Serializer):
    revoked_count = serializers.IntegerField()
    revoked_at = serializers.DateTimeField()
