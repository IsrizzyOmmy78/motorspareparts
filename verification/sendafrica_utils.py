import logging
import requests
from django.conf import settings

logger = logging.getLogger(__name__)

SENDAFRICA_API_URL = 'https://api.sendafrica.online/v1/sms/'


def send_sendafrica_sms(phone_number, message):
    api_key = getattr(settings, 'SENDAFRICA_API_KEY', '')
    if not api_key:
        logger.warning('SENDAFRICA_API_KEY not configured. Skipping SMS send.')
        return False

    payload = {
        'to': phone_number,
        'message': message,
    }

    headers = {
        'X-API-Key': api_key,
        'Content-Type': 'application/json',
    }

    try:
        resp = requests.post(SENDAFRICA_API_URL, json=payload, headers=headers, timeout=30)
        if resp.status_code == 200:
            data = resp.json()
            if data.get('success'):
                logger.info('SendAfrica SMS sent to %s: msg_id=%s', phone_number, data['data']['message_id'])
                return True
        logger.error('SendAfrica SMS failed: status=%s body=%s', resp.status_code, resp.text)
        return False
    except requests.RequestException as e:
        logger.error('SendAfrica SMS request error: %s', e)
        return False
