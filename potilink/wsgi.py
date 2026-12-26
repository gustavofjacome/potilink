"""WSGI config for potilink project."""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "potilink.settings.production")

application = get_wsgi_application()
