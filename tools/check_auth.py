import os
import django
import sys

# Configure Django settings
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms.settings')
django.setup()

from django.contrib.auth import authenticate, get_user_model

User = get_user_model()

creds = [
    ('Admin', 'Admin'),
    ('admin', 'admin'),
    ('admin', 'Admin'),
    ('Admin', 'admin'),
]

for username, password in creds:
    user = authenticate(username=username, password=password)
    exists = User.objects.filter(username=username).exists()
    print(f"Trying {username!r}/{password!r}: exists={exists}, authenticate returned={{}}".format(user))

# Also list all users
print('\nAll users:')
for u in User.objects.all():
    print(f"- {u.username} (is_superuser={u.is_superuser})")
