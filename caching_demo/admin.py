from django.contrib import admin
from .models import Article


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'views_count', 'created_at')
    list_filter = ('author',)
    search_fields = ('title', 'content')
