"""
views.py - Views for Model Inheritance, ORM Iterators, View→Template data passing,
           and URL→View parameter passing.

TOPICS COVERED:
  1. Model Inheritance (query all 3 styles)
  2. ORM Iterator — process large querysets memory-efficiently
  3. View → Template data passing (context dictionary)
  4. URL → View parameter passing (path converters)
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from .models import Course, Assignment, Student, Teacher, RecentStudent, Person


# =============================================================================
# HOME VIEW — Model Inheritance Overview
# =============================================================================
def home(request):
    """
    Demonstrates querying models from all three inheritance styles.
    Shows how data flows from view to template via context dict.
    """
    context = {
        'title': 'Model Inheritance, ORM & Admin Demo',

        # --- Abstract Base Class results ---
        # Course and Assignment both have created_at/updated_at from TimestampedModel
        'courses': Course.objects.all(),
        'assignments': Assignment.objects.all(),

        # --- Multi-table Inheritance results ---
        # Student.first_name auto-JOINs with Person table (transparent!)
        'students': Student.objects.all()[:10],
        'teachers': Teacher.objects.all(),

        # --- Proxy Model results ---
        # RecentStudent.objects queries the SAME Student table but with different ordering
        'recent_students': RecentStudent.objects.filter(enrolled_year__gte=2023),

        # Stats to show in the template
        'stats': {
            'total_courses': Course.objects.count(),
            'total_students': Student.objects.count(),
            'total_teachers': Teacher.objects.count(),
        },
    }
    return render(request, 'inheritance_demo/home.html', context)


# =============================================================================
# ORM ITERATOR DEMO
# =============================================================================
def iterator_demo(request):
    """
    Demonstrates QuerySet.iterator() for memory-efficient processing.

    WHY USE iterator()?
      Normally, QuerySet.all() loads ALL rows into memory at once.
      If you have 1,000,000 students, that's a LOT of RAM.

      iterator() fetches rows ONE AT A TIME (or in small batches),
      keeping only the current row in memory.

    WHEN TO USE iterator():
      - Processing reports/exports with millions of rows
      - Background tasks that process every record
      - When you don't need to re-use the queryset

    WHEN NOT TO USE iterator():
      - When you need to access the queryset multiple times
      - When using prefetch_related() (it won't work with iterator)
    """
    results = []

    # --- WITHOUT iterator() ---
    # Django loads ALL students into a Python list in memory
    all_students = list(Student.objects.all())  # All rows in RAM at once
    results.append(f"Without iterator: loaded {len(all_students)} student(s) into memory at once")

    # --- WITH iterator() ---
    # Django fetches rows one at a time — constant memory usage
    count = 0
    for student in Student.objects.iterator(chunk_size=100):
        # Process each student here without loading everything into RAM
        # chunk_size=100 means fetch 100 rows per DB round-trip (default is 2000)
        count += 1

    results.append(f"With iterator(chunk_size=100): processed {count} student(s) one at a time")

    # --- Practical example: find total marks from assignments ---
    total = 0
    for assignment in Assignment.objects.iterator():
        total += assignment.max_marks
    results.append(f"Summed max_marks across all assignments using iterator: {total}")

    context = {
        'title': 'ORM Iterator Demo',
        'results': results,
        'student_count': Student.objects.count(),
    }
    return render(request, 'inheritance_demo/iterator_demo.html', context)


# =============================================================================
# PASSING DATA FROM URL TO VIEW (path converters)
# =============================================================================
def course_detail(request, course_id):
    """
    Demonstrates passing a parameter FROM THE URL to the view.

    URL: /inheritance/course/5/
    urls.py: path('course/<int:course_id>/', views.course_detail, name='course_detail')

    Django extracts '5' from the URL, converts it to int (because of <int:>),
    and passes it as the 'course_id' keyword argument to this function.

    PATH CONVERTERS (data types for URL parameters):
      <int:name>    : matches integers only         → Python int
      <str:name>    : matches any non-empty string  → Python str (default)
      <slug:name>   : matches letters, numbers, - , _ → Python str
      <uuid:name>   : matches UUID format           → Python UUID
      <path:name>   : matches string including /    → Python str
    """
    # get_object_or_404: fetches the object or returns a 404 page if not found
    # This is safer than Course.objects.get(pk=course_id) which raises DoesNotExist
    course = get_object_or_404(Course, pk=course_id)

    # Fetch related assignments using the reverse relation name
    # We set related_name='assignments' on the ForeignKey in models.py
    assignments = course.assignments.all()

    context = {
        'title': f'Course: {course.title}',
        'course': course,
        'assignments': assignments,
        # Pass the course_id back to show students where it came from
        'course_id_from_url': course_id,
    }
    return render(request, 'inheritance_demo/course_detail.html', context)


def student_detail(request, roll_number):
    """
    URL: /inheritance/student/CS001/
    urls.py: path('student/<str:roll_number>/', views.student_detail)

    Demonstrates <str:> path converter — captures any non-empty string.
    """
    student = get_object_or_404(Student, roll_number=roll_number)
    context = {
        'title': f'Student: {student.full_name()}',
        'student': student,
        'roll_number_from_url': roll_number,
    }
    return render(request, 'inheritance_demo/student_detail.html', context)


# =============================================================================
# SEED DATA HELPER
# =============================================================================
def add_sample_data(request):
    """Creates sample data so the inheritance demo has something to show."""
    if Course.objects.count() == 0:
        c1 = Course.objects.create(
            title='Django Web Development',
            description='Learn Django from scratch including models, views, templates.',
            instructor='Prof. Sharma'
        )
        c2 = Course.objects.create(
            title='Python Programming',
            description='Core Python concepts for beginners.',
            instructor='Prof. Gupta'
        )
        Assignment.objects.create(title='Build a Blog', course=c1, due_date='2025-05-01', max_marks=50)
        Assignment.objects.create(title='Middleware Task', course=c1, due_date='2025-05-15', max_marks=30)
        Assignment.objects.create(title='Python Basics Quiz', course=c2, due_date='2025-04-20', max_marks=20)

    if Student.objects.count() == 0:
        for i, (first, last, roll, year) in enumerate([
            ('Alice', 'Sharma', 'CS001', 2024),
            ('Bob',   'Gupta',  'CS002', 2023),
            ('Carol', 'Singh',  'CS003', 2022),
            ('David', 'Verma',  'CS004', 2024),
        ]):
            # Student inherits from Person — Person fields go to Person table automatically
            Student.objects.create(
                first_name=first, last_name=last,
                email=f'{first.lower()}@example.com',
                roll_number=roll, enrolled_year=year
            )

    if Teacher.objects.count() == 0:
        Teacher.objects.create(
            first_name='Priya', last_name='Sharma',
            email='priya@example.com',
            department='Computer Science', salary=75000
        )

    return redirect('inheritance_demo:home')
