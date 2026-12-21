from rest_framework import serializers


class ManagementDashboardSerializer(serializers.Serializer):
    business_date = serializers.DateField(read_only=True)
    generated_at = serializers.DateTimeField(read_only=True)
    today_order_count = serializers.IntegerField(read_only=True)
    pending_payment_count = serializers.IntegerField(read_only=True)
    queued_count = serializers.IntegerField(read_only=True)
    in_preparation_count = serializers.IntegerField(read_only=True)
    ready_count = serializers.IntegerField(read_only=True)
    completed_today_count = serializers.IntegerField(read_only=True)
    active_menu_item_count = serializers.IntegerField(read_only=True)
    active_table_count = serializers.IntegerField(read_only=True)
    orders_enabled = serializers.BooleanField(read_only=True)
    opening_time = serializers.TimeField(read_only=True)
    closing_time = serializers.TimeField(read_only=True)
    timezone = serializers.CharField(read_only=True)
