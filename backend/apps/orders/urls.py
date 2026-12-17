from django.urls import path

from apps.orders.api_views import (
    CustomerOrderDetailView,
    CustomerOrderListView,
    KitchenItemStatusView,
    KitchenOrdersView,
    ServiceDeliveryView,
    ServiceReadyOrdersView,
)
from apps.orders.views import CheckoutView

app_name = 'orders'

urlpatterns = [
    path('checkout/', CheckoutView.as_view(), name='checkout'),

    # Kitchen
    path('kitchen/', KitchenOrdersView.as_view(), name='kitchen-orders'),
    path(
        'kitchen/items/<uuid:item_id>/status/',
        KitchenItemStatusView.as_view(),
        name='kitchen-item-status',
    ),

    # Service
    path(
        'service/ready/',
        ServiceReadyOrdersView.as_view(),
        name='service-ready-orders',
    ),
    path(
        'service/orders/<uuid:order_id>/deliver/',
        ServiceDeliveryView.as_view(),
        name='service-order-deliver',
    ),

    # Customer
    path('', CustomerOrderListView.as_view(), name='customer-order-list'),
    path(
        '<uuid:order_id>/',
        CustomerOrderDetailView.as_view(),
        name='customer-order-detail',
    ),
]