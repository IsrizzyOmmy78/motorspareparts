"""
ASGI config for motorspareparts project.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'motorspareparts.settings')

application = get_asgi_application()
