from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework import status
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.orders.models import Order, OrderItem
from apps.orders.serializers import KitchenItemStatusSerializer, OrderSerializer
from apps.payments.models import Payment


def _order_queryset():
    return (
        Order.objects.select_related('customer', 'table', 'payment')
        .prefetch_related('items__addons')
    )


class CustomerOrderListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        orders = _order_queryset().filter(customer=request.user)
        return Response(OrderSerializer(orders, many=True).data)


class CustomerOrderDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, order_id):
        order = get_object_or_404(
            _order_queryset(),
            pk=order_id,
            customer=request.user,
        )
        return Response(OrderSerializer(order).data)


class KitchenOrdersView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        orders = _order_queryset().filter(
            status__in=(Order.Status.QUEUED, Order.Status.IN_PREPARATION, Order.Status.READY),
            payment__status=Payment.Status.SUCCESS,
        )
        return Response(OrderSerializer(orders, many=True).data)


class KitchenItemStatusView(APIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, item_id):
        serializer = KitchenItemStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        target_status = serializer.validated_data['status']

        with transaction.atomic():
            item_ref = get_object_or_404(
                OrderItem.objects.only('order_id'),
                pk=item_id,
            )
            order = Order.objects.select_for_update().get(pk=item_ref.order_id)
            payment = Payment.objects.select_for_update().get(order=order)
            item = OrderItem.objects.select_for_update().get(pk=item_id, order=order)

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
                return Response(OrderSerializer(_order_queryset().get(pk=order.pk)).data)
            if allowed.get(item.status) != target_status:
                return Response(
                    {'detail': 'Invalid item status transition.'},
                    status=status.HTTP_409_CONFLICT,
                )

            item.status = target_status
            item.save(update_fields=['status', 'updated_at'])

            item_statuses = list(order.items.values_list('status', flat=True))
            if item_statuses and all(value == OrderItem.Status.READY for value in item_statuses):
                order.status = Order.Status.READY
            elif any(value == OrderItem.Status.IN_PREPARATION for value in item_statuses):
                order.status = Order.Status.IN_PREPARATION
            else:
                order.status = Order.Status.QUEUED
            order.save(update_fields=['status', 'updated_at'])

        return Response(OrderSerializer(_order_queryset().get(pk=order.pk)).data)


class KitchenCompleteOrderView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, order_id):
        with transaction.atomic():
            order = get_object_or_404(
                Order.objects.select_for_update(),
                pk=order_id,
            )
            payment = Payment.objects.select_for_update().get(order=order)
            if payment.status != Payment.Status.SUCCESS:
                return Response(
                    {'detail': 'Only paid orders can be completed.'},
                    status=status.HTTP_409_CONFLICT,
                )
            if order.status != Order.Status.READY:
                return Response(
                    {'detail': 'All order items must be ready before completion.'},
                    status=status.HTTP_409_CONFLICT,
                )
            order.status = Order.Status.COMPLETED
            order.save(update_fields=['status', 'updated_at'])

        return Response(OrderSerializer(_order_queryset().get(pk=order.pk)).data)
