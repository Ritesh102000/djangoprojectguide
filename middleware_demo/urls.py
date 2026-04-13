"""
urls.py (APP LEVEL) - URL patterns for the middleware_demo app.

HOW URL PATTERNS WORK:
  path('route/', view_function, name='url_name')
    - 'route/'       : the URL path to match (relative to the app prefix)
    - view_function  : the view that handles this URL
    - name=          : a unique name so we can reference this URL in templates
                       using {% url 'app_name:url_name' %}

APP_NAME:
  Setting app_name enables "namespacing" — you can have a view named 'home'
  in multiple apps without conflicts. Reference them as:
    middleware_demo:home
    sessions_demo:home
    etc.
"""
from django.urls import path
from . import views

app_name = 'middleware_demo'  # Namespace for URL reversing

urlpatterns = [
    # /middleware/ -> home view
    path('', views.home, name='home'),

    # /middleware/trigger/ -> trigger_view (to demo middleware running)
    path('trigger/', views.trigger_view, name='trigger'),
]
