from django.urls import path
from . import views

urlpatterns = [
    path('track/<str:tracking_number>/', views.track_delivery, name='track_delivery'),
    path('create/<int:order_id>/', views.create_delivery, name='create_delivery'),
    path('update/<int:delivery_id>/', views.update_delivery_status, name='update_delivery_status'),
]
