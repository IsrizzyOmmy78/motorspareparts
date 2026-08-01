from django.urls import path
from . import views

urlpatterns = [
    path('manage/', views.manage_inventory, name='manage_inventory'),
    path('update/<int:product_id>/', views.update_inventory, name='update_inventory'),
]
