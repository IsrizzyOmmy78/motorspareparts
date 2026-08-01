from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db.models import Q, Count, Avg
from django.contrib import messages
from products.models import Product, Category
from orders.models import Cart, CartItem, Order
from .models import Wishlist, WishlistItem, RecentlyViewed


def explore(request):
    """Explore page view with animated introduction"""
    return render(request, 'buyers/explore.html')


def home(request):
    """Homepage view"""
    featured_products = Product.objects.filter(
        is_featured=True, is_approved=True, status='available'
    ).select_related('seller', 'category').prefetch_related('images')[:8]
    categories = Category.objects.filter(is_active=True)
    recent_products = Product.objects.filter(
        is_approved=True, status='available'
    ).select_related('seller', 'category').prefetch_related('images').order_by('-created_at')[:8]
    
    context = {
        'featured_products': featured_products,
        'categories': categories,
        'recent_products': recent_products,
    }
    return render(request, 'buyers/home.html', context)


def catalog(request):
    """Product catalog view"""
    products = Product.objects.filter(
        is_approved=True, status='available'
    ).select_related('seller', 'category').prefetch_related('images')
    categories = Category.objects.filter(is_active=True)

    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(brand__icontains=search_query) |
            Q(model__icontains=search_query)
        )

    # Category filter
    category_slug = request.GET.get('category', '').strip()
    if category_slug:
        products = products.filter(category__name__iexact=category_slug)

    # Sorting
    sort_by = request.GET.get('sort', 'newest')
    if sort_by == 'price_low':
        products = products.order_by('price')
    elif sort_by == 'price_high':
        products = products.order_by('-price')
    elif sort_by == 'rating':
        products = products.order_by('-rating')
    else:
        products = products.order_by('-created_at')

    # Pagination
    from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
    paginator = Paginator(products, 12)  # 12 products per page
    page = request.GET.get('page', 1)

    try:
        products = paginator.page(page)
    except PageNotAnInteger:
        products = paginator.page(1)
    except EmptyPage:
        products = paginator.page(paginator.num_pages)

    context = {
        'products': products,
        'categories': categories,
        'search_query': search_query,
        'category_slug': category_slug,
        'sort_by': sort_by,
    }
    return render(request, 'buyers/catalog.html', context)


def product_detail(request, product_id):
    """Product detail view"""
    product = get_object_or_404(
        Product.objects.select_related('seller', 'category').prefetch_related('images', 'reviews'),
        id=product_id, is_approved=True
    )

    if request.user.is_authenticated:
        RecentlyViewed.objects.get_or_create(
            user=request.user,
            product=product
        )
        old_ids = RecentlyViewed.objects.filter(user=request.user).order_by('-viewed_at').values_list('id', flat=True)[11:]
        RecentlyViewed.objects.filter(id__in=list(old_ids)).delete()

    related_products = Product.objects.filter(
        category=product.category,
        is_approved=True,
        status='available'
    ).select_related('seller', 'category').prefetch_related('images').exclude(id=product.id)[:4]

    reviews = product.reviews.filter(is_approved=True)

    context = {
        'product': product,
        'related_products': related_products,
        'reviews': reviews,
    }
    return render(request, 'buyers/product_detail.html', context)


@login_required
def cart_view(request):
    """Shopping cart view"""
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.select_related('product').all()

    subtotal = Decimal(str(cart.total_price))
    tax = (subtotal * Decimal('0.18')).quantize(Decimal('0.01'))
    shipping = Decimal('10.00')
    total = subtotal + shipping + tax

    context = {
        'cart': cart,
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping': shipping,
        'tax': tax,
        'total': total,
    }
    return render(request, 'buyers/cart.html', context)


@login_required
@require_POST
def add_to_cart(request, product_id):
    """Add product to cart"""
    product = get_object_or_404(Product, id=product_id, is_approved=True, status='available')
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    quantity = int(request.POST.get('quantity', 1))
    
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': quantity}
    )
    
    if not created:
        cart_item.quantity += quantity
        cart_item.save()
    
    messages.success(request, f'{product.name} added to cart!')
    return redirect('cart')


@login_required
@require_POST
def buy_now(request, product_id):
    """Add product to cart and redirect to checkout"""
    product = get_object_or_404(Product, id=product_id, is_approved=True, status='available')
    cart, created = Cart.objects.get_or_create(user=request.user)

    quantity = int(request.POST.get('quantity', 1))

    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': quantity}
    )

    if not created:
        cart_item.quantity += quantity
        cart_item.save()

    messages.success(request, f'{product.name} added to cart!')
    return redirect('checkout')


@login_required
@require_POST
def update_cart(request, item_id):
    """Update cart item quantity"""
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    quantity = int(request.POST.get('quantity', 1))
    
    if quantity > 0:
        cart_item.quantity = quantity
        cart_item.save()
    else:
        cart_item.delete()
    
    messages.success(request, 'Cart updated!')
    return redirect('cart')


@login_required
@require_POST
def remove_from_cart(request, item_id):
    """Remove item from cart"""
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    cart_item.delete()
    messages.success(request, 'Item removed from cart!')
    return redirect('cart')


@login_required
def wishlist_view(request):
    """Wishlist view"""
    wishlist, created = Wishlist.objects.get_or_create(user=request.user)
    wishlist_items = wishlist.items.select_related('product').prefetch_related('product__images').all()
    
    context = {
        'wishlist': wishlist,
        'wishlist_items': wishlist_items,
    }
    return render(request, 'buyers/wishlist.html', context)


@login_required
@require_POST
def add_to_wishlist(request, product_id):
    """Add product to wishlist"""
    product = get_object_or_404(Product, id=product_id, is_approved=True)
    wishlist, created = Wishlist.objects.get_or_create(user=request.user)
    
    WishlistItem.objects.get_or_create(
        wishlist=wishlist,
        product=product
    )
    
    messages.success(request, f'{product.name} added to wishlist!')
    return redirect('product_detail', product_id=product.id)


@login_required
@require_POST
def remove_from_wishlist(request, item_id):
    """Remove item from wishlist"""
    wishlist_item = get_object_or_404(WishlistItem, id=item_id, wishlist__user=request.user)
    wishlist_item.delete()
    messages.success(request, 'Item removed from wishlist!')
    return redirect('wishlist')


def delivery_page(request):
    """Delivery information page"""
    context = {}
    return render(request, 'buyers/delivery.html', context)


@login_required
@require_POST
def select_delivery(request):
    """Save selected delivery method to session and redirect to checkout"""
    delivery_method = request.POST.get('delivery_method')
    if delivery_method:
        request.session['delivery_method'] = delivery_method
        messages.success(request, f'Delivery method selected: {delivery_method.replace("_", " ").title()}')
    return redirect('checkout')


def contact_page(request):
    """Contact page - sends message to admin and optionally to a seller"""
    seller_id = request.GET.get('seller') or request.POST.get('seller_id')
    seller = None
    if seller_id:
        from sellers.models import Seller
        try:
            seller = Seller.objects.get(id=seller_id, is_active=True)
        except Seller.DoesNotExist:
            seller = None

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message_text = request.POST.get('message', '').strip()
        post_seller_id = request.POST.get('seller_id')

        if not all([name, email, subject, message_text]):
            messages.error(request, 'All fields are required.')
            return redirect('contact')

        from adminpanel.models import Inquiry
        from notifications.models import Notification
        from users.models import User
        from sellers.models import Seller

        if post_seller_id:
            # Send message to specific seller only
            try:
                seller_obj = Seller.objects.get(id=post_seller_id, is_active=True)
                Inquiry.objects.create(
                    sender=request.user if request.user.is_authenticated else None,
                    recipient_type='seller',
                    recipient_seller=seller_obj,
                    name=name,
                    email=email,
                    subject=subject,
                    message=message_text,
                )
                Notification.objects.create(
                    user=seller_obj.user,
                    notification_type='system',
                    title='New Message from Buyer',
                    message=f'{name} sent a message: {subject}',
                    link='/seller/inbox/'
                )
            except Seller.DoesNotExist:
                pass
        else:
            # Send message to admin only
            Inquiry.objects.create(
                sender=request.user if request.user.is_authenticated else None,
                recipient_type='admin',
                name=name,
                email=email,
                subject=subject,
                message=message_text,
            )
            admin_users = User.objects.filter(role='admin').values_list('id', flat=True)
            Notification.objects.bulk_create([
                Notification(
                    user_id=admin_id,
                    notification_type='system',
                    title='New Message from Buyer',
                    message=f'{name} sent a message: {subject}',
                    link='/adminpanel/inquiries/'
                ) for admin_id in admin_users
            ])

        messages.success(request, 'Your message has been sent! We will get back to you shortly.')
        return redirect('contact')

    context = {'seller': seller}
    return render(request, 'buyers/contact.html', context)


def about_page(request):
    """About page"""
    context = {}
    return render(request, 'buyers/about.html', context)


def nearby_shops(request):
    """Nearby shops map page"""
    from sellers.models import Seller
    sellers = Seller.objects.filter(is_active=True).select_related('user')
    context = {
        'sellers': sellers,
    }
    return render(request, 'buyers/nearby_shops.html', context)


@login_required
def buyer_inbox(request):
    """Buyer inbox - shows sent messages and admin/seller replies"""
    from adminpanel.models import Inquiry
    sent_messages = Inquiry.objects.filter(sender=request.user).order_by('-created_at')
    replied_count = sent_messages.filter(replies__isnull=False).distinct().count()
    unread_replies = 0
    for msg in sent_messages:
        if msg.replies.exclude(sender=request.user).exists():
            last_reply = msg.replies.exclude(sender=request.user).order_by('-created_at').first()
            if last_reply and not msg.is_read:
                unread_replies += 1

    context = {
        'sent_messages': sent_messages,
        'replied_count': replied_count,
        'unread_replies': unread_replies,
    }
    return render(request, 'buyers/inbox.html', context)


@login_required
def buyer_message_detail(request, message_id):
    """View a sent message and its replies, with ability to reply"""
    from adminpanel.models import Inquiry, MessageReply
    inquiry = get_object_or_404(Inquiry, id=message_id, sender=request.user)

    # Mark admin/seller replies as read
    if not inquiry.is_read:
        has_reply = inquiry.replies.exclude(sender=request.user).exists()
        if has_reply:
            inquiry.is_read = True
            inquiry.save()

    if request.method == 'POST':
        reply_text = request.POST.get('reply', '').strip()
        if reply_text:
            MessageReply.objects.create(
                inquiry=inquiry,
                sender=request.user,
                sender_type='buyer',
                reply=reply_text,
            )
            inquiry.status = 'in_progress'
            inquiry.save()
            messages.success(request, 'Reply sent!')
            return redirect('buyer_message_detail', message_id=inquiry.id)

    replies = inquiry.replies.all()
    return render(request, 'buyers/message_detail.html', {'inquiry': inquiry, 'replies': replies})
