from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.seller_dashboard, name='seller_dashboard'),
    path('register/', views.seller_register, name='seller_register'),
    path('profile/', views.seller_profile, name='seller_profile'),
    path('add-product/', views.add_product, name='add_product'),
    path('products/', views.seller_products, name='seller_products'),
    path('edit-product/<int:product_id>/', views.edit_product, name='edit_product'),
    path('delete-product/<int:product_id>/', views.delete_product, name='delete_product'),
    path('orders/', views.seller_orders, name='seller_orders'),
    path('orders/<int:order_id>/', views.seller_order_detail, name='seller_order_detail'),
    path('inbox/', views.seller_inbox, name='seller_inbox'),
    path('inbox/<int:message_id>/', views.seller_message_detail, name='seller_message_detail'),
]
