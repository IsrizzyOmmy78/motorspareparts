from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('sellers/', views.manage_sellers, name='manage_sellers'),
    path('sellers/detail/<int:seller_id>/', views.seller_detail, name='seller_detail'),
    path('sellers/toggle/<int:seller_id>/', views.toggle_seller_status, name='toggle_seller_status'),
    path('sellers/verify/<int:seller_id>/', views.verify_seller, name='verify_seller'),
    path('sellers/delete/<int:seller_id>/', views.delete_seller, name='delete_seller'),
    path('buyers/', views.manage_buyers, name='manage_buyers'),
    path('buyers/block/<int:buyer_id>/', views.block_buyer, name='block_buyer'),
    path('buyers/delete/<int:buyer_id>/', views.delete_buyer, name='delete_buyer'),
    path('products/', views.manage_products, name='manage_products'),
    path('products/approve/<int:product_id>/', views.approve_product, name='approve_product'),
    path('products/delete/<int:product_id>/', views.delete_product, name='admin_delete_product'),
    path('inventory/', views.manage_inventory, name='manage_inventory'),
    path('orders/', views.manage_orders, name='manage_orders'),
    path('orders/update/<int:order_id>/', views.update_order_status, name='update_order_status'),
    path('payments/', views.manage_payments, name='manage_payments'),
    path('payments/verify/<int:payment_id>/', views.verify_payment, name='verify_payment'),
    path('inquiries/', views.manage_inquiries, name='manage_inquiries'),
    path('inquiries/<int:inquiry_id>/', views.inquiry_detail, name='admin_inquiry_detail'),
    path('inquiries/update/<int:inquiry_id>/', views.update_inquiry_status, name='update_inquiry_status'),
    path('reports/', views.admin_reports, name='admin_reports'),
    path('settings/', views.admin_settings, name='admin_settings'),
]
