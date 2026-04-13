"""
urls.py (APP LEVEL) - URL patterns for inheritance_demo.

PASSING DATA FROM URL TO VIEW:
  <int:course_id>     — captures an integer from the URL
  <str:roll_number>   — captures a string from the URL

  Django converts the captured value to the specified type and passes it
  as a keyword argument to the view function.

  Example:
    URL pattern : path('course/<int:course_id>/', views.course_detail)
    Browser URL : /inheritance/course/5/
    Django calls: views.course_detail(request, course_id=5)
"""
from django.urls import path
from . import views

app_name = 'inheritance_demo'

urlpatterns = [
    # Main home page
    path('', views.home, name='home'),

    # ORM Iterator demo
    path('iterators/', views.iterator_demo, name='iterator_demo'),

    # URL → View parameter passing with <int:> converter
    path('course/<int:course_id>/', views.course_detail, name='course_detail'),

    # URL → View parameter passing with <str:> converter
    path('student/<str:roll_number>/', views.student_detail, name='student_detail'),

    # Seed data helper
    path('add-sample-data/', views.add_sample_data, name='add_samples'),
]
