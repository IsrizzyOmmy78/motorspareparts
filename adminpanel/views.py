from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db.models import Count, Sum, Q, Avg, F
from django.utils import timezone
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from datetime import timedelta, datetime
from sellers.models import Seller
from products.models import Product, Category
from orders.models import Order, OrderItem
from payments.models import Payment
from verification.sendafrica_utils import send_sendafrica_sms
from .models import Inquiry, MessageReply

User = get_user_model()


@login_required
def admin_dashboard(request):
    """Admin dashboard view with comprehensive statistics"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    # Combined statistics queries (reduced from 12 to 4)
    total_users = User.objects.count()
    total_sellers = Seller.objects.count()
    product_stats = Product.objects.aggregate(
        total=Count('id'),
        available=Count('id', filter=Q(status='available', quantity__gt=0)),
        out_of_stock=Count('id', filter=Q(quantity=0))
    )
    order_stats = Order.objects.aggregate(
        total_orders=Count('id'),
        pending=Count('id', filter=Q(status='pending')),
        completed=Count('id', filter=Q(status__in=['delivered', 'confirmed'])),
        revenue=Sum('total', filter=Q(status__in=['delivered', 'confirmed']))
    )
    pending_payments = Payment.objects.filter(status='pending').count()
    unread_inquiries = Inquiry.objects.filter(is_read=False).count()
    
    # Recent activity with select_related to avoid N+1
    recent_orders = Order.objects.select_related('user').order_by('-created_at')[:10]
    recent_sellers = Seller.objects.select_related('user').order_by('-created_at')[:5]
    recent_products = Product.objects.select_related('seller', 'category').order_by('-created_at')[:5]
    pending_inquiries = Inquiry.objects.filter(status='pending')[:5]
    
    # Monthly sales data (last 6 months) - single query instead of loop
    six_months_ago = timezone.now() - timedelta(days=180)
    monthly_data = Order.objects.filter(
        created_at__gte=six_months_ago,
        status__in=['delivered', 'confirmed']
    ).annotate(
        month=Count('id')
    ).values('created_at__month').annotate(
        revenue=Sum('total')
    ).order_by('created_at__month')
    
    # Build monthly_sales list for template compatibility
    month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    monthly_sales = []
    data_map = {item['created_at__month']: item['revenue'] for item in monthly_data}
    now = timezone.now()
    for i in range(5, -1, -1):
        month_date = now - timedelta(days=30 * i)
        monthly_sales.append({
            'month': month_names[month_date.month - 1],
            'revenue': data_map.get(month_date.month, 0)
        })
    
    # Product category distribution
    category_stats = Product.objects.values('category__name').annotate(
        count=Count('id')
    ).order_by('-count')[:5]
    
    context = {
        'total_users': total_users,
        'total_buyers': User.objects.filter(role='buyer').count(),
        'total_sellers': total_sellers,
        'total_products': product_stats['total'],
        'available_products': product_stats['available'],
        'out_of_stock_products': product_stats['out_of_stock'],
        'total_orders': order_stats['total_orders'],
        'pending_orders': order_stats['pending'],
        'completed_orders': order_stats['completed'],
        'total_revenue': order_stats['revenue'] or 0,
        'pending_payments': pending_payments,
        'unread_inquiries': unread_inquiries,
        'recent_orders': recent_orders,
        'recent_sellers': recent_sellers,
        'recent_products': recent_products,
        'pending_inquiries': pending_inquiries,
        'monthly_sales': monthly_sales,
        'category_stats': category_stats,
    }
    return render(request, 'adminpanel/dashboard.html', context)


@login_required
def manage_sellers(request):
    """Manage sellers view with search and filter"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    
    sellers = Seller.objects.select_related('user').all()
    
    if search_query:
        sellers = sellers.filter(
            Q(business_name__icontains=search_query) |
            Q(user__email__icontains=search_query) |
            Q(user__phone_number__icontains=search_query)
        )
    
    if status_filter:
        if status_filter == 'active':
            sellers = sellers.filter(is_active=True)
        elif status_filter == 'inactive':
            sellers = sellers.filter(is_active=False)
        elif status_filter == 'verified':
            sellers = sellers.filter(is_verified=True)
        elif status_filter == 'unverified':
            sellers = sellers.filter(is_verified=False)
    
    sellers = sellers.order_by('-created_at')
    
    context = {
        'sellers': sellers,
        'search_query': search_query,
        'status_filter': status_filter,
    }
    return render(request, 'adminpanel/sellers.html', context)


@login_required
def seller_detail(request, seller_id):
    """View seller details"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    seller = get_object_or_404(Seller, id=seller_id)
    seller_products = Product.objects.filter(seller=seller).select_related('category')
    seller_orders = Order.objects.filter(items__product__seller=seller).select_related('user').distinct()
    
    context = {
        'seller': seller,
        'seller_products': seller_products,
        'seller_orders': seller_orders,
    }
    return render(request, 'adminpanel/seller_detail.html', context)


@login_required
def toggle_seller_status(request, seller_id):
    """Toggle seller active status"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    seller = get_object_or_404(Seller, id=seller_id)
    seller.is_active = not seller.is_active
    seller.save()
    
    messages.success(request, f'Seller {seller.business_name} {"activated" if seller.is_active else "deactivated"}.')
    return redirect('manage_sellers')


@login_required
def verify_seller(request, seller_id):
    """Verify seller account"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    seller = get_object_or_404(Seller, id=seller_id)
    seller.is_verified = not seller.is_verified
    seller.save()
    
    messages.success(request, f'Seller {seller.business_name} {"verified" if seller.is_verified else "unverified"}.')
    return redirect('manage_sellers')


@login_required
def delete_seller(request, seller_id):
    """Delete seller account"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    seller = get_object_or_404(Seller, id=seller_id)
    seller_name = seller.business_name
    seller.delete()
    
    messages.success(request, f'Seller {seller_name} has been deleted.')
    return redirect('manage_sellers')


@login_required
def manage_buyers(request):
    """Manage buyers view"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    search_query = request.GET.get('search', '')
    
    buyers = User.objects.filter(role='buyer')
    
    if search_query:
        buyers = buyers.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone_number__icontains=search_query)
        )
    
    buyers = buyers.order_by('-date_joined')
    
    context = {
        'buyers': buyers,
        'search_query': search_query,
    }
    return render(request, 'adminpanel/buyers.html', context)


@login_required
def block_buyer(request, buyer_id):
    """Block buyer account"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    buyer = get_object_or_404(User, id=buyer_id, role='buyer')
    buyer.is_active = not buyer.is_active
    buyer.save()
    
    messages.success(request, f'Buyer {buyer.username} {"blocked" if not buyer.is_active else "unblocked"}.')
    return redirect('manage_buyers')


@login_required
def delete_buyer(request, buyer_id):
    """Delete buyer account"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    buyer = get_object_or_404(User, id=buyer_id, role='buyer')
    buyer_name = buyer.username
    buyer.delete()
    
    messages.success(request, f'Buyer {buyer_name} has been deleted.')
    return redirect('manage_buyers')


@login_required
def manage_products(request):
    """Manage products view with approval system"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    category_filter = request.GET.get('category', '')
    
    products = Product.objects.select_related('seller', 'category').all()
    
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(seller__business_name__icontains=search_query) |
            Q(part_number__icontains=search_query)
        )
    
    if status_filter:
        if status_filter == 'pending':
            products = products.filter(is_approved=False)
        elif status_filter == 'approved':
            products = products.filter(is_approved=True)
        elif status_filter == 'available':
            products = products.filter(status='available')
        elif status_filter == 'out_of_stock':
            products = products.filter(quantity=0)
    
    if category_filter:
        products = products.filter(category_id=category_filter)
    
    products = products.order_by('-created_at')
    categories = Category.objects.all()
    
    context = {
        'products': products,
        'categories': categories,
        'search_query': search_query,
        'status_filter': status_filter,
        'category_filter': category_filter,
    }
    return render(request, 'adminpanel/products.html', context)


@login_required
def approve_product(request, product_id):
    """Approve product"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    product = get_object_or_404(Product, id=product_id)
    product.is_approved = not product.is_approved
    product.save()
    
    messages.success(request, f'Product {product.name} {"approved" if product.is_approved else "unapproved"}.')
    return redirect('manage_products')


@login_required
def delete_product(request, product_id):
    """Delete product"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    product = get_object_or_404(Product, id=product_id)
    product_name = product.name
    product.delete()
    
    messages.success(request, f'Product {product_name} has been deleted.')
    return redirect('manage_products')


@login_required
def manage_inventory(request):
    """Inventory management view"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    low_stock_threshold = 10
    low_stock_products = Product.objects.filter(quantity__lte=low_stock_threshold, quantity__gt=0).select_related('seller', 'category')
    out_of_stock_products = Product.objects.filter(quantity=0).select_related('seller', 'category')
    
    context = {
        'low_stock_products': low_stock_products,
        'out_of_stock_products': out_of_stock_products,
        'low_stock_threshold': low_stock_threshold,
    }
    return render(request, 'adminpanel/inventory.html', context)


@login_required
def manage_orders(request):
    """Manage orders view with status management"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    status_filter = request.GET.get('status', '')
    
    orders = Order.objects.all()
    
    if status_filter:
        orders = orders.filter(status=status_filter)
    
    orders = orders.select_related('user').prefetch_related('items').order_by('-created_at')
    
    context = {
        'orders': orders,
        'status_filter': status_filter,
    }
    return render(request, 'adminpanel/orders.html', context)


@login_required
def update_order_status(request, order_id):
    """Update order status"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    order = get_object_or_404(Order, id=order_id)
    new_status = request.POST.get('status')
    
    if new_status:
        order.status = new_status
        order.save()
        messages.success(request, f'Order {order.order_number} status updated to {new_status}.')

        # Send delivery confirmation email and SMS
        if new_status == 'delivered':
            tracking_number = ''
            try:
                from delivery.models import Delivery
                try:
                    delivery = Delivery.objects.get(order=order)
                    tracking_number = delivery.tracking_number
                except Delivery.DoesNotExist:
                    pass

                email_subject = f'Order Delivered - {order.order_number}'
                email_plain = (
                    f'Hi {order.user.username},\n\n'
                    f'Great news! Your order {order.order_number} has been delivered.\n\n'
                    f'Tracking Number: {tracking_number or "N/A"}\n'
                    f'Delivered On: {datetime.now().strftime("%B %d, %Y %H:%M")}\n'
                    f'Total: ${order.total}\n\n'
                    f'Thank you for choosing Motor Spare Parts!'
                )
                email_html = render_to_string('emails/delivery_confirmation.html', {
                    'user': order.user,
                    'order': order,
                    'delivered_at': datetime.now(),
                    'tracking_number': tracking_number,
                })
                send_mail(
                    email_subject,
                    email_plain,
                    settings.DEFAULT_FROM_EMAIL,
                    [order.user.email],
                    html_message=email_html,
                    fail_silently=True,
                )
            except Exception:
                pass

            if order.user.phone_number:
                sms_message = (
                    f'Order Delivered!\n'
                    f'Order: {order.order_number}\n'
                    f'Tracking: {tracking_number or "N/A"}\n'
                    f'Thank you for choosing Motor Spare Parts.'
                )
                send_sendafrica_sms(order.user.phone_number, sms_message)

    return redirect('manage_orders')


@login_required
def manage_payments(request):
    """Manage payments view"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    status_filter = request.GET.get('status', '')
    
    payments = Payment.objects.all()
    
    if status_filter:
        payments = payments.filter(status=status_filter)
    
    payments = payments.select_related('order', 'order__user').order_by('-created_at')
    
    context = {
        'payments': payments,
        'status_filter': status_filter,
    }
    return render(request, 'adminpanel/payments.html', context)


@login_required
def verify_payment(request, payment_id):
    """Verify payment"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    payment = get_object_or_404(Payment, id=payment_id)
    payment.status = 'completed'
    payment.save()
    
    # Update order status
    payment.order.status = 'confirmed'
    payment.order.save()
    
    messages.success(request, f'Payment {payment.transaction_id} has been verified.')
    return redirect('manage_payments')


@login_required
def manage_inquiries(request):
    """Manage inquiries view - inbox for admin"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    status_filter = request.GET.get('status', '')
    type_filter = request.GET.get('type', '')
    
    inquiries = Inquiry.objects.order_by('-created_at')
    
    if status_filter:
        inquiries = inquiries.filter(status=status_filter)
    if type_filter:
        inquiries = inquiries.filter(recipient_type=type_filter)
    
    inquiries = inquiries.order_by('-created_at')
    unread_count = Inquiry.objects.filter(is_read=False).count()
    
    context = {
        'inquiries': inquiries,
        'status_filter': status_filter,
        'type_filter': type_filter,
        'unread_count': unread_count,
    }
    return render(request, 'adminpanel/inquiries.html', context)


@login_required
def inquiry_detail(request, inquiry_id):
    """View and reply to a specific inquiry"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    inquiry = get_object_or_404(Inquiry, id=inquiry_id)
    
    if not inquiry.is_read:
        inquiry.is_read = True
        inquiry.save()
    
    if request.method == 'POST':
        reply_text = request.POST.get('reply', '').strip()
        if reply_text:
            MessageReply.objects.create(
                inquiry=inquiry,
                sender=request.user,
                sender_type='admin',
                reply=reply_text,
            )
            inquiry.status = 'resolved'
            inquiry.save()
            
            if inquiry.sender:
                from notifications.views import create_notification
                create_notification(
                    user=inquiry.sender,
                    notification_type='system',
                    title='Admin Reply to Your Message',
                    message=f'Re: {inquiry.subject}',
                    link='/inbox/'
                )
            
            messages.success(request, 'Reply sent successfully!')
            return redirect('manage_inquiries')
    
    replies = inquiry.replies.all()
    context = {'inquiry': inquiry, 'replies': replies}
    return render(request, 'adminpanel/inquiry_detail.html', context)


@login_required
def update_inquiry_status(request, inquiry_id):
    """Update inquiry status"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    inquiry = get_object_or_404(Inquiry, id=inquiry_id)
    new_status = request.POST.get('status')
    
    if new_status:
        inquiry.status = new_status
        inquiry.save()
        messages.success(request, f'Inquiry status updated to {new_status}.')
    
    return redirect('manage_inquiries')


@login_required
def admin_reports(request):
    """Reports and analytics view"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    # Sales report
    sales_data = Order.objects.filter(status__in=['delivered', 'confirmed']).values('created_at__month').annotate(
        total_sales=Sum('total'),
        order_count=Count('id')
    ).order_by('created_at__month')
    
    # Top sellers - count products per seller
    top_sellers = Seller.objects.annotate(
        product_count=Count('products', distinct=True)
    ).order_by('-product_count')[:10]
    
    # Top products - count order items per product
    top_products = Product.objects.annotate(
        order_count=Count('orderitem', distinct=True)
    ).order_by('-order_count')[:10]
    
    context = {
        'sales_data': sales_data,
        'top_sellers': top_sellers,
        'top_products': top_products,
    }
    return render(request, 'adminpanel/reports.html', context)


@login_required
def admin_settings(request):
    """Admin settings view"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    context = {}
    return render(request, 'adminpanel/settings.html', context)
