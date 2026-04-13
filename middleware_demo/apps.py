"""
apps.py - App configuration for middleware_demo.

Django reads this to know details about the app (name, label, etc.)
AppConfig classes let you run setup code when Django starts.
"""
from django.apps import AppConfig


class MiddlewareDemoConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'middleware_demo'
    verbose_name = 'Middleware Demo'  # Human-readable name shown in admin
