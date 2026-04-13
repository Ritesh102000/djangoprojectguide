"""
admin.py - Customizing the Django Admin Panel.

The Django admin is a powerful auto-generated web interface for managing
your database. Customize it here to control how data is displayed and edited.

BASIC REGISTRATION:
  admin.site.register(MyModel)          # Simple, uses all defaults

CUSTOM REGISTRATION (with ModelAdmin):
  @admin.register(MyModel)
  class MyModelAdmin(admin.ModelAdmin):
      list_display   = ('field1', 'field2')  # Columns in the list view
      list_filter    = ('field1',)            # Sidebar filter dropdowns
      search_fields  = ('field1',)            # Search box (searches these fields)
      ordering       = ('-created_at',)       # Default sort order
      readonly_fields = ('created_at',)       # Fields user cannot edit
      fieldsets      = (...)                  # Group fields into sections
      list_per_page  = 25                     # Items per page
      date_hierarchy = 'created_at'           # Date drill-down navigation
      actions        = ['my_action']          # Custom bulk actions
"""
from django.contrib import admin
from .models import Course, Assignment, Student, Teacher, RecentStudent, Person


# =============================================================================
# BASIC ADMIN REGISTRATION
# =============================================================================
@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    """Simple admin for Person model."""
    list_display = ('full_name', 'email')
    search_fields = ('first_name', 'last_name', 'email')


# =============================================================================
# ADVANCED ADMIN WITH FIELDSETS AND ACTIONS
# =============================================================================
@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    """
    Demonstrates fieldsets — grouping fields into named sections on the edit form.
    """
    list_display = ('title', 'instructor', 'created_at', 'assignment_count')
    list_filter = ('instructor',)
    search_fields = ('title', 'description')
    readonly_fields = ('created_at', 'updated_at')   # Can't edit timestamps

    # fieldsets groups form fields into sections: (section_name, {options})
    fieldsets = (
        ('Course Information', {
            'fields': ('title', 'instructor')
        }),
        ('Details', {
            'fields': ('description',),
            'classes': ('collapse',),   # This section is collapsed by default
            'description': 'Optional detailed description of the course.',
        }),
        ('Timestamps (Read Only)', {
            'fields': ('created_at', 'updated_at'),
        }),
    )

    def assignment_count(self, obj):
        """
        Custom column in list_display.
        This is a method that returns computed data — not a model field.
        'obj' is the Course instance for that row.
        """
        return obj.assignments.count()

    # The column header in admin will use this attribute
    assignment_count.short_description = 'Assignments'


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'due_date', 'max_marks')
    list_filter = ('course',)
    date_hierarchy = 'due_date'   # Adds year/month/day navigation at the top


# =============================================================================
# INLINE ADMIN (show related objects inside parent's edit page)
# =============================================================================
class AssignmentInline(admin.TabularInline):
    """
    Inline admin lets you edit related objects on the parent's page.
    TabularInline = table layout; StackedInline = stacked form layout.
    """
    model = Assignment
    extra = 1       # Show 1 empty form for adding a new assignment
    fields = ('title', 'due_date', 'max_marks')


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    """
    Student uses multi-table inheritance from Person.
    The admin shows both Person fields and Student fields seamlessly.
    """
    list_display = ('full_name', 'roll_number', 'enrolled_year', 'email')
    list_filter = ('enrolled_year',)
    search_fields = ('first_name', 'last_name', 'roll_number', 'email')
    ordering = ('roll_number',)

    # Custom bulk action — appears in the "Action" dropdown in list view
    actions = ['mark_as_2024']

    def mark_as_2024(self, request, queryset):
        """
        Custom admin action — updates all selected students' enrolled_year.
        queryset is the set of objects the user selected with checkboxes.
        """
        updated = queryset.update(enrolled_year=2024)
        # self.message_user sends a success message to the admin UI
        self.message_user(request, f"{updated} student(s) updated to enrolled year 2024.")

    mark_as_2024.short_description = "Set enrolled year to 2024"


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'department', 'salary', 'email')
    list_filter = ('department',)
    search_fields = ('first_name', 'last_name', 'department')


@admin.register(RecentStudent)
class RecentStudentAdmin(admin.ModelAdmin):
    """
    Proxy model — same DB table as Student, but appears as a separate
    section in the admin with different default ordering and extra 'status' column.
    """
    list_display = ('full_name', 'roll_number', 'enrolled_year', 'status')
    list_filter = ('enrolled_year',)

    def status(self, obj):
        return obj.status   # Calls the @property on the proxy model

    status.short_description = 'Status'
