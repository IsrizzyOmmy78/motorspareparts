import logging
import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def send_nextsms(phone_number, message):
    """
    Send an SMS via NextSMS API v2.
    Uses test endpoint in development, production endpoint in production.
    Returns True on success, False on failure.
    """
    token = getattr(settings, 'NEXTSMS_API_TOKEN', '')
    sender_id = getattr(settings, 'NEXTSMS_SENDER_ID', 'NEXTSMS')
    env = getattr(settings, 'NEXTSMS_ENV', 'test')

    if not token:
        logger.warning('NEXTSMS_API_TOKEN not configured. Skipping SMS send.')
        return False

    if env == 'test':
        url = 'https://messaging-service.co.tz/api/sms/v2/test/text/single'
    else:
        url = 'https://messaging-service.co.tz/api/sms/v2/text/single'

    headers = {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
        'Authorization': f'Bearer {token}',
    }

    payload = {
        'from': sender_id,
        'to': phone_number,
        'text': message,
        'flash': 0,
        'reference': 'otp_verification',
    }

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        if response.status_code in (200, 201):
            logger.info('SMS sent successfully to %s', phone_number)
            return True
        else:
            logger.error('NextSMS failed with status %s: %s', response.status_code, response.text)
            return False
    except requests.RequestException as e:
        logger.error('NextSMS request failed: %s', e)
        return False
