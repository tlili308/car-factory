from django.urls import path
from . import views

urlpatterns = [
    path('cart/', views.CartView.as_view(), name='cart'),
    path('cart/items/<int:item_id>/', views.CartItemUpdateView.as_view(), name='cart-item'),
    path('checkout/', views.CheckoutView.as_view(), name='checkout'),
    path('', views.OrderListView.as_view(), name='order-list'),
    path('stats/', views.OrderStatsView.as_view(), name='order-stats'),
    path('<int:pk>/', views.OrderDetailView.as_view(), name='order-detail'),
    path('<int:pk>/status/', views.UpdateOrderStatusView.as_view(), name='order-status'),
    path('<int:pk>/cancel/', views.CancelOrderView.as_view(), name='order-cancel'),
]
