from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from orders.models import Order
from .models import Delivery, DeliveryTracking
from .forms import DeliveryForm
from datetime import datetime, timedelta
from verification.sendafrica_utils import send_sendafrica_sms


@login_required
def track_delivery(request, tracking_number):
    """Track delivery view"""
    delivery = get_object_or_404(Delivery.objects.select_related('order'), tracking_number=tracking_number)
    tracking_logs = delivery.tracking_logs.all()
    
    context = {
        'delivery': delivery,
        'tracking_logs': tracking_logs,
    }
    return render(request, 'buyers/track_delivery.html', context)


@login_required
def create_delivery(request, order_id):
    """Create delivery for an order (admin/seller)"""
    if not request.user.is_admin and not request.user.is_seller:
        messages.error(request, 'Access denied.')
        return redirect('home')
    
    order = get_object_or_404(Order, id=order_id)
    
    if request.method == 'POST':
        form = DeliveryForm(request.POST)
        if form.is_valid():
            delivery = form.save(commit=False)
            delivery.order = order
            delivery.delivery_cost = 10.00  # Default cost based on method
            delivery.estimated_delivery_date = datetime.now() + timedelta(days=3)
            delivery.save()
            
            # Create initial tracking log
            DeliveryTracking.objects.create(
                delivery=delivery,
                status='pending',
                location='Processing Center'
            )
            
            messages.success(request, f'Delivery created! Tracking number: {delivery.tracking_number}')
            return redirect('order_detail', order_id=order.id)
    else:
        form = DeliveryForm(initial={
            'delivery_address': order.shipping_address,
            'delivery_city': order.shipping_city,
            'delivery_country': order.shipping_country,
            'delivery_postal_code': order.shipping_postal_code,
            'recipient_phone': order.phone_number,
        })
    
    context = {
        'form': form,
        'order': order,
    }
    return render(request, 'delivery/create_delivery.html', context)


@login_required
def update_delivery_status(request, delivery_id):
    """Update delivery status (admin/seller)"""
    if not request.user.is_admin and not request.user.is_seller:
        messages.error(request, 'Access denied.')
        return redirect('home')
    
    delivery = get_object_or_404(Delivery, id=delivery_id)
    
    if request.method == 'POST':
        status = request.POST.get('status')
        location = request.POST.get('location', '')
        notes = request.POST.get('notes', '')
        
        delivery.status = status
        if status == 'delivered':
            delivery.actual_delivery_date = datetime.now()
        delivery.save()
        
        # Create tracking log
        DeliveryTracking.objects.create(
            delivery=delivery,
            status=status,
            location=location,
            notes=notes
        )

        # Send delivery confirmation email
        if status == 'delivered':
            try:
                order = delivery.order
                order.status = 'delivered'
                order.save()

                email_subject = f'Order Delivered - {order.order_number}'
                email_plain = (
                    f'Hi {order.user.username},\n\n'
                    f'Great news! Your order {order.order_number} has been delivered.\n\n'
                    f'Tracking Number: {delivery.tracking_number}\n'
                    f'Delivered On: {datetime.now().strftime("%B %d, %Y %H:%M")}\n'
                    f'Total: ${order.total}\n\n'
                    f'Thank you for choosing Motor Spare Parts!'
                )
                email_html = render_to_string('emails/delivery_confirmation.html', {
                    'user': order.user,
                    'order': order,
                    'delivered_at': datetime.now(),
                    'tracking_number': delivery.tracking_number,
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
                    f'Tracking: {delivery.tracking_number}\n'
                    f'Thank you for choosing Motor Spare Parts.'
                )
                send_sendafrica_sms(order.user.phone_number, sms_message)
        
        messages.success(request, f'Delivery status updated to {status}')
        return redirect('order_detail', order_id=delivery.order.id)
    
    context = {
        'delivery': delivery,
    }
    return render(request, 'delivery/update_delivery.html', context)
