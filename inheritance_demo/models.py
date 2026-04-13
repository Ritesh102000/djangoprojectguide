"""
models.py - Demonstrates all three Django model inheritance styles.

DJANGO MODEL INHERITANCE — 3 STYLES:

┌──────────────────────┬────────────────────────────────────────────────────────┐
│ Style                │ When to Use                                            │
├──────────────────────┼────────────────────────────────────────────────────────┤
│ Abstract Base Class  │ Share common fields across models; parent is NEVER     │
│                      │ saved to the DB — no table created for it              │
├──────────────────────┼────────────────────────────────────────────────────────┤
│ Multi-table          │ Each model in the hierarchy has its OWN database table;│
│ Inheritance          │ Django JOINs them automatically when you query         │
├──────────────────────┼────────────────────────────────────────────────────────┤
│ Proxy Models         │ Change Python behavior (ordering, methods) of a model  │
│                      │ WITHOUT adding any new fields or a new DB table        │
└──────────────────────┴────────────────────────────────────────────────────────┘
"""
from django.db import models


# =============================================================================
# STYLE 1: ABSTRACT BASE CLASS
# =============================================================================
class TimestampedModel(models.Model):
    """
    An ABSTRACT base class that adds created_at and updated_at to any model.

    Key: Meta.abstract = True
      - Django does NOT create a 'timestampedmodel' database table.
      - These fields are COPIED into every child model's table.
      - The parent class can never be instantiated or queried directly.

    Use this when you want to avoid repeating fields across many models.
    """
    created_at = models.DateTimeField(auto_now_add=True)  # Set once on creation
    updated_at = models.DateTimeField(auto_now=True)       # Updated on every save

    class Meta:
        abstract = True   # <-- THE KEY: makes this an abstract base class


class Course(TimestampedModel):
    """
    Inherits created_at and updated_at from TimestampedModel (abstract).

    Database table: inheritance_demo_course
    Columns: id, title, description, instructor, created_at, updated_at
    (created_at and updated_at come from the abstract parent)
    """
    title = models.CharField(max_length=200)
    description = models.TextField()
    instructor = models.CharField(max_length=100)

    def __str__(self):
        return self.title


class Assignment(TimestampedModel):
    """
    Also inherits created_at and updated_at from TimestampedModel.

    Database table: inheritance_demo_assignment
    Both Course and Assignment share the timestamp fields WITHOUT any JOIN.
    """
    title = models.CharField(max_length=200)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='assignments')
    due_date = models.DateField()
    max_marks = models.IntegerField(default=100)

    def __str__(self):
        return f"{self.title} ({self.course.title})"


# =============================================================================
# STYLE 2: MULTI-TABLE INHERITANCE
# =============================================================================
class Person(models.Model):
    """
    BASE MODEL for Multi-table inheritance.

    Django creates a 'inheritance_demo_person' table with: id, first_name, last_name, email
    """
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True)

    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __str__(self):
        return self.full_name()


class Student(Person):
    """
    CHILD MODEL with Multi-table inheritance.

    Django creates a SEPARATE 'inheritance_demo_student' table with:
      person_ptr_id (OneToOneField pointing to Person.id), roll_number, enrolled_year

    When you do Student.objects.get(pk=1), Django automatically JOINs
    the 'person' and 'student' tables.

    Student.first_name → reads from Person table (via JOIN)
    Student.roll_number → reads from Student table
    """
    roll_number = models.CharField(max_length=20, unique=True)
    enrolled_year = models.IntegerField(default=2024)

    class Meta:
        ordering = ['roll_number']

    def __str__(self):
        return f"{self.full_name()} (Roll: {self.roll_number})"


class Teacher(Person):
    """
    Another CHILD MODEL — also gets its own DB table.

    Django creates 'inheritance_demo_teacher' with:
      person_ptr_id, department, salary
    """
    department = models.CharField(max_length=100)
    salary = models.DecimalField(max_digits=10, decimal_places=2, default=50000)

    def __str__(self):
        return f"Prof. {self.full_name()} ({self.department})"


# =============================================================================
# STYLE 3: PROXY MODEL
# =============================================================================
class RecentStudent(Student):
    """
    PROXY MODEL — uses the SAME database table as Student.
    No new columns are added. No new table is created.

    Use a proxy model when you want:
      - A different default ordering
      - Extra Python methods on the same data
      - A different representation in the admin panel
      - Custom manager with pre-filtered queryset

    Django creates NO new table for this. RecentStudent.objects.all()
    reads from the same 'inheritance_demo_student' table.
    """

    class Meta:
        proxy = True          # <-- THE KEY: marks this as a proxy model
        ordering = ['-enrolled_year']  # Different ordering from Student
        verbose_name = 'Recent Student'
        verbose_name_plural = 'Recent Students'

    def is_recent(self):
        """Extra method available only on RecentStudent objects."""
        return self.enrolled_year >= 2023

    @property
    def status(self):
        return "Recent" if self.is_recent() else "Old"
