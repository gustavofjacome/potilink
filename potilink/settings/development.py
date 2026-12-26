"""Configurações para ambiente de desenvolvimento local."""

import os

from .base import *  # noqa: F401, F403

SECRET_KEY = os.environ.get(
    "SECRET_KEY",
    "django-insecure-+tul(45q6q=&d98^+wj+!(w)-@bscq@gp01g%8kw39xe79&95v",
)

DEBUG = os.environ.get("DEBUG", "True").lower() == "true"

ALLOWED_HOSTS = ["localhost", "127.0.0.1", "0.0.0.0"]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",  # noqa: F405
    }
}

CSRF_TRUSTED_ORIGINS = [
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
