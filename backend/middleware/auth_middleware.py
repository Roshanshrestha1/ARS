"""
ARS Nepal Admin Panel - Auth Middleware
JWT token validation and authentication middleware
"""

from functools import wraps
from flask import request, jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt, get_jwt_identity
from datetime import datetime

from models.user import User
from config.database import db_session


def setup_auth_middleware(app):
    """Setup authentication middleware"""

    @app.before_request
    def check_auth_for_protected_routes():
        """Check authentication before protected routes"""
        # Skip for auth routes and health check
        if request.path.startswith("/api/auth") or request.path == "/api/health":
            return None

        # For admin routes, JWT will be checked by the @jwt_required decorator
        # This is a placeholder for additional auth logic
        return None


def jwt_required_with_role(*allowed_roles):
    """Decorator to require JWT and specific role"""

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                # Verify JWT
                verify_jwt_in_request()

                # Get JWT claims
                claims = get_jwt()

                # Check role
                user_role = claims.get("role")

                if allowed_roles and user_role not in allowed_roles:
                    return jsonify(
                        {
                            "error": "Forbidden",
                            "message": f"Required role: {', '.join(allowed_roles)}",
                        }
                    ), 403

                return fn(*args, **kwargs)

            except Exception as e:
                return jsonify(
                    {"error": "Unauthorized", "message": "Valid token required"}
                ), 401

        return wrapper

    return decorator


def require_admin(fn):
    """Decorator to require admin role"""
    return jwt_required_with_role("admin", "super_admin")(fn)


def require_super_admin(fn):
    """Decorator to require super_admin role"""
    return jwt_required_with_role("super_admin")(fn)


class AuthMiddleware:
    """Authentication middleware class"""

    @staticmethod
    def validate_token(token):
        """Validate JWT token"""
        try:
            from flask_jwt_extended import decode_token

            return decode_token(token)
        except Exception:
            return None

    @staticmethod
    def get_current_user():
        """Get current authenticated user"""
        try:
            identity = get_jwt_identity()
            return db_session.query(User).get(int(identity))
        except Exception:
            return None

    @staticmethod
    def is_admin():
        """Check if current user is admin"""
        try:
            claims = get_jwt()
            return claims.get("role") in ["admin", "super_admin"]
        except Exception:
            return False

    @staticmethod
    def is_super_admin():
        """Check if current user is super admin"""
        try:
            claims = get_jwt()
            return claims.get("role") == "super_admin"
        except Exception:
            return False


# Export
__all__ = [
    "setup_auth_middleware",
    "jwt_required_with_role",
    "require_admin",
    "require_super_admin",
    "AuthMiddleware",
]
