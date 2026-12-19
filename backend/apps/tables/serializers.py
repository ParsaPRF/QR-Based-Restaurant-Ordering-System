from rest_framework import serializers


class QRResolveSerializer(serializers.Serializer):
    token = serializers.CharField(
        min_length=32,
        max_length=128,
        trim_whitespace=False,
    )


class ManualTableAccessSerializer(serializers.Serializer):
    table_number = serializers.CharField(
        max_length=32,
        trim_whitespace=True,
    )

    access_code = serializers.RegexField(
        regex=r"^\d{6}$",
        write_only=True,
    )


class TableSummarySerializer(serializers.Serializer):
    id = serializers.UUIDField()
    table_number = serializers.CharField()


class TableSessionSummarySerializer(serializers.Serializer):
    id = serializers.UUIDField()
    table_number = serializers.CharField(source="table.table_number")
    status = serializers.CharField()
    created_at = serializers.DateTimeField()
    expires_at = serializers.DateTimeField()
    is_valid = serializers.BooleanField()
    can_place_orders = serializers.BooleanField()

class TableSessionCreatedResponseSerializer(serializers.Serializer):
    table = TableSummarySerializer(read_only=True)
    session = TableSessionSummarySerializer(read_only=True)
    table_session_token = serializers.CharField(read_only=True)


class TableErrorResponseSerializer(serializers.Serializer):
    detail = serializers.CharField()
