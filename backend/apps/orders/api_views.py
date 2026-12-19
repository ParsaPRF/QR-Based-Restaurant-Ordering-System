
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.orders.models import Order, OrderActivity, OrderItem
from apps.orders.permissions import IsKitchenStaff, IsServiceStaff
from apps.orders.serializers import (
    KitchenItemStatusSerializer,
    KitchenOrderSerializer,
    OrderSerializer,
)
from apps.payments.models import Payment

from django.db.models import Q

from drf_spectacular.utils import (
    OpenApiResponse,
    extend_schema,
)
def _order_queryset():
    return (
        Order.objects.select_related('customer', 'table', 'payment')
        .prefetch_related('items__addons')
    )


def _kitchen_order_queryset():
    return _order_queryset().prefetch_related('items__menu_item')


def _serialize_kitchen_order(order, request):
    return KitchenOrderSerializer(
        order,
        context={'request': request},
    ).data


class CustomerOrderListView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        operation_id="orders_customer_list",
        tags=["Orders - Customer"],
        responses={
            200: OrderSerializer(many=True),
            401: OpenApiResponse(
                description="احراز هویت انجام نشده است.",
            ),
        },
    )
    def get(self, request):
        orders = _order_queryset().filter(customer=request.user)
        return Response(OrderSerializer(orders, many=True).data)


class CustomerOrderDetailView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        operation_id="orders_customer_detail",
        tags=["Orders - Customer"],
        responses={
            200: OrderSerializer,
            401: OpenApiResponse(description="Authentication is required."),
            404: OpenApiResponse(description="Order not found for this customer."),
        },
    )
    def get(self, request, order_id):
        order = get_object_or_404(
            _order_queryset(),
            pk=order_id,
            customer=request.user,
        )
        return Response(OrderSerializer(order).data)


class KitchenOrdersView(APIView):
    permission_classes = [IsKitchenStaff]

    @extend_schema(
        operation_id="orders_kitchen_list",
        tags=["Orders - Kitchen"],
        responses={
            200: KitchenOrderSerializer(many=True),
            401: OpenApiResponse(description="Authentication is required."),
            403: OpenApiResponse(description="Kitchen staff access is required."),
        },
    )
    def get(self, request):
        today = timezone.localdate()

        orders = (
            _kitchen_order_queryset()
            .filter(payment__status=Payment.Status.SUCCESS)
            .filter(
                Q(status__in=(
                    Order.Status.QUEUED,
                    Order.Status.IN_PREPARATION,
                    Order.Status.READY,
                ))
                | Q(
                    status=Order.Status.COMPLETED,
                    delivered_at__date=today,
                )
            )
            .order_by('created_at')
        )

        return Response(
            KitchenOrderSerializer(
                orders,
                many=True,
                context={'request': request},
            ).data
        )
class KitchenItemStatusView(APIView):
    permission_classes = [IsKitchenStaff]

    @extend_schema(
        operation_id="orders_kitchen_item_update_status",
        tags=["Orders - Kitchen"],
        request=KitchenItemStatusSerializer,
        responses={
            200: KitchenOrderSerializer,
            400: OpenApiResponse(description="Invalid request data."),
            401: OpenApiResponse(description="Authentication is required."),
            403: OpenApiResponse(description="Kitchen staff access is required."),
            404: OpenApiResponse(description="Order item not found."),
            409: OpenApiResponse(description="The requested status transition is not allowed."),
        },
    )
    def patch(self, request, item_id):
        serializer = KitchenItemStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        target_status = serializer.validated_data['status']

        with transaction.atomic():
            item_ref = get_object_or_404(
                OrderItem.objects.only('order_id'),
                pk=item_id,
            )
            order = Order.objects.select_for_update().get(
                pk=item_ref.order_id
            )
            payment = Payment.objects.select_for_update().get(order=order)
            item = OrderItem.objects.select_for_update().get(
                pk=item_id,
                order=order,
            )

            if payment.status != Payment.Status.SUCCESS:
                return Response(
                    {'detail': 'Unpaid orders cannot enter kitchen preparation.'},
                    status=status.HTTP_409_CONFLICT,
                )

            allowed = {
                OrderItem.Status.QUEUED: OrderItem.Status.IN_PREPARATION,
                OrderItem.Status.IN_PREPARATION: OrderItem.Status.READY,
            }

            if target_status == item.status:
                return Response(
                    _serialize_kitchen_order(
                        _kitchen_order_queryset().get(pk=order.pk),
                        request,
                    )
                )

            if allowed.get(item.status) != target_status:
                return Response(
                    {'detail': 'Invalid item status transition.'},
                    status=status.HTTP_409_CONFLICT,
                )

            previous_item_status = item.status
            previous_order_status = order.status

            item.status = target_status
            item.save(update_fields=['status', 'updated_at'])

            OrderActivity.objects.create(
                actor=request.user,
                order=order,
                order_item=item,
                action=OrderActivity.Action.ITEM_STATUS_CHANGED,
                from_status=previous_item_status,
                to_status=target_status,
            )

            item_statuses = list(
                order.items.values_list('status', flat=True)
            )

            if item_statuses and all(
                value == OrderItem.Status.READY
                for value in item_statuses
            ):
                order.status = Order.Status.READY

                if order.ready_at is None:
                    order.ready_at = timezone.now()

            elif any(
                value == OrderItem.Status.IN_PREPARATION
                for value in item_statuses
            ):
                order.status = Order.Status.IN_PREPARATION
            else:
                order.status = Order.Status.QUEUED

            order.save(
                update_fields=['status', 'ready_at', 'updated_at']
            )

            if (
                previous_order_status != Order.Status.READY
                and order.status == Order.Status.READY
            ):
                OrderActivity.objects.create(
                    actor=request.user,
                    order=order,
                    order_item=item,
                    action=OrderActivity.Action.ORDER_READY,
                    from_status=previous_order_status,
                    to_status=Order.Status.READY,
                )

        updated_order = _kitchen_order_queryset().get(pk=order.pk)

        return Response(_serialize_kitchen_order(updated_order, request))


class ServiceReadyOrdersView(APIView):
    permission_classes = [IsServiceStaff]

    @extend_schema(
        operation_id="orders_service_ready_list",
        tags=["Orders - Service"],
        responses={
            200: KitchenOrderSerializer(many=True),
            401: OpenApiResponse(description="Authentication is required."),
            403: OpenApiResponse(description="Service staff access is required."),
        },
    )
    def get(self, request):
        orders = _kitchen_order_queryset().filter(
            status=Order.Status.READY,
            payment__status=Payment.Status.SUCCESS,
        ).order_by('ready_at', 'created_at')

        return Response(
            KitchenOrderSerializer(
                orders,
                many=True,
                context={'request': request},
            ).data
        )


class ServiceDeliveryView(APIView):
    permission_classes = [IsServiceStaff]

    @extend_schema(
        operation_id="orders_service_deliver",
        tags=["Orders - Service"],
        request=None,
        responses={
            200: KitchenOrderSerializer,
            401: OpenApiResponse(description="Authentication is required."),
            403: OpenApiResponse(description="Service staff access is required."),
            404: OpenApiResponse(description="Order not found."),
            409: OpenApiResponse(description="The order is not eligible for delivery."),
        },
    )
    def post(self, request, order_id):
        with transaction.atomic():
            order = get_object_or_404(
                Order.objects.select_for_update(),
                pk=order_id,
            )
            payment = Payment.objects.select_for_update().get(order=order)

            if order.status == Order.Status.COMPLETED:
                return Response(
                    {'detail': 'This order has already been delivered.'},
                    status=status.HTTP_409_CONFLICT,
                )

            if payment.status != Payment.Status.SUCCESS:
                return Response(
                    {'detail': 'Only paid orders can be delivered.'},
                    status=status.HTTP_409_CONFLICT,
                )

            item_statuses = list(
                order.items.values_list('status', flat=True)
            )

            if (
                order.status != Order.Status.READY
                or not item_statuses
                or any(
                    value != OrderItem.Status.READY
                    for value in item_statuses
                )
            ):
                return Response(
                    {'detail': 'All order items must be ready before delivery.'},
                    status=status.HTTP_409_CONFLICT,
                )

            previous_status = order.status

            order.status = Order.Status.COMPLETED
            order.delivered_at = timezone.now()
            order.delivered_by = request.user

            order.save(
                update_fields=[
                    'status',
                    'delivered_at',
                    'delivered_by',
                    'updated_at',
                ]
            )

            OrderActivity.objects.create(
                actor=request.user,
                order=order,
                action=OrderActivity.Action.ORDER_DELIVERED,
                from_status=previous_status,
                to_status=Order.Status.COMPLETED,
            )

        updated_order = _kitchen_order_queryset().get(pk=order.pk)

        return Response(_serialize_kitchen_order(updated_order, request))
