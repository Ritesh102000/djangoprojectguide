"""
settings.py - The brain of every Django project.

Every important configuration lives here:
  - Installed apps (which apps Django should load)
  - Middleware list (in order of execution)
  - Database connection
  - Cache configuration
  - Session configuration
  - Template directories

STEP-BY-STEP EXPLANATION:
  When you run `python manage.py runserver`, Django reads THIS file first.
  It loads all apps, middleware, databases, and cache backends listed here.
"""

from pathlib import Path
import os
import django_on_heroku
# ---------------------------------------------------------------------------
# BASE DIRECTORY
# ---------------------------------------------------------------------------
# Build paths inside the project like: BASE_DIR / 'subdir'
# Path(__file__) points to THIS file (settings.py)
# .resolve().parent.parent goes two levels up to the project root folder
BASE_DIR = Path(__file__).resolve().parent.parent


# ---------------------------------------------------------------------------
# SECURITY
# ---------------------------------------------------------------------------
# SECRET_KEY is used for cryptographic signing (sessions, CSRF tokens, etc.)
# NEVER share this key publicly or commit it to version control in production!
SECRET_KEY = 'django-insecure-unit4-learning-key-change-this-in-production'

# DEBUG = True shows detailed error pages. Set to False in production.
DEBUG = os.environ.get('DEBUG', 'False') == 'True'

# ALLOWED_HOSTS lists the domain names this Django site can serve.
# '*' means accept requests from any host (fine for local development).
ALLOWED_HOSTS = ['*']


# ---------------------------------------------------------------------------
# INSTALLED APPS
# ---------------------------------------------------------------------------
# Django loads each app listed here. Order matters for template discovery.
# Built-in Django apps come first, then our custom apps.
INSTALLED_APPS = [
    # --- Django's built-in apps ---
    'django.contrib.admin',         # The /admin/ panel
    'django.contrib.auth',          # User authentication system
    'django.contrib.contenttypes',  # Framework for content types
    'django.contrib.sessions',      # Session framework (stores session data in DB)
    'django.contrib.messages',      # Flash messages (success, error, etc.)
    'django.contrib.staticfiles',   # Serving static files (CSS, JS, images)

    # --- Our custom apps ---
    # Each app teaches a different concept from Unit 4
    'middleware_demo',    # Teaches: Custom Middleware (function & class-based)
    'caching_demo',       # Teaches: Django Caching strategies
    'sessions_demo',      # Teaches: Sessions & Cookies
    'inheritance_demo',   # Teaches: Model Inheritance, ORM, Admin, View-Template, URL-View
]


# ---------------------------------------------------------------------------
# MIDDLEWARE
# ---------------------------------------------------------------------------
# Middleware is a list of "hooks" that process every request AND response.
# The ORDER matters:
#   - On REQUEST: Django processes middleware TOP to BOTTOM
#   - On RESPONSE: Django processes middleware BOTTOM to TOP
#
# Think of it like an onion — request peels inward, response peels outward.
MIDDLEWARE = [
    # 1. SecurityMiddleware - Adds security headers (HTTPS redirects, etc.)
    'django.middleware.security.SecurityMiddleware',
    ###
    'whitenoise.middleware.WhiteNoiseMiddleware', 

    # 2. SessionMiddleware - Enables session support (MUST come before AuthenticationMiddleware)
    'django.contrib.sessions.middleware.SessionMiddleware',

    # 3. CommonMiddleware - Handles URL normalization, browser caching headers
    'django.middleware.common.CommonMiddleware',

    # 4. CsrfViewMiddleware - Protects against Cross-Site Request Forgery attacks
    'django.middleware.csrf.CsrfViewMiddleware',

    # 5. AuthenticationMiddleware - Attaches the logged-in user to each request
    #    DEPENDS ON SessionMiddleware — must come AFTER it
    'django.contrib.auth.middleware.AuthenticationMiddleware',

    # 6. MessageMiddleware - Enables the flash messages framework
    'django.contrib.messages.middleware.MessageMiddleware',

    # 7. XFrameOptionsMiddleware - Prevents clickjacking attacks
    'django.middleware.clickjacking.XFrameOptionsMiddleware',

    # --- Our Custom Middleware (added at the END) ---
    # Class-based custom middleware from middleware_demo app
    'middleware_demo.middleware.RequestLoggerMiddleware',

    # Function-based custom middleware from middleware_demo app
    'middleware_demo.middleware.simple_timing_middleware',
]


# ---------------------------------------------------------------------------
# URL CONFIGURATION
# ---------------------------------------------------------------------------
# Tells Django where to find the main URL patterns file.
ROOT_URLCONF = 'django_project.urls'


# ---------------------------------------------------------------------------
# TEMPLATES
# ---------------------------------------------------------------------------
# Configures how Django finds and renders HTML templates.
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        # DIRS: List of directories to search for templates (project-level)
        'DIRS': [BASE_DIR / 'templates'],
        # APP_DIRS: Also look inside each app's 'templates/' folder
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                # These inject variables into every template automatically:
                'django.template.context_processors.debug',
                'django.template.context_processors.request',  # adds {{ request }}
                'django.contrib.auth.context_processors.auth',  # adds {{ user }}
                'django.contrib.messages.context_processors.messages',  # adds {{ messages }}
            ],
        },
    },
]

WSGI_APPLICATION = 'django_project.wsgi.application'


# ---------------------------------------------------------------------------
# DATABASE CONFIGURATION
# ---------------------------------------------------------------------------
# Django supports multiple databases. The 'default' key is required.
# Here we use SQLite — a file-based database, perfect for learning.
# No installation needed; the db.sqlite3 file is created automatically.
#
# For production, you would change ENGINE to:
#   PostgreSQL: 'django.db.backends.postgresql'
#   MySQL:      'django.db.backends.mysql'
#   Oracle:     'django.db.backends.oracle'
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',   # Use SQLite backend
        'NAME': BASE_DIR / 'db.sqlite3',          # Path to the database file
    }
}


# ---------------------------------------------------------------------------
# CACHE CONFIGURATION
# ---------------------------------------------------------------------------
# Django supports multiple caching backends. Configure ONE strategy here.
# We use local-memory cache (default) — stores cache in Python process memory.
# Fast and needs no setup; but cleared when server restarts.
#
# To switch strategies, replace the BACKEND value:
#   Memcached:        'django.core.cache.backends.memcached.PyMemcacheCache'
#   Filesystem:       'django.core.cache.backends.filebased.FileBasedCache'
#   Database:         'django.core.cache.backends.db.DatabaseCache'
#   Local-memory:     'django.core.cache.backends.locmem.LocMemCache'   <-- we use this
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'unit4-cache',  # A unique name to identify this cache
    }
}


# ---------------------------------------------------------------------------
# SESSION CONFIGURATION
# ---------------------------------------------------------------------------
# Django stores session data in the database by default.
# The session ID is sent to the browser as a cookie named 'sessionid'.
#
# Available backends:
#   'django.contrib.sessions.backends.db'           -> Database (default)
#   'django.contrib.sessions.backends.cache'        -> Cache only
#   'django.contrib.sessions.backends.cached_db'    -> Cache + Database fallback
#   'django.contrib.sessions.backends.file'         -> File system
SESSION_ENGINE = 'django.contrib.sessions.backends.db'

# How long (in seconds) a session lasts without activity.
# 1209600 seconds = 2 weeks (Django default)
SESSION_COOKIE_AGE = 1209600

# If True, session is deleted when browser is closed
SESSION_EXPIRE_AT_BROWSER_CLOSE = False


# ---------------------------------------------------------------------------
# PASSWORD VALIDATION
# ---------------------------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# ---------------------------------------------------------------------------
# INTERNATIONALIZATION
# ---------------------------------------------------------------------------
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Kolkata'  # Set to Indian timezone for our students
USE_I18N = True
USE_TZ = True


# ---------------------------------------------------------------------------
# STATIC FILES
# ---------------------------------------------------------------------------
# URL prefix for serving static files (CSS, JS, images)
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Default primary key field type for models
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
django_on_heroku.settings(locals())