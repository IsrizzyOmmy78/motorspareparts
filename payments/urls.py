from django.urls import path
from . import views

urlpatterns = [
    path('process/<int:order_id>/', views.process_payment, name='process_payment'),
    path('processing/<int:order_id>/', views.payment_processing, name='payment_processing'),
    path('status/<int:order_id>/', views.payment_status_view, name='payment_status'),
    path('refresh/<int:order_id>/', views.refresh_payment_status, name='refresh_payment_status'),
    path('check-status/<int:order_id>/', views.check_payment_status_json, name='check_payment_status_json'),
    path('webhooks/azsubay-payments/', views.azsubay_webhook, name='azsubay_webhook'),
]
