from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from products.models import Product, Category, ProductImage
from sellers.models import Seller

User = get_user_model()


class Command(BaseCommand):
    help = 'Add a demo product for testing the full system'

    def handle(self, *args, **options):
        # Create or get a demo seller
        try:
            seller_user = User.objects.get(username='demo_seller')
            try:
                seller = seller_user.seller_profile
            except Seller.DoesNotExist:
                # User exists but no seller profile, create it
                seller = Seller.objects.create(
                    user=seller_user,
                    business_name='Demo Auto Parts Store',
                    business_description='A demo auto parts store for testing the motor spare parts trading system',
                    business_license='DEMO-12345',
                    tax_id='TAX-DEMO-001',
                    shop_address='123 Main Street, Auto District',
                    shop_city='Detroit',
                    shop_country='USA',
                    latitude=42.3314,
                    longitude=-83.0458,
                    is_active=True,
                    is_verified=True
                )
                self.stdout.write(self.style.SUCCESS('Created seller profile for existing user'))
        except User.DoesNotExist:
            # Create demo seller user
            seller_user = User.objects.create_user(
                username='demo_seller',
                email='demo@motorparts.com',
                password='demo123',
                role='seller',
                phone_number='+1234567890'
            )
            seller_user.save()
            
            # Create seller profile
            seller = Seller.objects.create(
                user=seller_user,
                business_name='Demo Auto Parts Store',
                business_description='A demo auto parts store for testing the motor spare parts trading system',
                business_license='DEMO-12345',
                tax_id='TAX-DEMO-001',
                shop_address='123 Main Street, Auto District',
                shop_city='Detroit',
                shop_country='USA',
                latitude=42.3314,
                longitude=-83.0458,
                is_active=True,
                is_verified=True
            )
            self.stdout.write(self.style.SUCCESS('Created demo seller user and profile'))
        
        # Create or get a category
        category, created = Category.objects.get_or_create(
            name='Engine Parts',
            defaults={
                'description': 'High-quality engine parts for all vehicle types',
                'icon': 'fa-cogs',
                'is_active': True
            }
        )
        
        # Create demo product
        product = Product.objects.create(
            seller=seller,
            category=category,
            name='Demo Motor Part',
            description='Demo product for testing the full system including cart, payment, delivery tracking, and Google Maps integration.',
            price=1.00,
            original_price=1.00,
            condition='new',
            status='available',
            brand='Demo Brand',
            model='DEMO-001',
            year=2024,
            part_number='DEMO-PART-001',
            compatibility='Universal fit for demo purposes',
            quantity=100,
            is_featured=True,
            is_approved=True,
            rating=5.0,
            total_reviews=1
        )
        
        # Note: Product image can be added through the admin panel or by uploading an image file
        # For this demo, the product is created without an image
        self.stdout.write(self.style.WARNING('Product created without image - you can add one through the admin panel'))
        
        self.stdout.write(self.style.SUCCESS(f'Successfully created demo product: {product.name}'))
        self.stdout.write(self.style.SUCCESS(f'Product ID: {product.id}'))
        self.stdout.write(self.style.SUCCESS(f'Seller: {seller.business_name}'))
        self.stdout.write(self.style.SUCCESS(f'Category: {category.name}'))
        self.stdout.write(self.style.SUCCESS(f'Price: TSH {product.price}'))
        self.stdout.write(self.style.SUCCESS(f'Stock: {product.quantity}'))
        
        # Instructions for demo
        self.stdout.write('\n' + '='*60)
        self.stdout.write('DEMO INSTRUCTIONS:')
        self.stdout.write('='*60)
        self.stdout.write('1. Visit the home page to see the featured product')
        self.stdout.write('2. Click on the product to view details')
        self.stdout.write('3. Add to cart (requires login - use demo_seller/demo123)')
        self.stdout.write('4. Proceed to checkout')
        self.stdout.write('5. Complete payment (payment API integration)')
        self.stdout.write('6. Track delivery (delivery tracking system)')
        self.stdout.write('7. View delivery location on map (Google Maps integration)')
        self.stdout.write('='*60)
