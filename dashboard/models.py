from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class DashboardStats(models.Model):
    """Dashboard statistics model"""
    
    date = models.DateField(auto_now_add=True)
    total_users = models.IntegerField(default=0)
    total_sellers = models.IntegerField(default=0)
    total_products = models.IntegerField(default=0)
    total_orders = models.IntegerField(default=0)
    total_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    
    class Meta:
        db_table = 'dashboard_stats'
        verbose_name = 'Dashboard Stat'
        verbose_name_plural = 'Dashboard Stats'
        ordering = ['-date']
    
    def __str__(self):
        return f"Stats for {self.date}"
