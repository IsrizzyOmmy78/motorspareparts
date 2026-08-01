from django.urls import path
from . import views

urlpatterns = [
    path('seller/products/', views.seller_products, name='api_seller_products'),
    path('seller/products/add/', views.add_product, name='api_add_product'),
    path('seller/products/edit/<int:product_id>/', views.edit_product, name='api_edit_product'),
    path('seller/products/delete/<int:product_id>/', views.delete_product, name='api_delete_product'),
    path('categories/manage/', views.manage_categories, name='manage_categories'),
]
