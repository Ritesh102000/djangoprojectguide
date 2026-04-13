"""
urls.py (PROJECT LEVEL) - The main URL router for the entire project.

HOW URL ROUTING WORKS IN DJANGO:
  1. Browser sends a request to /sessions/create/
  2. Django opens THIS file and checks urlpatterns one by one
  3. It finds: path('sessions/', include('sessions_demo.urls'))
  4. It strips 'sessions/' and passes 'create/' to sessions_demo/urls.py
  5. sessions_demo/urls.py matches 'create/' to a view function
  6. The view function runs and returns an HTTP response

The `include()` function lets us split URL configuration across multiple apps.
This keeps each app self-contained and organized.
"""

from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

urlpatterns = [
    # --- Django Admin Panel ---
    # Visit /admin/ to manage your database through a web interface
    path('admin/', admin.site.urls),

    # --- Home redirect ---
    # Visiting / redirects to the middleware demo home page
    path('', lambda request: redirect('middleware_demo:home')),

    # --- App URL includes ---
    # Each include() delegates URL matching to the app's own urls.py file
    # The first argument is the URL prefix for that app

    # Middleware Demo: handles /middleware/ URLs
    path('middleware/', include('middleware_demo.urls')),

    # Caching Demo: handles /cache/ URLs
    path('cache/', include('caching_demo.urls')),

    # Sessions Demo: handles /sessions/ URLs
    path('sessions/', include('sessions_demo.urls')),

    # Inheritance Demo: handles /inheritance/ URLs
    # (also covers: ORM iterators, admin customization, view-template, URL-view)
    path('inheritance/', include('inheritance_demo.urls')),
]
