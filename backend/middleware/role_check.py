"""
ARS Nepal Admin Panel - Role Check Middleware
"""

from functools import wraps
from flask import request, jsonify
from flask_jwt_extended import get_jwt


def setup_role_check(app):
    """Setup role check middleware"""
    pass


def role_required(*allowed_roles):
    """Decorator to check if user has required role"""

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                claims = get_jwt()
                user_role = claims.get("role")
                if allowed_roles and user_role not in allowed_roles:
                    return jsonify(
                        {
                            "error": "Forbidden",
                            "message": f"This action requires: {', '.join(allowed_roles)}",
                        }
                    ), 403
                return fn(*args, **kwargs)
            except Exception:
                return jsonify({"error": "Unauthorized"}), 401

        return wrapper

    return decorator


def admin_required(fn):
    """Decorator to require admin role"""
    return role_required("admin", "super_admin")(fn)


def super_admin_required(fn):
    """Decorator to require super_admin role"""
    return role_required("super_admin")(fn)


class RoleChecker:
    @staticmethod
    def has_role(required_role):
        try:
            claims = get_jwt()
            user_role = claims.get("role")
            if required_role == "super_admin":
                return user_role == "super_admin"
            elif required_role == "admin":
                return user_role in ["admin", "super_admin"]
            return user_role == required_role
        except Exception:
            return False
