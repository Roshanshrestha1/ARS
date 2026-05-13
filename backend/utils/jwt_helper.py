"""
ARS Nepal Admin Panel - JWT Helper
JWT token generation and validation utilities
"""

from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_jwt,
    get_jwt_identity,
    verify_jwt_in_request,
)
from datetime import datetime, timedelta
import json


def setup_jwt_helper(jwt):
    """Setup JWT configuration"""

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        """Handle expired token"""
        return {
            "error": "Token expired",
            "message": "Please log in again",
            "code": "token_expired",
        }, 401

    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        """Handle invalid token"""
        return {
            "error": "Invalid token",
            "message": "Please provide a valid token",
            "code": "invalid_token",
        }, 401

    @jwt.unauthorized_loader
    def unauthorized_callback(error):
        """Handle missing token"""
        return {
            "error": "Unauthorized",
            "message": "Token is required",
            "code": "no_token",
        }, 401


def generate_tokens(user_id, role, email, username, remember_me=False):
    """Generate access and refresh tokens for user"""

    if remember_me:
        expires = timedelta(days=30)
    else:
        expires = timedelta(hours=24)

    # Access token
    access_token = create_access_token(
        identity=str(user_id),
        additional_claims={"role": role, "email": email, "username": username},
        expires_delta=expires,
    )

    # Refresh token
    refresh_token = create_refresh_token(
        identity=str(user_id), expires_delta=timedelta(days=30)
    )

    return {"access_token": access_token, "refresh_token": refresh_token}


def decode_token_with_validation(token):
    """Decode and validate token"""
    try:
        return decode_token(token)
    except Exception as e:
        return None


def get_token_claims():
    """Get JWT claims from current token"""
    try:
        return get_jwt()
    except Exception:
        return None


def get_token_identity():
    """Get user ID from current token"""
    try:
        return get_jwt_identity()
    except Exception:
        return None


def get_user_info_from_token():
    """Get user info from JWT claims"""
    try:
        claims = get_jwt()
        return {
            "id": claims.get("sub"),
            "role": claims.get("role"),
            "email": claims.get("email"),
            "username": claims.get("username"),
        }
    except Exception:
        return None


def refresh_access_token(current_user):
    """Generate new access token from refresh token"""
    return create_access_token(
        identity=str(current_user.id),
        additional_claims={
            "role": current_user.role,
            "email": current_user.email,
            "username": current_user.username,
        },
        expires_delta=timedelta(hours=24),
    )


def blacklist_token(token):
    """Add token to blacklist (implementation depends on storage)"""
    # In production, would add to Redis or database
    pass


def is_token_blacklisted(token):
    """Check if token is blacklisted"""
    # In production, would check Redis or database
    return False


class TokenManager:
    """Token management utility class"""

    @staticmethod
    def generate(user, remember_me=False):
        """Generate tokens for user"""
        return generate_tokens(
            user.id, user.role, user.email, user.username, remember_me
        )

    @staticmethod
    def validate(token):
        """Validate token"""
        return decode_token_with_validation(token)

    @staticmethod
    def get_user_id(token):
        """Get user ID from token"""
        data = decode_token_with_validation(token)
        return data.get("sub") if data else None

    @staticmethod
    def get_expiry(token):
        """Get token expiry time"""
        data = decode_token_with_validation(token)
        if data:
            exp = data.get("exp")
            if exp:
                return datetime.fromtimestamp(exp)
        return None

    @staticmethod
    def is_expired(token):
        """Check if token is expired"""
        expiry = TokenManager.get_expiry(token)
        if expiry:
            return datetime.utcnow() > expiry
        return True


# Export
__all__ = [
    "setup_jwt_helper",
    "generate_tokens",
    "decode_token_with_validation",
    "get_token_claims",
    "get_token_identity",
    "get_user_info_from_token",
    "refresh_access_token",
    "blacklist_token",
    "is_token_blacklisted",
    "TokenManager",
]
