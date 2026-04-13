"""
views.py - View functions for the Middleware Demo app.

WHAT IS A VIEW?
  A view is a Python function (or class) that:
    1. Receives an HttpRequest object
    2. Does some work (reads DB, processes data, etc.)
    3. Returns an HttpResponse object

  Views are called by Django's URL router after middleware has processed the request.

HOW DATA FLOWS TO TEMPLATES:
  - We build a Python dictionary called 'context'
  - We pass it to render(request, 'template.html', context)
  - Inside the template, we access dict keys as {{ variable_name }}
"""

from django.shortcuts import render
from django.http import HttpResponse
from .models import RequestLog


def home(request):
    """
    Home page for the middleware demo.

    Demonstrates:
      1. How middleware runs before this view (check your terminal output)
      2. How to pass data from view to template using 'context' dictionary
      3. How to read the request_count session variable set by our middleware
    """

    # -----------------------------------------------------------------------
    # PASSING DATA FROM VIEW TO TEMPLATE
    # -----------------------------------------------------------------------
    # The 'context' dictionary is the bridge between view logic and HTML template.
    # Keys become variable names in the template: {{ title }}, {{ request_count }}, etc.
    context = {
        'title': 'Django Middleware Demo',

        # Read the session variable that our middleware incremented
        # request.session acts like a dictionary; .get() returns a default if key missing
        'request_count': request.session.get('request_count', 0),

        # Fetch the last 10 request logs from the database to display in the table
        # .objects.all()[:10] means "give me all rows, but limit to 10"
        'recent_logs': RequestLog.objects.all()[:10],

        # Explanation text to show in the template
        'middleware_types': [
            {
                'name': 'Class-based Middleware',
                'class': 'RequestLoggerMiddleware',
                'description': (
                    'Uses __init__ (runs once at startup) and __call__ '
                    '(runs on every request). Also supports optional hooks: '
                    'process_view, process_exception, process_template_response.'
                ),
            },
            {
                'name': 'Function-based Middleware',
                'class': 'simple_timing_middleware',
                'description': (
                    'Uses a closure: outer function runs once at startup, '
                    'inner function runs on every request. Simpler to write '
                    'for straightforward tasks.'
                ),
            },
        ],
    }

    # render() combines the template with the context and returns HTML
    # Arguments: (request, template_path, context_dict)
    return render(request, 'middleware_demo/home.html', context)


def trigger_view(request):
    """
    A simple view that just returns an HttpResponse without a template.
    Visit this page multiple times to see the request counter increment
    and new entries appear in the request log table.
    """
    count = request.session.get('request_count', 0)

    html = f"""
    <html>
    <body style="font-family: monospace; padding: 20px; background: #1e1e1e; color: #d4d4d4;">
        <h2>View Triggered!</h2>
        <p>You have made <strong>{count}</strong> requests in this session.</p>
        <p>Check your terminal — you should see the middleware print statements.</p>
        <p>Also open browser DevTools (F12 > Network > Headers) to see:</p>
        <ul>
            <li><code>X-Custom-Middleware</code> header (from RequestLoggerMiddleware)</li>
            <li><code>X-Response-Time-ms</code> header (from simple_timing_middleware)</li>
        </ul>
        <a href="/middleware/">Back to Middleware Home</a>
    </body>
    </html>
    """
    return HttpResponse(html)
