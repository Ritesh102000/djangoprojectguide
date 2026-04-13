"""
middleware.py - Custom Middleware for the middleware_demo app.

WHAT IS MIDDLEWARE?
  Middleware is a "plugin" that sits between Django's URL router and your views.
  Every single HTTP request passes THROUGH all middleware before reaching the view.
  Every HTTP response passes THROUGH all middleware (in reverse) before going to the browser.

  Think of it like airport security — every passenger (request) must go through
  all checkpoints (middleware) before boarding the plane (view).

TWO WAYS TO WRITE MIDDLEWARE:
  1. Function-based  (simpler, good for small tasks)
  2. Class-based     (more powerful, can hold state, access __init__)

EXECUTION ORDER (for 3 middleware: A, B, C in settings.py):
  REQUEST:   A.__call__ (before) -> B.__call__ (before) -> C.__call__ (before) -> VIEW
  RESPONSE:  C.__call__ (after)  -> B.__call__ (after)  -> A.__call__ (after)  -> BROWSER
"""

import time
import logging

# Set up a logger so we can print messages to the terminal
logger = logging.getLogger(__name__)


# =============================================================================
# 1. CLASS-BASED MIDDLEWARE
# =============================================================================
class RequestLoggerMiddleware:
    """
    Class-based middleware that logs every incoming request.

    CLASS-BASED MIDDLEWARE STRUCTURE:
      __init__(self, get_response):
        - Called ONCE when the server starts up.
        - get_response is a callable provided by Django.
        - Store it as self.get_response so __call__ can use it.

      __call__(self, request):
        - Called ONCE PER REQUEST (every time a browser asks for a page).
        - Code BEFORE self.get_response(request) runs on the way IN (request phase).
        - Code AFTER  self.get_response(request) runs on the way OUT (response phase).

    OPTIONAL HOOK METHODS:
      process_view(self, request, view_func, view_args, view_kwargs):
        - Called just BEFORE the view function is called.
        - You can inspect or modify the view here.

      process_exception(self, request, exception):
        - Called if the view raises an EXCEPTION.
        - Great for custom error logging.

      process_template_response(self, request, response):
        - Called if the response has a render() method (TemplateResponse).
        - You can modify the template context here.
    """

    def __init__(self, get_response):
        """
        One-time setup — called when Django starts the server.
        get_response: a callable that takes a request and returns a response.
                      It represents the rest of the middleware chain + the view.
        """
        self.get_response = get_response
        # You can do one-time setup here, like connecting to external services
        logger.info("RequestLoggerMiddleware initialized (server startup)")

    def __call__(self, request):
        """
        Called on every single request.
        """
        # ---- CODE HERE RUNS BEFORE THE VIEW ----
        # Log the incoming request details
        print(f"\n[MIDDLEWARE] --> Incoming Request: {request.method} {request.path}")
        print(f"[MIDDLEWARE]     User: {request.user}")

        # Track the request count in the session (each user gets their own count)
        request.session['request_count'] = request.session.get('request_count', 0) + 1

        # ---- CALL THE NEXT MIDDLEWARE / VIEW ----
        # This line calls the rest of the middleware chain and eventually the view.
        # The view runs here and produces a response object.
        response = self.get_response(request)

        # ---- CODE HERE RUNS AFTER THE VIEW (on the way back) ----
        # Add a custom header to every response so students can see it in browser DevTools
        response['X-Custom-Middleware'] = 'RequestLoggerMiddleware was here!'
        print(f"[MIDDLEWARE] <-- Response Status: {response.status_code} for {request.path}")

        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        """
        Called just BEFORE the matched view function is executed.

        Parameters:
          view_func  : the actual view function that will handle the request
          view_args  : positional arguments captured from the URL
          view_kwargs: keyword arguments captured from the URL (e.g., {'pk': 5})

        Return None to let Django continue normally.
        Return an HttpResponse to SHORT-CIRCUIT — the view won't run.
        """
        print(f"[MIDDLEWARE] process_view: About to call view '{view_func.__name__}'")
        return None  # Continue normally

    def process_exception(self, request, exception):
        """
        Called if the view raises an unhandled exception.

        Parameters:
          exception: the Exception object that was raised

        Return None to let Django's default error handling take over.
        Return an HttpResponse to handle the error yourself.
        """
        print(f"[MIDDLEWARE] process_exception: {type(exception).__name__}: {exception}")
        return None  # Let Django handle it

    def process_template_response(self, request, response):
        """
        Called if the response contains a TemplateResponse (has a .render() method).
        You can modify the context data here before the template is rendered.

        MUST return the response object.
        """
        if hasattr(response, 'context_data') and response.context_data:
            # Inject middleware info into every template's context
            response.context_data['middleware_message'] = (
                "This data was injected by RequestLoggerMiddleware.process_template_response()"
            )
        return response


# =============================================================================
# 2. FUNCTION-BASED MIDDLEWARE
# =============================================================================
def simple_timing_middleware(get_response):
    """
    Function-based middleware that measures how long each view takes to run.

    FUNCTION-BASED MIDDLEWARE STRUCTURE:
      The outer function (simple_timing_middleware) acts like __init__.
        - Called ONCE at server startup.
        - get_response is Django's callable for the rest of the chain.
        - Returns the inner 'middleware' function.

      The inner function (middleware) acts like __call__.
        - Called ONCE PER REQUEST.
        - Wraps the view execution with your before/after logic.

    This pattern is called a "closure" — the inner function has access to
    get_response from the outer function's scope.
    """

    # --- ONE-TIME SETUP (equivalent to __init__) ---
    print("[TIMING MIDDLEWARE] Initialized at server startup")

    def middleware(request):
        """This inner function runs on every request."""

        # ---- BEFORE THE VIEW: record start time ----
        start_time = time.time()

        # ---- CALL THE VIEW ----
        response = get_response(request)

        # ---- AFTER THE VIEW: calculate elapsed time ----
        elapsed_ms = (time.time() - start_time) * 1000
        print(f"[TIMING MIDDLEWARE] {request.path} took {elapsed_ms:.2f}ms")

        # Add the timing info as a response header (visible in browser DevTools)
        response['X-Response-Time-ms'] = f"{elapsed_ms:.2f}"

        return response

    # Return the inner function — Django will call this on each request
    return middleware
