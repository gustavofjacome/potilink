#!/usr/bin/env bash
set -o errexit

python manage.py collectstatic --noinput
python manage.py migrate --noinput

if [ -n "$ADMIN_PASSWORD" ]; then
  python manage.py shell -c "
import os
from django.contrib.auth import get_user_model
User = get_user_model()
username = os.environ.get('ADMIN_USERNAME', 'admin')
if not User.objects.filter(username=username).exists():
    User.objects.create_superuser(username=username, password=os.environ['ADMIN_PASSWORD'])
"
fi

exec gunicorn potilink.wsgi:application \
  --bind "0.0.0.0:${PORT:-8000}" \
  --workers "${WEB_CONCURRENCY:-1}" \
  --threads 4
