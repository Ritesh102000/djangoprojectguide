from django.urls import path
from . import views

app_name = 'sessions_demo'

urlpatterns = [
    # Main sessions page
    path('', views.home, name='home'),

    # Session CRUD
    path('create/', views.create_session, name='create'),
    path('access/', views.access_session, name='access'),
    path('update/', views.update_session, name='update'),
    path('delete/', views.delete_session, name='delete'),
    path('flush/', views.flush_session, name='flush'),

    # Cookie operations
    path('set-cookie/', views.set_cookie, name='set_cookie'),
    path('delete-cookie/', views.delete_cookie, name='delete_cookie'),
]
