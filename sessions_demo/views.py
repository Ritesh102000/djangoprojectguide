"""
views.py - Sessions and Cookies Demo

COOKIES vs SESSIONS — KEY DIFFERENCES:
┌─────────────────┬──────────────────────────────┬──────────────────────────────┐
│                 │ COOKIES                       │ SESSIONS                     │
├─────────────────┼──────────────────────────────┼──────────────────────────────┤
│ Storage         │ Browser (client-side)         │ Server (database/cache)      │
│ Visible to user │ Yes (plain text in browser)   │ No (only session ID in cookie│
│ Size limit      │ ~4 KB                         │ No practical limit           │
│ Security        │ Lower (can be tampered with)  │ Higher (data stays on server)│
│ Control         │ Browser can block cookies     │ Server has full control      │
└─────────────────┴──────────────────────────────┴──────────────────────────────┘

HOW DJANGO SESSIONS WORK:
  1. User visits the site for the first time
  2. Django creates a random unique Session ID (e.g., "abc123xyz...")
  3. Django stores session data IN THE DATABASE under that Session ID
  4. Django sends the Session ID to the browser as a cookie named 'sessionid'
  5. On every future request, the browser sends 'sessionid' cookie back
  6. Django looks up the Session ID in the DB → retrieves the user's data

SESSION API:
  request.session['key'] = value    # Set a session variable
  value = request.session['key']    # Get (raises KeyError if missing)
  value = request.session.get('key', default)  # Get with fallback
  del request.session['key']        # Delete one key
  request.session.flush()           # Delete all session data + session ID
  request.session.clear()           # Delete all keys but keep session ID
  request.session.cycle_key()       # New session ID, keep data (security)

COOKIES API:
  response.set_cookie('name', 'value', max_age=3600)  # Set a cookie
  request.COOKIES.get('name')                         # Read a cookie
  response.delete_cookie('name')                      # Delete a cookie
"""

from django.shortcuts import render, redirect
from django.http import HttpResponse


def home(request):
    """
    Sessions demo home — shows all current session variables and their values.
    """
    # Read everything currently stored in this user's session
    # request.session behaves like a regular Python dictionary
    session_data = dict(request.session)

    # Read cookies from the request
    # request.COOKIES is a plain dict: {'sessionid': '...', 'csrftoken': '...', ...}
    cookie_data = dict(request.COOKIES)

    context = {
        'title': 'Sessions & Cookies Demo',
        'session_data': session_data,
        'cookie_data': cookie_data,
        # The actual session ID Django uses to look up the session in the DB
        'session_key': request.session.session_key,
    }
    return render(request, 'sessions_demo/home.html', context)


# =============================================================================
# SESSION CRUD OPERATIONS
# =============================================================================

def create_session(request):
    """
    CREATE: Store variables in the session.

    request.session acts like a dictionary.
    Django automatically saves it and sends the session ID as a cookie.
    """
    # Store various types of data in the session
    request.session['username'] = 'student_user'
    request.session['course'] = 'Django Unit 4'
    request.session['score'] = 95
    request.session['topics_completed'] = ['Middleware', 'Caching']

    # You can also store any JSON-serialisable Python object
    request.session['preferences'] = {
        'theme': 'dark',
        'language': 'en',
    }

    # Django marks the session as "modified" automatically when you assign values.
    # For mutable objects (lists, dicts) that you mutate IN PLACE,
    # you must manually mark it modified:
    # request.session.modified = True

    return redirect('sessions_demo:home')


def access_session(request):
    """
    READ: Show how to safely read session variables.
    """
    # Safe way: .get() returns None (or a default) instead of raising KeyError
    username = request.session.get('username', 'Guest')
    score = request.session.get('score', 0)
    topics = request.session.get('topics_completed', [])

    context = {
        'title': 'Reading Session Data',
        'username': username,
        'score': score,
        'topics': topics,
        'session_exists': 'username' in request.session,
    }
    return render(request, 'sessions_demo/access.html', context)


def update_session(request):
    """
    UPDATE: Modify an existing session variable.
    Demonstrates mutating both simple values and nested structures.
    """
    if 'score' in request.session:
        # Update a simple value
        request.session['score'] += 5   # Increment score by 5

        # Update a list — Django detects this via the assignment
        topics = request.session.get('topics_completed', [])
        new_topic = 'Sessions'
        if new_topic not in topics:
            topics.append(new_topic)
        # Re-assign to trigger Django's change detection
        request.session['topics_completed'] = topics

        # When modifying NESTED objects in place (dict inside session dict),
        # Django can't detect the change automatically. Force-save it:
        request.session.modified = True

    return redirect('sessions_demo:home')


def delete_session(request):
    """
    DELETE: Remove specific keys or the entire session.

    Use del to remove specific keys.
    Use flush() to destroy the entire session (logs out the user).
    """
    # Delete specific keys using try/except to handle missing keys gracefully
    try:
        del request.session['score']
        del request.session['topics_completed']
    except KeyError:
        pass  # Key didn't exist — that's fine

    return redirect('sessions_demo:home')


def flush_session(request):
    """
    FLUSH: Delete ALL session data AND the session ID itself.
    This is equivalent to logging out — the next request starts a brand new session.
    """
    request.session.flush()
    return redirect('sessions_demo:home')


# =============================================================================
# COOKIE OPERATIONS
# =============================================================================

def set_cookie(request):
    """
    Demonstrates creating cookies using response.set_cookie().

    Cookies are stored in the BROWSER, not the server.
    They are sent with every subsequent request to the same domain.

    set_cookie() parameters:
      key      : name of the cookie
      value    : value to store (must be a string)
      max_age  : lifetime in seconds (None = until browser closes)
      expires  : specific expiry datetime (alternative to max_age)
      path     : URL path the cookie is valid for (default '/')
      domain   : domain the cookie is valid for
      secure   : only send cookie over HTTPS
      httponly : cookie is not accessible via JavaScript (prevents XSS attacks)
      samesite : controls cross-site sending ('Strict', 'Lax', 'None')
    """
    # Create an HttpResponse — we attach the cookie to the response
    response = redirect('sessions_demo:home')

    # Set a cookie that expires in 1 hour (3600 seconds)
    response.set_cookie(
        key='user_preference',
        value='dark_mode',
        max_age=3600,           # Expire after 1 hour
        httponly=True,          # Not accessible via JavaScript (security best practice)
        samesite='Lax',         # Don't send on cross-site requests
    )

    # Set another cookie that expires when the browser closes (no max_age)
    response.set_cookie(
        key='visit_source',
        value='sessions_demo_page',
        max_age=None,           # Session cookie — deleted when browser closes
    )

    return response


def delete_cookie(request):
    """
    Deletes a cookie by setting its max_age to 0.
    The browser will discard it immediately.
    """
    response = redirect('sessions_demo:home')
    response.delete_cookie('user_preference')
    response.delete_cookie('visit_source')
    return response
