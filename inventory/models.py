from django.db import models
from products.models import Product
from sellers.models import Seller


class Inventory(models.Model):
    """Inventory model for tracking product stock"""
    
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='inventory')
    seller = models.ForeignKey(Seller, on_delete=models.CASCADE, related_name='inventory')
    quantity = models.IntegerField(default=0)
    reorder_level = models.IntegerField(default=10, help_text='Minimum quantity before reordering')
    last_restocked = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'inventory'
        verbose_name = 'Inventory'
        verbose_name_plural = 'Inventory'
    
    def __str__(self):
        return f"Inventory for {self.product.name}: {self.quantity}"
    
    @property
    def is_low_stock(self):
        return self.quantity <= self.reorder_level
    
    @property
    def is_out_of_stock(self):
        return self.quantity == 0


class InventoryLog(models.Model):
    """Inventory log for tracking stock changes"""
    
    ACTION_CHOICES = [
        ('added', 'Added'),
        ('removed', 'Removed'),
        ('sold', 'Sold'),
        ('restocked', 'Restocked'),
        ('adjusted', 'Adjusted'),
    ]
    
    inventory = models.ForeignKey(Inventory, on_delete=models.CASCADE, related_name='logs')
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    quantity = models.IntegerField()
    previous_quantity = models.IntegerField()
    new_quantity = models.IntegerField()
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'inventory_logs'
        verbose_name = 'Inventory Log'
        verbose_name_plural = 'Inventory Logs'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.action} {self.quantity} - {self.inventory.product.name}"
