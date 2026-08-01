from django.db import models
from orders.models import Order


class Payment(models.Model):
    """Payment model"""
    
    PAYMENT_METHOD_CHOICES = [
        ('mpesa', 'M-Pesa'),
        ('airtel_money', 'Airtel Money'),
        ('tigo_pesa', 'Tigo Pesa'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
        ('cancelled', 'Cancelled'),
        ('expired', 'Expired'),
        ('reversed', 'Reversed'),
        ('unknown', 'Unknown'),
    ]
    
    AZSUBAY_STATUS_MAP = {
        'pending': 'pending',
        'processing': 'processing',
        'paid': 'completed',
        'failed': 'failed',
        'cancelled': 'cancelled',
        'expired': 'expired',
        'reversed': 'reversed',
        'unknown': 'unknown',
    }
    
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    payment_method = models.CharField(max_length=50, choices=PAYMENT_METHOD_CHOICES)
    transaction_id = models.CharField(max_length=100, blank=True, null=True, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    azsubay_payment_id = models.CharField(max_length=100, blank=True, null=True, db_index=True)
    azsubay_provider = models.CharField(max_length=50, blank=True, null=True)
    azsubay_provider_order_id = models.CharField(max_length=100, blank=True, null=True)
    payment_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'payments'
        verbose_name = 'Payment'
        verbose_name_plural = 'Payments'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Payment for Order {self.order.order_number} - {self.status}"
    
    def save(self, *args, **kwargs):
        if not self.transaction_id:
            import random
            import string
            transaction_id = 'TXN' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))
            while Payment.objects.filter(transaction_id=transaction_id).exists():
                transaction_id = 'TXN' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))
            self.transaction_id = transaction_id
        super().save(*args, **kwargs)
