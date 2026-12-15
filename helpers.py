from functools import wraps

from flask import request, session

from ..services.errors import AuthError, Forbidden


def json_body():
    """Return the JSON body as a dict, or {} if it is missing or not an object."""
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            raise AuthError("Please log in first")
        return view(*args, **kwargs)

    return wrapper


def role_required(role):
    """Require a logged-in user with the given role (403 otherwise)."""

    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(*args, **kwargs):
            if session.get("role") != role:
                raise Forbidden("You do not have permission to do this")
            return view(*args, **kwargs)

        return wrapper

    return decorator


def current_user_id():
    return session["user_id"]
