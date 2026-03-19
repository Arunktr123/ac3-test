"""
Auth helpers — these exist but are NEVER imported or used in app.py.
This is what AC-3 NOT SATISFIED looks like:
the tools exist, but are not enforced.
"""
from functools import wraps
from flask import session, jsonify


def login_required(f):
    """
    Decorator that SHOULD be on every protected route.
    But it is never used in app.py.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"error": "Authentication required"}), 401
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    """
    Decorator that SHOULD be on every admin route.
    Never used in app.py.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"error": "Authentication required"}), 401
        if session.get("role") != "admin":
            return jsonify({"error": "Admin access required"}), 403
        return f(*args, **kwargs)
    return decorated


def role_required(role: str):
    """
    Role-based access control decorator.
    Never used anywhere in the application.
    """
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if "user_id" not in session:
                return jsonify({"error": "Authentication required"}), 401
            if session.get("role") != role:
                return jsonify({"error": f"Role '{role}' required"}), 403
            return f(*args, **kwargs)
        return decorated
    return decorator


def get_current_user():
    """Returns the logged-in user from session. Never called from routes."""
    return session.get("user_id")


def has_permission(user_id: int, resource: str, action: str) -> bool:
    """
    Permission check function.
    Fully implemented. Never called.
    """
    # In a real app this would query a permissions table
    return False
