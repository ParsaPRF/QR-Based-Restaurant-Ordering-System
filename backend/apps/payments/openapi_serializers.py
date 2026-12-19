from rest_framework import serializers


class PaymentRequestResponseSerializer(serializers.Serializer):
    payment_id = serializers.UUIDField()
    order_id = serializers.UUIDField()
    attempt_number = serializers.IntegerField(min_value=1)
    payment_url = serializers.URLField()


class PaymentErrorResponseSerializer(serializers.Serializer):
    detail = serializers.CharField()
    provider_code = serializers.JSONField(required=False)
