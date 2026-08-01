from django.contrib import admin
from .models import Seller


@admin.register(Seller)
class SellerAdmin(admin.ModelAdmin):
    list_display = ['business_name', 'user', 'rating', 'total_sales', 'is_active', 'is_verified', 'created_at']
    list_filter = ['is_active', 'is_verified', 'created_at']
    search_fields = ['business_name', 'user__username', 'user__email']
    readonly_fields = ['rating', 'total_reviews', 'total_sales', 'created_at', 'updated_at']
