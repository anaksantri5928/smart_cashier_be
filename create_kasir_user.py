#!/usr/bin/env python
import os
import django

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_chasier_app_back_end.settings')
django.setup()

from django.contrib.auth.models import User

# Create kasir user
try:
    user = User.objects.create_superuser(
        username='kasir1',
        password='123456',
        email='kasir@example.com'
    )
    print(f"User '{user.username}' created successfully!")
except Exception as e:
    print(f"Error creating user: {e}")