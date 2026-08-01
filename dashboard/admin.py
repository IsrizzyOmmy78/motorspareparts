from django.contrib import admin
from .models import DashboardStats


@admin.register(DashboardStats)
class DashboardStatsAdmin(admin.ModelAdmin):
    list_display = ['date', 'total_users', 'total_sellers', 'total_products', 'total_orders', 'total_revenue']
    list_filter = ['date']
    readonly_fields = ['date']
