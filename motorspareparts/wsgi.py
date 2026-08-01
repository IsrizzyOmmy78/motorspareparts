"""
WSGI config for motorspareparts project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'motorspareparts.settings')

application = get_wsgi_application()
