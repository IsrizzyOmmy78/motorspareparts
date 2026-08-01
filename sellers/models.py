from django.db import models
from users.models import User


class Seller(models.Model):
    """Seller profile model"""
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='seller_profile')
    business_name = models.CharField(max_length=200)
    business_description = models.TextField(blank=True, null=True)
    business_license = models.CharField(max_length=100, blank=True, null=True)
    tax_id = models.CharField(max_length=100, blank=True, null=True)
    shop_address = models.TextField()
    shop_city = models.CharField(max_length=100)
    shop_country = models.CharField(max_length=100)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    total_reviews = models.IntegerField(default=0)
    total_sales = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'sellers'
        verbose_name = 'Seller'
        verbose_name_plural = 'Sellers'
    
    def __str__(self):
        return f"{self.business_name} ({self.user.username})"
    
    def update_rating(self):
        """Update seller rating based on product reviews"""
        from products.models import Product
        products = Product.objects.filter(seller=self)
        total_rating = 0
        total_count = 0
        for product in products:
            if product.rating > 0:
                total_rating += product.rating
                total_count += 1
        if total_count > 0:
            self.rating = round(total_rating / total_count, 2)
        else:
            self.rating = 0.00
        self.save()
