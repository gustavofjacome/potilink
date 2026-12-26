"""ASGI config for potilink project."""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "potilink.settings.production")

application = get_asgi_application()
