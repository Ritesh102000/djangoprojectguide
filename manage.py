#!/usr/bin/env python
"""
manage.py - Django's command-line utility for administrative tasks.

HOW TO USE:
  python manage.py runserver        -> Start the development server
  python manage.py makemigrations   -> Create migration files from model changes
  python manage.py migrate          -> Apply migrations to the database
  python manage.py createsuperuser  -> Create an admin user
  python manage.py shell            -> Open interactive Python shell with Django loaded
"""
import os
import sys


def main():
    """Run administrative tasks."""
    # Tell Django which settings file to use
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_project.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Make sure it's installed: pip install django"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
