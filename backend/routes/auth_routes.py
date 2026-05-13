"""
ARS Nepal Admin Panel - Authentication Routes
Login, logout, and JWT token management
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    jwt_required,
    get_jwt_identity,
    get_jwt,
)
from datetime import datetime, timedelta
import re

from models.user import User
from utils.jwt_helper import generate_tokens, decode_token
from utils.formatters import format_response, format_error
from config.database import db_session

# Create blueprint
auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["POST"])
def login():
    """Admin login endpoint"""
    try:
        data = request.get_json()

        if not data:
            return format_error("Invalid request data"), 400

        email = data.get("email", "").strip().lower()
        password = data.get("password", "")
        remember_me = data.get("remember_me", False)

        # Validate required fields
        if not email or not password:
            return format_error("Email and password are required"), 400

        # Validate email format
        if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email):
            return format_error("Invalid email format"), 400

        # Find user by email
        user = db_session.query(User).filter_by(email=email).first()

        if not user:
            return format_error("Invalid email or password"), 401

        # Verify password
        if not user.check_password(password):
            return format_error("Invalid email or password"), 401

        # Check if user is admin
        if user.role not in ["admin", "super_admin"]:
            return format_error("Access denied. Admin role required."), 403

        # Check if user is banned
        if user.is_banned:
            return format_error("Account is banned. Contact support."), 403

        # Update login stats
        user.last_login = datetime.utcnow()
        user.login_count += 1
        db_session.commit()

        # Generate tokens
        if remember_me:
            expires = timedelta(days=30)
        else:
            expires = timedelta(hours=24)

        access_token = create_access_token(
            identity=str(user.id),
            additional_claims={
                "role": user.role,
                "email": user.email,
                "username": user.username,
            },
            expires_delta=expires,
        )

        refresh_token = create_refresh_token(
            identity=str(user.id), expires_delta=timedelta(days=30)
        )

        return format_response(
            {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "user": user.to_dict(include_stats=False),
            }
        ), 200

    except Exception as e:
        return format_error(f"Login failed: {str(e)}"), 500


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token"""
    try:
        identity = get_jwt_identity()
        user = db_session.query(User).get(int(identity))

        if not user:
            return format_error("User not found"), 404

        if not user.is_admin():
            return format_error("Access denied"), 403

        if user.is_banned:
            return format_error("Account is banned"), 403

        # Generate new access token
        access_token = create_access_token(
            identity=str(user.id),
            additional_claims={
                "role": user.role,
                "email": user.email,
                "username": user.username,
            },
            expires_delta=timedelta(hours=24),
        )

        return format_response(
            {"access_token": access_token, "user": user.to_dict(include_stats=False)}
        ), 200

    except Exception as e:
        return format_error(f"Token refresh failed: {str(e)}"), 500


@auth_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout():
    """Logout endpoint (client should remove tokens)"""
    return format_response({"message": "Logged out successfully"}), 200


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_current_user():
    """Get current authenticated user"""
    try:
        identity = get_jwt_identity()
        user = db_session.query(User).get(int(identity))

        if not user:
            return format_error("User not found"), 404

        return format_response(user.to_dict()), 200

    except Exception as e:
        return format_error(f"Failed to get user: {str(e)}"), 500


@auth_bp.route("/change-password", methods=["POST"])
@jwt_required()
def change_password():
    """Change password endpoint"""
    try:
        identity = get_jwt_identity()
        user = db_session.query(User).get(int(identity))

        if not user:
            return format_error("User not found"), 404

        data = request.get_json()
        current_password = data.get("current_password", "")
        new_password = data.get("new_password", "")

        if not current_password or not new_password:
            return format_error("Current and new password are required"), 400

        if not user.check_password(current_password):
            return format_error("Current password is incorrect"), 400

        if len(new_password) < 8:
            return format_error("New password must be at least 8 characters"), 400

        user.set_password(new_password)
        db_session.commit()

        return format_response({"message": "Password changed successfully"}), 200

    except Exception as e:
        return format_error(f"Password change failed: {str(e)}"), 500
