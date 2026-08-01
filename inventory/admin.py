from django.contrib import admin
from .models import Inventory, InventoryLog


@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ['product', 'seller', 'quantity', 'reorder_level', 'is_low_stock', 'is_out_of_stock', 'last_restocked']
    list_filter = ['created_at']
    search_fields = ['product__name', 'seller__business_name']
    readonly_fields = ['is_low_stock', 'is_out_of_stock', 'created_at', 'updated_at']


@admin.register(InventoryLog)
class InventoryLogAdmin(admin.ModelAdmin):
    list_display = ['inventory', 'action', 'quantity', 'previous_quantity', 'new_quantity', 'created_at']
    list_filter = ['action', 'created_at']
    search_fields = ['inventory__product__name']
    readonly_fields = ['created_at']
