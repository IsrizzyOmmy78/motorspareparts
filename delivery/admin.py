from django.contrib import admin
from .models import Delivery, DeliveryTracking


class DeliveryTrackingInline(admin.TabularInline):
    model = DeliveryTracking
    extra = 0
    readonly_fields = ['timestamp']


@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ['order', 'tracking_number', 'delivery_method', 'status', 'estimated_delivery_date', 'created_at']
    list_filter = ['delivery_method', 'status', 'created_at']
    search_fields = ['tracking_number', 'order__order_number']
    readonly_fields = ['tracking_number', 'created_at', 'updated_at']
    inlines = [DeliveryTrackingInline]


@admin.register(DeliveryTracking)
class DeliveryTrackingAdmin(admin.ModelAdmin):
    list_display = ['delivery', 'status', 'location', 'timestamp']
    list_filter = ['status', 'timestamp']
    search_fields = ['delivery__tracking_number']
    readonly_fields = ['timestamp']
