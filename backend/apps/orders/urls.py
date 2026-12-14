from django.urls import path

from apps.orders.api_views import (
    CustomerOrderDetailView,
    CustomerOrderListView,
    KitchenCompleteOrderView,
    KitchenItemStatusView,
    KitchenOrdersView,
)
from apps.orders.views import CheckoutView

app_name = 'orders'

urlpatterns = [
    path('checkout/', CheckoutView.as_view(), name='checkout'),
    path('kitchen/', KitchenOrdersView.as_view(), name='kitchen-orders'),
    path('kitchen/items/<uuid:item_id>/status/', KitchenItemStatusView.as_view(), name='kitchen-item-status'),
    path('kitchen/orders/<uuid:order_id>/complete/', KitchenCompleteOrderView.as_view(), name='kitchen-order-complete'),
    path('', CustomerOrderListView.as_view(), name='customer-order-list'),
    path('<uuid:order_id>/', CustomerOrderDetailView.as_view(), name='customer-order-detail'),
]
