import os
import django
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms.settings')
django.setup()

from django.test import Client

c = Client()

resp = c.get('/accounts/login/', SERVER_NAME='127.0.0.1', HTTP_HOST='127.0.0.1')
print('GET login status:', resp.status_code)

post = c.post('/accounts/login/', {'username': 'Admin', 'password': 'Admin'}, follow=True, SERVER_NAME='127.0.0.1', HTTP_HOST='127.0.0.1')
print('POST login status:', post.status_code)
print('Final path after post:', post.request.get('PATH_INFO'))
print('Redirect chain:', post.redirect_chain)
print('Session user id:', c.session.get('_auth_user_id'))
print('Contains user in context:', 'user' in post.context)
if 'user' in post.context:
    print('user.is_authenticated:', post.context['user'].is_authenticated)
