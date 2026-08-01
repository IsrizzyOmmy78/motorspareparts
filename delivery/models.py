from django.db import models
from orders.models import Order


class Delivery(models.Model):
    """Delivery model for tracking order deliveries"""
    
    DELIVERY_METHOD_CHOICES = [
        ('motorcycle', 'Motorcycle'),
        ('car', 'Car'),
        ('tuk_tuk', 'TukTuk'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('picked_up', 'Picked Up'),
        ('in_transit', 'In Transit'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='delivery')
    delivery_method = models.CharField(max_length=20, choices=DELIVERY_METHOD_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    delivery_address = models.TextField()
    delivery_city = models.CharField(max_length=100)
    delivery_country = models.CharField(max_length=100)
    delivery_postal_code = models.CharField(max_length=20)
    recipient_name = models.CharField(max_length=200)
    recipient_phone = models.CharField(max_length=20)
    driver_name = models.CharField(max_length=200, blank=True, null=True)
    driver_phone = models.CharField(max_length=20, blank=True, null=True)
    estimated_delivery_date = models.DateTimeField(null=True, blank=True)
    actual_delivery_date = models.DateTimeField(null=True, blank=True)
    tracking_number = models.CharField(max_length=50, unique=True, blank=True, null=True)
    delivery_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'deliveries'
        verbose_name = 'Delivery'
        verbose_name_plural = 'Deliveries'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Delivery for Order {self.order.order_number} - {self.status}"
    
    def save(self, *args, **kwargs):
        if not self.tracking_number:
            import random
            import string
            tracking_number = 'TRK' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))
            while Delivery.objects.filter(tracking_number=tracking_number).exists():
                tracking_number = 'TRK' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))
            self.tracking_number = tracking_number
        super().save(*args, **kwargs)


class DeliveryTracking(models.Model):
    """Delivery tracking log"""
    
    delivery = models.ForeignKey(Delivery, on_delete=models.CASCADE, related_name='tracking_logs')
    status = models.CharField(max_length=20)
    location = models.CharField(max_length=200, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'delivery_tracking'
        verbose_name = 'Delivery Tracking'
        verbose_name_plural = 'Delivery Tracking'
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.delivery.tracking_number} - {self.status}"
