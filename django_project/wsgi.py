"""
wsgi.py - Web Server Gateway Interface entry point.

WSGI is the interface between Django and a web server (like Gunicorn or Apache).
When a request arrives:
  Web Server -> WSGI Handler -> Loads settings.py -> Loads all Middleware
  -> Resolves URL -> Calls View -> Returns Response

For development, Django's built-in server handles this automatically.
For production, you would use: gunicorn django_project.wsgi:application
"""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_project.settings')

application = get_wsgi_application()
