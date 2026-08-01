import hashlib
import hmac
import json
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def _headers():
    return {
        'X-Api-Key': settings.AZSUBAY_PAYMENTS_API_KEY,
        'Content-Type': 'application/json',
    }


def _url(path):
    return f'{settings.AZSUBAY_PAYMENTS_BASE_URL}{path}'


def create_payment_order(*, provider, amount, currency, buyer_name, buyer_email, buyer_phone, external_reference=None, metadata=None):
    payload = {
        'provider': provider,
        'amount': str(amount),
        'currency': currency,
        'buyer_name': buyer_name,
        'buyer_email': buyer_email,
        'buyer_phone': buyer_phone,
    }
    if external_reference is not None:
        payload['external_reference'] = external_reference
    if metadata is not None:
        payload['metadata'] = metadata

    logger.info('Creating AZsubay payment order: provider=%s amount=%s currency=%s', provider, amount, currency)

    resp = requests.post(
        _url('/api/v1/payments/orders'),
        headers=_headers(),
        json=payload,
        timeout=30,
    )

    if resp.status_code == 201:
        data = resp.json().get('data')
        logger.info('AZsubay order created: id=%s status=%s', data['id'], data['status'])
        return data

    logger.error('AZsubay create-order failed: status=%s body=%s', resp.status_code, resp.text)
    try:
        err = resp.json().get('error', {})
    except Exception:
        err = {'message': resp.text}
    raise Exception(f"AZsubay payment creation failed: {err.get('message', 'unknown error')}")


def get_payment_order(payment_id):
    resp = requests.get(
        _url(f'/api/v1/payments/orders/{payment_id}'),
        headers=_headers(),
        timeout=30,
    )

    if resp.status_code == 200:
        return resp.json().get('data')

    logger.error('AZsubay get-order failed: status=%s body=%s', resp.status_code, resp.text)
    try:
        err = resp.json().get('error', {})
    except Exception:
        err = {'message': resp.text}
    raise Exception(f"AZsubay get-order failed: {err.get('message', 'unknown error')}")


def refresh_payment_order(payment_id):
    resp = requests.post(
        _url(f'/api/v1/payments/orders/{payment_id}/refresh'),
        headers=_headers(),
        timeout=30,
    )

    if resp.status_code == 200:
        return resp.json().get('data')

    logger.error('AZsubay refresh-order failed: status=%s body=%s', resp.status_code, resp.text)
    try:
        err = resp.json().get('error', {})
    except Exception:
        err = {'message': resp.text}
    raise Exception(f"AZsubay refresh-order failed: {err.get('message', 'unknown error')}")


def verify_webhook_signature(raw_body, timestamp, signature):
    signing_string = f'{timestamp}.{raw_body.decode("utf-8")}'
    expected = hmac.new(
        settings.AZSUBAY_WEBHOOK_SIGNING_SECRET.encode('utf-8'),
        signing_string.encode('utf-8'),
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature)
