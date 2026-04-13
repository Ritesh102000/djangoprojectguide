"""
models.py - A simple model to simulate an "expensive" database query.

We use this to demonstrate why caching is valuable:
  WITHOUT cache: every page load hits the database
  WITH cache: first load hits the database; subsequent loads use memory
"""
from django.db import models


class Article(models.Model):
    """
    Represents a news article or blog post.
    Fetching all articles simulates an expensive DB query that benefits from caching.
    """
    title = models.CharField(max_length=200)
    content = models.TextField()
    author = models.CharField(max_length=100)
    # auto_now_add=True: automatically sets this field to now when the record is created
    created_at = models.DateTimeField(auto_now_add=True)
    # views_count simulates popularity — incremented on each read (without cache, every hit = DB write)
    views_count = models.IntegerField(default=0)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title
