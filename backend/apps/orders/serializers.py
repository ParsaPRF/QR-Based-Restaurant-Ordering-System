
from rest_framework import serializers

from apps.orders.models import Order, OrderItem, OrderItemAddon
from apps.payments.models import Payment


class CheckoutAddonInputSerializer(serializers.Serializer):
    addon_id = serializers.IntegerField(min_value=1)
    quantity = serializers.IntegerField(min_value=1)


class CheckoutItemInputSerializer(serializers.Serializer):
    menu_item_id = serializers.IntegerField(min_value=1)
    quantity = serializers.IntegerField(min_value=1)
    addons = CheckoutAddonInputSerializer(many=True, required=False, allow_empty=True)

    def validate_addons(self, addons):
        addon_ids = [addon['addon_id'] for addon in addons]
        if len(addon_ids) != len(set(addon_ids)):
            raise serializers.ValidationError(
                'An add-on can appear only once in an item configuration.'
            )
        return addons


class CheckoutInputSerializer(serializers.Serializer):
    items = CheckoutItemInputSerializer(many=True, allow_empty=False)
    customer_note = serializers.CharField(required=False, allow_blank=True, max_length=2000)


class OrderItemAddonSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItemAddon
        fields = (
            'addon_name_snapshot',
            'unit_price_snapshot',
            'quantity',
            'line_total',
        )


class OrderItemSerializer(serializers.ModelSerializer):
    addons = OrderItemAddonSerializer(many=True, read_only=True)

    class Meta:
        model = OrderItem
        fields = (
            'id',
            'menu_item',
            'food_name_snapshot',
            'unit_price_snapshot',
            'quantity',
            'line_total',
            'special_instructions',
            'status',
            'addons',
        )


class OrderSerializer(serializers.ModelSerializer):
    table_number = serializers.CharField(source='table.table_number', read_only=True)
    items = OrderItemSerializer(many=True, read_only=True)
    payment_id = serializers.UUIDField(source='payment.id', read_only=True)
    payment_status = serializers.CharField(source='payment.status', read_only=True)

    class Meta:
        model = Order
        fields = (
            'id',
            'table_number',
            'status',
            'subtotal',
            'total',
            'currency',
            'customer_note',
            'created_at',
            'items',
            'payment_id',
            'payment_status',
        )


class KitchenOrderItemSerializer(OrderItemSerializer):
    image_url = serializers.ImageField(
        source='menu_item.image',
        read_only=True,
        allow_null=True,
    )

    class Meta(OrderItemSerializer.Meta):
        fields = (*OrderItemSerializer.Meta.fields, 'image_url')


class KitchenOrderSerializer(OrderSerializer):
    customer_id = serializers.IntegerField(read_only=True)
    ready_at = serializers.DateTimeField(read_only=True, allow_null=True)
    delivered_at = serializers.DateTimeField(read_only=True, allow_null=True)

    items = KitchenOrderItemSerializer(many=True, read_only=True)

    class Meta(OrderSerializer.Meta):
        fields = (
            *OrderSerializer.Meta.fields,
            'customer_id',
            'ready_at',
            'delivered_at',
        )

class PaymentSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ('id', 'status', 'amount', 'currency')

class CheckoutResponseSerializer(serializers.Serializer):
    order = OrderSerializer(read_only=True)
    payment = PaymentSummarySerializer(read_only=True)


class OrderErrorResponseSerializer(serializers.Serializer):
    detail = serializers.CharField()
    code = serializers.CharField(required=False)

class KitchenItemStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=OrderItem.Status.choices)
