"""
admin.py - Registers models with Django's admin panel.

After running migrations, visit /admin/ to see RequestLog entries in a
nice web interface. You can view, filter, search, and delete records.
"""
from django.contrib import admin
from .models import RequestLog


@admin.register(RequestLog)
class RequestLogAdmin(admin.ModelAdmin):
    """
    Customizes how RequestLog appears in the Django admin.

    list_display  : columns shown in the list view
    list_filter   : sidebar filters (filter by method, status_code)
    search_fields : enables a search box (searches path field)
    readonly_fields: these fields can't be edited in admin
    """
    list_display = ('method', 'path', 'status_code', 'response_time_ms', 'timestamp')
    list_filter = ('method', 'status_code')
    search_fields = ('path',)
    readonly_fields = ('timestamp',)
