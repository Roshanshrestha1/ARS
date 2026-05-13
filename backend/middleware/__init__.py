"""
ARS Nepal Admin Panel - Role Check Middleware
Admin role verification middleware
"""

from functools import wraps
from flask import request, jsonify
from flask_jwt_extended import get_jwt, verify_jwt_in_request

from models.user import User
from config.database import db_session


def setup_role_check(app):
    """Setup role check middleware"""

    @app.before_request
    def check_admin_role():
        """Check admin role for admin routes"""
        if request.path.startswith("/api/admin/"):
            # JWT check will handle this via decorator
            return None

        return None


def role_required(*allowed_roles):
    """Decorator to check if user has required role"""

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                # Verify JWT is present
                verify_jwt_in_request()

                # Get claims
                claims = get_jwt()
                user_role = claims.get("role")

                # Check role
                if allowed_roles and user_role not in allowed_roles:
                    return jsonify(
                        {
                            "error": "Forbidden",
                            "message": f"This action requires: {', '.join(allowed_roles)}",
                        }
                    ), 403

                return fn(*args, **kwargs)

            except Exception as e:
                return jsonify(
                    {"error": "Unauthorized", "message": "Valid token required"}
                ), 401

        return wrapper

    return decorator


def admin_required(fn):
    """Decorator to require admin role"""
    return role_required("admin", "super_admin")(fn)


def super_admin_required(fn):
    """Decorator to require super_admin role"""
    return role_required("super_admin")(fn)


class RoleChecker:
    """Role checker utility class"""

    @staticmethod
    def has_role(required_role):
        """Check if current user has required role"""
        try:
            claims = get_jwt()
            user_role = claims.get("role")

            if required_role == "super_admin":
                return user_role == "super_admin"
            elif required_role == "admin":
                return user_role in ["admin", "super_admin"]
            else:
                return user_role == required_role

        except Exception:
            return False

    @staticmethod
    def can_ban():
        """Check if user can ban others"""
        return RoleChecker.has_role("admin")

    @staticmethod
    def can_delete():
        """Check if user can delete content"""
        return RoleChecker.has_role("admin")

    @staticmethod
    def can_manage_settings():
        """Check if user can manage settings"""
        return RoleChecker.has_role("super_admin")

    @staticmethod
    def can_verify_users():
        """Check if user can verify users"""
        return RoleChecker.has_role("admin")

    @staticmethod
    def can_view_analytics():
        """Check if user can view analytics"""
        return RoleChecker.has_role("admin")


# Permission mapping
PERMISSIONS = {
    "view_dashboard": ["admin", "super_admin"],
    "view_users": ["admin", "super_admin"],
    "manage_users": ["admin", "super_admin"],
    "delete_users": ["super_admin"],
    "view_videos": ["admin", "super_admin"],
    "manage_videos": ["admin", "super_admin"],
    "delete_videos": ["admin", "super_admin"],
    "view_reports": ["admin", "super_admin"],
    "manage_reports": ["admin", "super_admin"],
    "send_notifications": ["admin", "super_admin"],
    "view_analytics": ["admin", "super_admin"],
    "manage_settings": ["super_admin"],
    "view_settings": ["admin", "super_admin"],
    "manage_banned_words": ["admin", "super_admin"],
}


def has_permission(permission):
    """Check if current user has a specific permission"""
    allowed_roles = PERMISSIONS.get(permission, [])
    return RoleChecker.has_role(allowed_roles[0]) if allowed_roles else False


# Export
__all__ = [
    "setup_role_check",
    "role_required",
    "admin_required",
    "super_admin_required",
    "RoleChecker",
    "has_permission",
    "PERMISSIONS",
]
