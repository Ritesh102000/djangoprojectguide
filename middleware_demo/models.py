"""
models.py - Database models for middleware_demo.

We store a log of every request so students can see middleware working
by looking at a real table in the database.
"""
from django.db import models


class RequestLog(models.Model):
    """
    Stores a record for every HTTP request that hits the server.
    Our middleware populates this table.

    Django automatically creates:
      - An 'id' primary key (auto-incremented integer)
      - The table name: 'middleware_demo_requestlog'
    """

    # The URL path that was requested (e.g., '/middleware/')
    path = models.CharField(max_length=255)

    # HTTP method: GET, POST, PUT, DELETE, etc.
    method = models.CharField(max_length=10)

    # How long the view took to respond (in milliseconds)
    response_time_ms = models.FloatField(default=0.0)

    # HTTP status code returned (200 OK, 404 Not Found, etc.)
    status_code = models.IntegerField(default=200)

    # When this request was made — auto_now_add fills this automatically
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Show newest entries first in queries and admin
        ordering = ['-timestamp']
        verbose_name = 'Request Log'
        verbose_name_plural = 'Request Logs'

    def __str__(self):
        return f"{self.method} {self.path} -> {self.status_code} ({self.response_time_ms:.1f}ms)"
