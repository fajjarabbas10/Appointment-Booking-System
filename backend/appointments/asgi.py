"""
ASGI config for appointments project.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'appointments.settings')

application = get_asgi_application()
