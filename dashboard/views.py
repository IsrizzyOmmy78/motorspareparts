from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum, Avg
from django.contrib.auth import get_user_model
from products.models import Product
from orders.models import Order
from sellers.models import Seller

User = get_user_model()


@login_required
def dashboard_view(request):
    """General dashboard view"""
    if not request.user.is_admin:
        return redirect('home')
    
    # Statistics - combined queries
    total_users = User.objects.count()
    total_sellers = Seller.objects.count()
    order_stats = Order.objects.aggregate(
        total_orders=Count('id'),
        revenue=Sum('total')
    )
    total_products = Product.objects.count()
    
    # Recent orders with user select_related
    recent_orders = Order.objects.select_related('user').order_by('-created_at')[:10]
    
    # Top sellers
    top_sellers = Seller.objects.annotate(
        product_count=Count('products', distinct=True)
    ).select_related('user').order_by('-product_count')[:5]
    
    # Low stock products
    low_stock_products = Product.objects.filter(
        quantity__lte=10, status='available'
    ).select_related('seller', 'category')[:10]
    
    context = {
        'total_users': total_users,
        'total_sellers': total_sellers,
        'total_products': total_products,
        'total_orders': order_stats['total_orders'],
        'total_revenue': order_stats['revenue'] or 0,
        'recent_orders': recent_orders,
        'top_sellers': top_sellers,
        'low_stock_products': low_stock_products,
    }
    return render(request, 'adminpanel/dashboard.html', context)
