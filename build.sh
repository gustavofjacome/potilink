#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt

python manage.py collectstatic --noinput --settings=potilink.settings.production
python manage.py migrate --settings=potilink.settings.production

if [ -n "$ADMIN_PASSWORD" ]; then
  python manage.py shell --settings=potilink.settings.production -c "
import os
from django.contrib.auth import get_user_model
User = get_user_model()
username = os.environ.get('ADMIN_USERNAME', 'admin')
if not User.objects.filter(username=username).exists():
    User.objects.create_superuser(username=username, password=os.environ['ADMIN_PASSWORD'])
"
fi
