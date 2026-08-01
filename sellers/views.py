from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.core.paginator import Paginator
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from users.models import User
from .models import Seller
from .forms import SellerRegistrationForm, SellerProfileForm
from products.models import Product, ProductImage
from products.forms import ProductForm
from orders.models import Order, OrderItem
from verification.sendafrica_utils import send_sendafrica_sms


@login_required
def seller_dashboard(request):
    """Seller dashboard view"""
    if not request.user.is_seller:
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')
    
    try:
        seller = request.user.seller_profile
    except Seller.DoesNotExist:
        messages.error(request, 'Seller profile not found. Please complete your profile.')
        return redirect('seller_register')
    
    # Check if seller is active
    if not seller.is_active:
        messages.error(request, 'Your seller account has been deactivated. Please contact support.')
        return redirect('home')
    
    # Show verification status
    if not seller.is_verified:
        messages.info(request, 'Your seller account is pending admin verification. You can still manage products and orders.')
    
    # Statistics - optimized queries
    try:
        total_products = Product.objects.filter(seller=seller).count()
    except Exception:
        total_products = 0
    
    try:
        total_orders = OrderItem.objects.filter(product__seller=seller).values('order').distinct().count()
    except Exception:
        total_orders = 0
    
    try:
        total_sales = OrderItem.objects.filter(product__seller=seller).aggregate(
            total=Sum('total')
        )['total'] or 0
    except Exception:
        total_sales = 0
    
    try:
        recent_products = Product.objects.filter(seller=seller).select_related('category').prefetch_related('images').order_by('-created_at')[:5]
    except Exception:
        recent_products = []
    
    context = {
        'seller': seller,
        'total_products': total_products,
        'total_orders': total_orders,
        'total_sales': total_sales,
        'recent_products': recent_products,
        'is_verified': seller.is_verified,
    }
    return render(request, 'sellers/dashboard.html', context)


def seller_register(request):
    """Seller registration view - can be used by new sellers or to complete seller profile"""
    # If already a seller with profile, redirect to dashboard
    if request.user.is_authenticated and request.user.is_seller:
        try:
            request.user.seller_profile
            return redirect('seller_dashboard')
        except:
            pass  # Continue to complete registration
    
    if request.method == 'POST':
        form = SellerRegistrationForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            # If user is already logged in (from general registration), skip user creation
            if request.user.is_authenticated:
                user = request.user
            else:
                # Create User account for new seller
                full_name = form.cleaned_data.get('full_name')
                email = form.cleaned_data.get('email')
                phone_number = form.cleaned_data.get('phone_number')
                password = form.cleaned_data.get('password')
                profile_image = form.cleaned_data.get('profile_image')
                
                # Generate username from email
                username = email.split('@')[0]
                
                # Check if username exists, append number if needed
                counter = 1
                original_username = username
                while User.objects.filter(username=username).exists():
                    username = f"{original_username}{counter}"
                    counter += 1
                
                # Create user with seller role
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    role='seller',
                    phone_number=phone_number,
                    first_name=full_name.split()[0] if full_name else '',
                    last_name=' '.join(full_name.split()[1:]) if len(full_name.split()) > 1 else '',
                )
                
                if profile_image:
                    user.profile_image = profile_image
                    user.save()
                
                # Log in the newly created user
                from django.contrib.auth import login
                login(request, user)
            
            # Update user details if editing
            if form.cleaned_data.get('full_name') and not request.user.is_authenticated:
                full_name = form.cleaned_data.get('full_name')
                phone_number = form.cleaned_data.get('phone_number')
                user.first_name = full_name.split()[0] if full_name else ''
                user.last_name = ' '.join(full_name.split()[1:]) if len(full_name.split()) > 1 else ''
                user.phone_number = phone_number
                user.save()
            
            # Create Seller profile
            try:
                seller = user.seller_profile
                # Update existing seller profile
                seller.business_name = form.cleaned_data.get('business_name')
                seller.business_description = form.cleaned_data.get('business_description')
                seller.shop_address = form.cleaned_data.get('shop_address')
                seller.shop_city = form.cleaned_data.get('shop_city')
                seller.shop_country = form.cleaned_data.get('shop_country')
                seller.latitude = form.cleaned_data.get('latitude')
                seller.longitude = form.cleaned_data.get('longitude')
                seller.is_active = True
                seller.save()
            except Seller.DoesNotExist:
                # Create new seller profile
                seller = form.save(commit=False)
                seller.user = user
                seller.is_active = True
                seller.is_verified = False  # Will be verified by admin
                seller.latitude = form.cleaned_data.get('latitude')
                seller.longitude = form.cleaned_data.get('longitude')
                seller.save()
            
            # Display personalized welcome message
            full_name = form.cleaned_data.get('full_name', user.username)
            messages.success(request, f'Welcome to the Motor Spare Parts Trading Platform, {full_name}! Your seller dashboard has been created successfully.')
            
            # Redirect directly to seller dashboard
            return redirect('seller_dashboard')
    else:
        form = SellerRegistrationForm(user=request.user)
    
    return render(request, 'sellers/register.html', {'form': form})


@login_required
def seller_profile(request):
    """Seller profile view"""
    try:
        seller = request.user.seller_profile
    except Seller.DoesNotExist:
        return redirect('seller_register')
    
    if request.method == 'POST':
        form = SellerProfileForm(request.POST, request.FILES, instance=seller)
        if form.is_valid():
            form.save()
            
            # Handle profile image upload
            if 'profile_image' in request.FILES:
                request.user.profile_image = request.FILES['profile_image']
                request.user.save()
            
            messages.success(request, 'Profile updated successfully!')
            return redirect('seller_profile')
    else:
        form = SellerProfileForm(instance=seller)
    
    context = {'form': form, 'seller': seller}
    return render(request, 'sellers/profile.html', context)


@login_required
def delete_product(request, product_id):
    """Delete product view"""
    if not request.user.is_seller:
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')
    
    try:
        seller = request.user.seller_profile
        product = Product.objects.get(id=product_id, seller=seller)
        product.delete()
        messages.success(request, 'Product deleted successfully!')
    except Product.DoesNotExist:
        messages.error(request, 'Product not found or you do not have permission to delete it.')
    
    return redirect('seller_products')


@login_required
def add_product(request):
    """Add product view"""
    if not request.user.is_seller:
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')
    
    try:
        seller = request.user.seller_profile
    except Seller.DoesNotExist:
        return redirect('seller_register')
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        images = request.FILES.getlist('images')
        if not images:
            form.add_error(None, 'Please upload at least one product image.')

        if form.is_valid():
            product = form.save(commit=False)
            product.seller = seller
            product.save()
            
            # Handle multiple image uploads
            for index, image in enumerate(images):
                ProductImage.objects.create(
                    product=product,
                    image=image,
                    is_primary=(index == 0),
                    order=index,
                )
            
            messages.success(request, 'Product added successfully!')
            return redirect('seller_products')
    else:
        form = ProductForm()
    
    return render(request, 'sellers/add_product.html', {'form': form, 'seller': seller})


@login_required
def seller_products(request):
    """Seller products view"""
    if not request.user.is_seller:
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')
    
    try:
        seller = request.user.seller_profile
    except Seller.DoesNotExist:
        return redirect('seller_register')
    
    products = Product.objects.filter(seller=seller).select_related('category').prefetch_related('images').order_by('-created_at')
    categories = Product.objects.filter(seller=seller).values_list('category__id', 'category__name').distinct()
    
    # Pagination
    paginator = Paginator(products, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'seller': seller,
        'products': page_obj,
        'categories': categories,
        'is_paginated': page_obj.has_other_pages(),
        'page_obj': page_obj,
    }
    return render(request, 'sellers/seller_products.html', context)


@login_required
def edit_product(request, product_id):
    """Edit product view"""
    if not request.user.is_seller:
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')
    
    try:
        seller = request.user.seller_profile
        product = Product.objects.get(id=product_id, seller=seller)
    except Product.DoesNotExist:
        messages.error(request, 'Product not found or you do not have permission to edit it.')
        return redirect('seller_products')
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('seller_products')
    else:
        form = ProductForm(instance=product)
    
    context = {
        'form': form,
        'product': product,
        'seller': seller,
    }
    return render(request, 'sellers/edit_product.html', context)


@login_required
def seller_inbox(request):
    """Seller inbox - messages from buyers directed to this seller"""
    if not request.user.is_seller:
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')
    
    try:
        seller = request.user.seller_profile
    except Seller.DoesNotExist:
        return redirect('seller_register')
    
    from adminpanel.models import Inquiry
    messages_list = Inquiry.objects.filter(
        recipient_seller=seller
    ).select_related('sender').order_by('-created_at')
    
    unread_count = messages_list.filter(is_read=False).count()
    
    context = {
        'messages_list': messages_list,
        'unread_count': unread_count,
        'seller': seller,
    }
    return render(request, 'sellers/inbox.html', context)


@login_required
def seller_message_detail(request, message_id):
    """View and reply to a specific message"""
    if not request.user.is_seller:
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')
    
    try:
        seller = request.user.seller_profile
    except Seller.DoesNotExist:
        return redirect('seller_register')
    
    from adminpanel.models import Inquiry, MessageReply
    message = get_object_or_404(Inquiry, id=message_id, recipient_seller=seller)
    
    if not message.is_read:
        message.is_read = True
        message.save()
    
    if request.method == 'POST':
        reply_text = request.POST.get('reply', '').strip()
        if reply_text:
            MessageReply.objects.create(
                inquiry=message,
                sender=request.user,
                sender_type='seller',
                reply=reply_text,
            )
            message.status = 'resolved'
            message.save()
            
            if message.sender:
                from notifications.views import create_notification
                create_notification(
                    user=message.sender,
                    notification_type='system',
                    title=f'Reply from {seller.business_name}',
                    message=f'Re: {message.subject}',
                    link='/inbox/'
                )
            
            messages.success(request, 'Reply sent successfully!')
            return redirect('seller_inbox')
    
    replies = message.replies.all()
    context = {
        'message': message,
        'seller': seller,
        'replies': replies,
    }
    return render(request, 'sellers/message_detail.html', context)


@login_required
def seller_orders(request):
    """Seller orders view - list all orders containing this seller's products"""
    if not request.user.is_seller:
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')

    try:
        seller = request.user.seller_profile
    except Seller.DoesNotExist:
        return redirect('seller_register')

    status_filter = request.GET.get('status', '')
    search_query = request.GET.get('search', '')

    orders = Order.objects.filter(
        items__product__seller=seller
    ).select_related('user').prefetch_related('items__product').distinct()

    if status_filter:
        orders = orders.filter(status=status_filter)

    if search_query:
        orders = orders.filter(
            Q(order_number__icontains=search_query) |
            Q(user__username__icontains=search_query) |
            Q(user__email__icontains=search_query)
        )

    orders = orders.order_by('-created_at')

    order_stats = OrderItem.objects.filter(product__seller=seller).aggregate(
        total_revenue=Sum('total'),
        total_items=Count('id'),
    )

    status_counts = OrderItem.objects.filter(product__seller=seller).values(
        'order__status'
    ).annotate(count=Count('id')).order_by('order__status')
    status_map = {item['order__status']: item['count'] for item in status_counts}

    paginator = Paginator(orders, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'seller': seller,
        'orders': page_obj,
        'status_filter': status_filter,
        'search_query': search_query,
        'total_revenue': order_stats['total_revenue'] or 0,
        'total_items_sold': order_stats['total_items'] or 0,
        'pending_count': status_map.get('pending', 0),
        'confirmed_count': status_map.get('confirmed', 0),
        'shipped_count': status_map.get('shipped', 0),
        'delivered_count': status_map.get('delivered', 0),
        'is_paginated': page_obj.has_other_pages(),
        'page_obj': page_obj,
    }
    return render(request, 'sellers/seller_orders.html', context)


@login_required
def seller_order_detail(request, order_id):
    """Seller order detail view - view details of an order containing this seller's products"""
    if not request.user.is_seller:
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')

    try:
        seller = request.user.seller_profile
    except Seller.DoesNotExist:
        return redirect('seller_register')

    order = get_object_or_404(Order, id=order_id)
    seller_items = OrderItem.objects.filter(
        order=order, product__seller=seller
    ).select_related('product')

    if not seller_items.exists():
        messages.error(request, 'This order does not contain any of your products.')
        return redirect('seller_orders')

    seller_subtotal = seller_items.aggregate(total=Sum('total'))['total'] or 0

    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status and new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save()
            messages.success(request, f'Order {order.order_number} status updated to {order.get_status_display()}.')

            # Send delivery confirmation email and SMS
            if new_status == 'delivered':
                tracking_number = ''
                try:
                    from delivery.models import Delivery
                    from datetime import datetime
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
        return redirect('seller_order_detail', order_id=order.id)

    context = {
        'seller': seller,
        'order': order,
        'seller_items': seller_items,
        'seller_subtotal': seller_subtotal,
        'status_choices': Order.STATUS_CHOICES,
    }
    return render(request, 'sellers/seller_order_detail.html', context)
