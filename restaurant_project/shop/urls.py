from django.urls import path
from . import views

app_name = 'shop'

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('menu/', views.MenuView.as_view(), name='menu'),
    path('meal/<int:pk>/', views.meal_detail, name='meal_detail'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:meal_id>/', views.add_cart_view, name='add_cart'),
    path('cart/remove/<int:meal_id>/', views.cart_remove_view, name='cart_remove'),
    path('cart/update/', views.cart_update_view, name='cart_update'),
    path('checkout/', views.CheckoutView.as_view(), name='checkout'),
    path('payment/', views.PaymentView.as_view(), name='payment'),
    path('order-confirmation/', views.OrderConfirmationView.as_view(), name='order_confirmation'),
    path('register/', views.register_view, name='register'),
    path('my-orders/', views.my_orders_view, name='my_orders'),

]
