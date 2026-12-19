#!/usr/bin/env bash
# Render build script
set -o errexit
pip install --upgrade pip
pip install -r requirements-render.txt
cd proctor
python manage.py collectstatic --no-input
python manage.py migrate --no-input
# Create the first admin account if ADMIN_USERNAME/ADMIN_PASSWORD are set
python manage.py shell -c "
import os
from django.contrib.auth import get_user_model
U = get_user_model()
u, p = os.environ.get('ADMIN_USERNAME'), os.environ.get('ADMIN_PASSWORD')
if u and p and not U.objects.filter(username=u).exists():
    U.objects.create_superuser(username=u, email=os.environ.get('ADMIN_EMAIL', ''), password=p, role='Admin')
    print('Created admin', u)
"
