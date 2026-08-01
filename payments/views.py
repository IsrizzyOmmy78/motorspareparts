import json
import logging
from datetime import datetime

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.http import HttpResponse, JsonResponse
from django.conf import settings

from orders.models import Order
from .models import Payment
from . import azsubay as azsubay_api

logger = logging.getLogger(__name__)


@login_required
def process_payment(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if order.status != 'pending':
        messages.warning(request, 'This order cannot be paid for.')
        return redirect('order_detail', order_id=order.id)

    existing_payment = Payment.objects.filter(order=order, status__in=['completed']).first()
    if existing_payment:
        messages.info(request, 'This order already has a completed payment.')
        return redirect('payment_status', order_id=order.id)

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        phone_number = request.POST.get('phone_number', '')

        if not payment_method:
            messages.error(request, 'Please select a payment method.')
            return redirect('process_payment', order_id=order.id)

        provider_map = {
            'mpesa': 'sonicpesa',
            'airtel_money': 'sonicpesa',
            'tigo_pesa': 'sonicpesa',
        }
        provider = provider_map.get(payment_method, 'sonicpesa')

        buyer_name = f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username
        buyer_email = request.user.email
        buyer_phone = phone_number or (request.user.phone_number or '')

        try:
            result = azsubay_api.create_payment_order(
                provider=provider,
                amount=str(order.total),
                currency='TZS',
                buyer_name=buyer_name,
                buyer_email=buyer_email,
                buyer_phone=buyer_phone,
                external_reference=str(order.order_number),
                metadata={
                    'order_id': order.id,
                },
            )

            existing_payment = Payment.objects.filter(order=order).first()
            if existing_payment:
                payment = existing_payment
                payment.payment_method = payment_method
                payment.phone_number = phone_number
            else:
                payment = Payment(order=order)

            payment.amount = order.total
            payment.status = 'pending'
            payment.payment_method = payment_method
            payment.phone_number = phone_number
            payment.azsubay_payment_id = result['id']
            payment.azsubay_provider = result.get('provider')
            payment.azsubay_provider_order_id = result.get('provider_order_id')
            payment.save()

            return redirect('payment_processing', order_id=order.id)

        except Exception as e:
            logger.exception('AZsubay payment creation failed for order %s', order.id)
            messages.error(request, f'Payment could not be processed: {e}')
            return redirect('process_payment', order_id=order.id)

    context = {
        'order': order,
        'payment_methods': Payment.PAYMENT_METHOD_CHOICES,
    }
    return render(request, 'payments/process_payment.html', context)


@login_required
def payment_processing(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    payment = Payment.objects.filter(order=order).first()

    if not payment:
        messages.warning(request, 'No payment found for this order.')
        return redirect('process_payment', order_id=order.id)

    context = {
        'order': order,
        'payment': payment,
    }
    return render(request, 'payments/payment_processing.html', context)


@login_required
def check_payment_status_json(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    payment = Payment.objects.filter(order=order).first()

    if not payment or not payment.azsubay_payment_id:
        return JsonResponse({'status': 'unknown', 'label': 'Not Found'})

    try:
        result = azsubay_api.refresh_payment_order(payment.azsubay_payment_id)
        remote_status = result['status']
        new_status = Payment.AZSUBAY_STATUS_MAP.get(remote_status, 'unknown')

        if new_status != payment.status:
            payment.status = new_status
            if new_status == 'completed':
                payment.payment_date = datetime.now()
                payment.order.status = 'confirmed'
                payment.order.save()
            payment.save()

        return JsonResponse({
            'status': new_status,
            'label': dict(Payment.STATUS_CHOICES).get(new_status, new_status),
            'provider_status': result.get('provider_status', ''),
        })
    except Exception:
        return JsonResponse({'status': 'error', 'label': 'Check Failed'})


@login_required
def payment_status_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    payment = Payment.objects.filter(order=order).order_by('-created_at').first()

    context = {
        'order': order,
        'payment': payment,
    }
    return render(request, 'payments/payment_status.html', context)


@login_required
def refresh_payment_status(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    payment = Payment.objects.filter(order=order).order_by('-created_at').first()

    if not payment or not payment.azsubay_payment_id:
        messages.warning(request, 'No AZsubay payment found for this order.')
        return redirect('payment_status', order_id=order.id)

    try:
        result = azsubay_api.refresh_payment_order(payment.azsubay_payment_id)
        new_status = Payment.AZSUBAY_STATUS_MAP.get(result['status'], 'unknown')
        if new_status != payment.status:
            payment.status = new_status
            if new_status == 'completed':
                payment.payment_date = datetime.now()
                payment.order.status = 'confirmed'
                payment.order.save()
            payment.save()
        messages.success(request, f'Payment status refreshed: {payment.get_status_display()}')
    except Exception as e:
        logger.exception('Failed to refresh payment status for order %s', order.id)
        messages.error(request, f'Could not refresh payment status: {e}')

    return redirect('payment_status', order_id=order.id)


@csrf_exempt
@require_POST
def azsubay_webhook(request):
    raw_body = request.body
    event_id = request.META.get('HTTP_X_AZSUBAY_EVENT_ID', '')
    timestamp = request.META.get('HTTP_X_AZSUBAY_TIMESTAMP', '')
    signature = request.META.get('HTTP_X_AZSUBAY_SIGNATURE', '')

    if not event_id or not timestamp or not signature:
        logger.warning('AZsubay webhook missing headers')
        return HttpResponse('Missing headers', status=400)

    if not azsubay_api.verify_webhook_signature(raw_body, timestamp, signature):
        logger.warning('AZsubay webhook signature mismatch: event_id=%s', event_id)
        return HttpResponse('Invalid signature', status=401)

    try:
        payload = json.loads(raw_body)
    except json.JSONDecodeError:
        logger.warning('AZsubay webhook invalid JSON')
        return HttpResponse('Invalid JSON', status=400)

    processed_key = f'azsubay_webhook_{event_id}'
    if hasattr(request, '_processed_events'):
        if processed_key in request._processed_events:
            return HttpResponse('OK')
    else:
        request._processed_events = set()

    request._processed_events.add(processed_key)

    payment_id = payload.get('payment_id')
    status = payload.get('status')
    external_reference = payload.get('external_reference')

    if not payment_id or not status:
        logger.warning('AZsubay webhook missing payment_id or status')
        return HttpResponse('Missing fields', status=400)

    payment = Payment.objects.filter(azsubay_payment_id=payment_id).first()
    if not payment:
        if external_reference:
            try:
                order = Order.objects.get(order_number=external_reference)
                payment = Payment.objects.filter(order=order).first()
            except Order.DoesNotExist:
                pass

    if not payment:
        logger.warning('AZsubay webhook unknown payment: %s', payment_id)
        return HttpResponse('Payment not found', status=404)

    new_status = Payment.AZSUBAY_STATUS_MAP.get(status, 'unknown')

    if new_status != payment.status:
        payment.status = new_status
        if new_status == 'completed':
            payment.payment_date = datetime.now()
            payment.order.status = 'confirmed'
            payment.order.save()
        payment.save()
        logger.info('AZsubay webhook processed: payment=%s status=%s', payment_id, new_status)

    return HttpResponse('OK')
