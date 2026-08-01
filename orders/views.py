from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from django.db.models import Sum
from .models import Cart, Order, OrderItem
from .forms import CheckoutForm
from verification.sendafrica_utils import send_sendafrica_sms

SHIPPING_COST = Decimal('10.00')
TAX_RATE = Decimal('0.18')

DELIVERY_COSTS = {
    'pickup': Decimal('0.00'),
    'motorcycle': Decimal('3.00'),
    'car': Decimal('5.00'),
    'express': Decimal('8.00'),
}


def _cart_summary(cart, delivery_method=None):
    subtotal = Decimal(str(cart.total_price))
    tax = (subtotal * TAX_RATE).quantize(Decimal('0.01'))
    shipping = DELIVERY_COSTS.get(delivery_method, SHIPPING_COST)
    total = subtotal + shipping + tax
    return {
        'subtotal': subtotal,
        'shipping': shipping,
        'tax': tax,
        'total': total,
    }


@login_required
def checkout(request):
    """Checkout view"""
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.select_related('product').all()
    
    if not cart_items:
        messages.warning(request, 'Your cart is empty.')
        return redirect('catalog')
    
    delivery_method = request.session.get('delivery_method')
    summary = _cart_summary(cart, delivery_method)

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.subtotal = summary['subtotal']
            order.shipping_cost = summary['shipping']
            order.tax = summary['tax']
            order.total = summary['total']
            order.save()
            
            order_items = [
                OrderItem(
                    order=order,
                    product=cart_item.product,
                    product_name=cart_item.product.name,
                    product_price=cart_item.product.price,
                    quantity=cart_item.quantity,
                    total=cart_item.total_price
                ) for cart_item in cart_items
            ]
            OrderItem.objects.bulk_create(order_items)
            
            cart_items.delete()
            
            try:
                order.refresh_from_db()
                email_subject = f'Order Confirmation - {order.order_number}'
                email_plain = (
                    f'Hi {request.user.username},\n\n'
                    f'Thank you for your order!\n\n'
                    f'Order Number: {order.order_number}\n'
                    f'Total: ${order.total}\n'
                    f'Status: {order.get_status_display()}\n\n'
                    f'View your order: {request.build_absolute_uri(f"/orders/{order.id}/")}\n\n'
                    f'- Motor Spare Parts Team'
                )
                email_html = render_to_string('emails/order_confirmation.html', {
                    'user': request.user,
                    'order': order,
                })
                send_mail(
                    email_subject,
                    email_plain,
                    settings.DEFAULT_FROM_EMAIL,
                    [request.user.email],
                    html_message=email_html,
                    fail_silently=True,
                )
            except Exception:
                pass

            if request.user.phone_number:
                sms_message = (
                    f'Order Confirmed!\n'
                    f'Order: {order.order_number}\n'
                    f'Total: Tsh {order.total}\n'
                    f'Thank you for shopping with Motor Spare Parts.'
                )
                send_sendafrica_sms(request.user.phone_number, sms_message)
            
            messages.success(request, f'Order {order.order_number} placed successfully!')
            return redirect('process_payment', order_id=order.id)
    else:
        form = CheckoutForm()
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
        'form': form,
        'subtotal': summary['subtotal'],
        'shipping': summary['shipping'],
        'tax': summary['tax'],
        'total': summary['total'],
        'delivery_method': delivery_method,
    }
    return render(request, 'buyers/checkout.html', context)


@login_required
def order_detail(request, order_id):
    """Order detail view"""
    order = get_object_or_404(
        Order.objects.prefetch_related('items__product').select_related('user'),
        id=order_id, user=request.user
    )
    
    context = {
        'order': order,
    }
    return render(request, 'buyers/order_detail.html', context)


@login_required
def my_orders(request):
    """My orders view"""
    orders = Order.objects.filter(user=request.user).prefetch_related('items__product').order_by('-created_at')
    
    context = {
        'orders': orders,
    }
    return render(request, 'buyers/my_orders.html', context)
