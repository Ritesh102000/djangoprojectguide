"""
views.py - Views for the Caching Demo app.

DJANGO CACHING STRATEGIES (from settings.py CACHES dict):
  1. Memcached      - fastest, requires external memcached server
  2. Filesystem     - stores cache as files on disk
  3. Local-memory   - stores in Python process memory (our demo uses this)
  4. Database       - stores in a database table

CACHE API BASICS:
  from django.core.cache import cache

  cache.set('key', value, timeout=300)   # Store for 300 seconds (5 minutes)
  cache.get('key')                       # Retrieve (returns None if expired/missing)
  cache.get('key', default)              # Retrieve with fallback value
  cache.delete('key')                    # Manually invalidate one entry
  cache.clear()                          # Wipe the entire cache

  cache.set_many({'k1': v1, 'k2': v2})  # Set multiple keys at once
  cache.get_many(['k1', 'k2'])           # Get multiple keys at once

CACHE DECORATORS (automatic view-level caching):
  from django.views.decorators.cache import cache_page
  @cache_page(60 * 15)  # Cache this view for 15 minutes
  def my_view(request): ...

CACHE TIMEOUT:
  None  -> cache forever (never expires)
  0     -> don't cache
  300   -> expire after 300 seconds
"""

import time
from django.shortcuts import render, redirect
from django.core.cache import cache
from django.views.decorators.cache import cache_page
from .models import Article


# How long to cache the articles list (in seconds)
ARTICLES_CACHE_TIMEOUT = 30  # 30 seconds, short so students can see it refresh


def home(request):
    """
    Demonstrates manual low-level caching using the cache API directly.

    Pattern: Cache-Aside (also called Lazy Loading)
      1. Try to get data from cache
      2. If cache MISS (data not in cache): fetch from DB, store in cache
      3. If cache HIT (data found in cache): use cached data directly

    This is the most common and flexible caching pattern.
    """

    # --- Simulate an "expensive" operation ---
    # We'll measure how long each approach takes so students can compare

    # -----------------------------------------------------------------------
    # APPROACH 1: WITHOUT CACHING (hits database every time)
    # -----------------------------------------------------------------------
    start_no_cache = time.time()
    time.sleep(0.05)  # Simulate a slow DB query (50ms delay)
    articles_no_cache = list(Article.objects.all()[:5])
    time_no_cache = (time.time() - start_no_cache) * 1000

    # -----------------------------------------------------------------------
    # APPROACH 2: WITH CACHING (cache-aside pattern)
    # -----------------------------------------------------------------------
    start_with_cache = time.time()

    # Step 1: Try to get from cache first
    cache_key = 'articles_list'  # Unique string key for this cached value
    articles_cached = cache.get(cache_key)

    if articles_cached is None:
        # CACHE MISS: data not in cache (first request, or cache expired)
        # Step 2: Fetch from database
        time.sleep(0.05)  # Same slow DB query
        articles_cached = list(Article.objects.all()[:5])
        # Step 3: Store in cache so next request is fast
        cache.set(cache_key, articles_cached, timeout=ARTICLES_CACHE_TIMEOUT)
        cache_hit = False
        cache_status = f"CACHE MISS — fetched from DB and stored in cache for {ARTICLES_CACHE_TIMEOUT}s"
    else:
        # CACHE HIT: data found in cache — no DB query needed!
        cache_hit = True
        cache_status = "CACHE HIT — served from memory instantly!"

    time_with_cache = (time.time() - start_with_cache) * 1000

    # Build context to pass to template
    context = {
        'title': 'Django Caching Demo',
        'articles': articles_cached,
        'cache_hit': cache_hit,
        'cache_status': cache_status,
        'time_no_cache_ms': round(time_no_cache, 2),
        'time_with_cache_ms': round(time_with_cache, 2),
        'cache_timeout': ARTICLES_CACHE_TIMEOUT,
        'caching_strategies': [
            {
                'name': 'Memcached',
                'backend': 'django.core.cache.backends.memcached.PyMemcacheCache',
                'description': 'Memory-based cache server. Fastest and most efficient. '
                               'Requires installing memcached separately.',
                'best_for': 'High-traffic production sites',
            },
            {
                'name': 'Filesystem Caching',
                'backend': 'django.core.cache.backends.filebased.FileBasedCache',
                'description': 'Cache values stored as separate files in a directory. '
                               'Slower than memory but survives server restarts.',
                'best_for': 'Simple setups without a cache server',
            },
            {
                'name': 'Local-Memory Caching',
                'backend': 'django.core.cache.backends.locmem.LocMemCache',
                'description': 'Default cache. Stores data in Python process memory. '
                               'Very fast but cleared when the server restarts. '
                               'Not shared between multiple server processes.',
                'best_for': 'Development and single-process deployments',
            },
            {
                'name': 'Database Caching',
                'backend': 'django.core.cache.backends.db.DatabaseCache',
                'description': 'Cache data stored in a database table. Works well '
                               'if you have a fast, well-indexed database server.',
                'best_for': 'Apps that already have a fast DB and no cache server',
            },
        ],
    }
    return render(request, 'caching_demo/home.html', context)


def clear_cache(request):
    """Clears the articles cache so students can see a fresh CACHE MISS."""
    cache.delete('articles_list')
    # redirect() sends the browser to a different URL
    return redirect('caching_demo:home')


@cache_page(60 * 2)  # Cache this entire view for 2 minutes
def cached_view_demo(request):
    """
    Demonstrates @cache_page decorator — the easiest way to cache a view.
    The ENTIRE response (HTML) is cached. Django uses the URL as the cache key.

    Reload this page multiple times — notice the timestamp doesn't change
    until the 2-minute cache expires.
    """
    current_time = time.strftime('%H:%M:%S')
    context = {
        'title': 'cache_page Decorator Demo',
        'generated_at': current_time,
        'cache_duration': '2 minutes',
    }
    return render(request, 'caching_demo/cached_view.html', context)


def add_sample_articles(request):
    """Helper view: adds sample articles to the DB so the cache demo has data."""
    if Article.objects.count() == 0:
        sample_data = [
            ('Django Middleware Explained', 'Middleware processes every request and response...', 'Alice'),
            ('Python Caching Strategies', 'Caching dramatically improves web app performance...', 'Bob'),
            ('SQLite vs PostgreSQL', 'Choosing the right database for your project...', 'Charlie'),
            ('Django Sessions Deep Dive', 'Sessions store user-specific data on the server...', 'Diana'),
            ('Model Inheritance in Django', 'Three inheritance styles: abstract, multi-table, proxy...', 'Eve'),
        ]
        for title, content, author in sample_data:
            Article.objects.create(title=title, content=content, author=author)

    return redirect('caching_demo:home')
