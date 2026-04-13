from django.urls import path
from . import views

app_name = 'caching_demo'

urlpatterns = [
    path('', views.home, name='home'),
    path('clear/', views.clear_cache, name='clear_cache'),
    path('cached-view/', views.cached_view_demo, name='cached_view'),
    path('add-samples/', views.add_sample_articles, name='add_samples'),
]
