"""
ARS Nepal Admin Panel - User Routes
User management endpoints for listing, banning, unbanning, and verifying users
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from datetime import datetime
from sqlalchemy import or_, and_

from models.user import User
from models.report import Report
from utils.formatters import format_response, format_error
from config.database import db_session

# Create blueprint
user_bp = Blueprint("users", __name__)


@user_bp.route("", methods=["GET"])
@jwt_required()
def get_users():
    """Get all users with pagination and filters"""
    try:
        # Get query parameters
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)
        search = request.args.get("search", "").strip()
        status = request.args.get("status", "all")  # all, active, banned, verified
        role = request.args.get("role", "all")  # all, user, creator, admin
        sort_by = request.args.get("sort_by", "created_at")
        order = request.args.get("order", "desc")

        # Validate pagination
        per_page = min(per_page, 100)

        # Build query
        query = db_session.query(User)

        # Apply search filter
        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                or_(
                    User.username.ilike(search_pattern),
                    User.email.ilike(search_pattern),
                    User.display_name.ilike(search_pattern),
                )
            )

        # Apply status filter
        if status == "active":
            query = query.filter(User.is_banned == False)
        elif status == "banned":
            query = query.filter(User.is_banned == True)
        elif status == "verified":
            query = query.filter(User.is_verified == True)

        # Apply role filter
        if role != "all":
            query = query.filter(User.role == role)

        # Apply sorting
        if sort_by == "username":
            query = query.order_by(
                User.username.asc() if order == "asc" else User.username.desc()
            )
        elif sort_by == "followers":
            query = query.order_by(
                User.followers_count.asc()
                if order == "asc"
                else User.followers_count.desc()
            )
        elif sort_by == "videos":
            query = query.order_by(
                User.videos_count.asc() if order == "asc" else User.videos_count.desc()
            )
        else:
            query = query.order_by(
                User.created_at.asc() if order == "asc" else User.created_at.desc()
            )

        # Get total count
        total = query.count()

        # Apply pagination
        offset = (page - 1) * per_page
        users = query.offset(offset).limit(per_page).all()

        return format_response(
            {
                "users": [user.to_dict() for user in users],
                "total": total,
                "page": page,
                "per_page": per_page,
                "total_pages": (total + per_page - 1) // per_page,
            }
        ), 200

    except Exception as e:
        return format_error(f"Failed to get users: {str(e)}"), 500


@user_bp.route("/<user_id>", methods=["GET"])
@jwt_required()
def get_user(user_id):
    """Get user by ID or username"""
    try:
        # Try by ID first, then by username
        user = (
            db_session.query(User)
            .filter((User.id == user_id) | (User.username == user_id))
            .first()
        )

        if not user:
            return format_error("User not found"), 404

        return format_response(user.to_dict()), 200

    except Exception as e:
        return format_error(f"Failed to get user: {str(e)}"), 500


@user_bp.route("/<int:user_id>", methods=["PUT"])
@jwt_required()
def update_user(user_id):
    """Update user"""
    try:
        user = db_session.query(User).get(user_id)

        if not user:
            return format_error("User not found"), 404

        # Get update data
        data = request.get_json()

        # Update fields if provided
        if "username" in data:
            user.username = data["username"]
        if "display_name" in data:
            user.display_name = data["display_name"]
        if "email" in data:
            user.email = data["email"]
        if "bio" in data:
            user.bio = data["bio"]
        if "country" in data:
            user.country = data["country"]
        if "phone" in data:
            user.phone = data["phone"]
        if "is_verified" in data:
            user.is_verified = data["is_verified"]
        if "is_banned" in data:
            user.is_banned = data["is_banned"]
        if "ban_reason" in data:
            user.ban_reason = data["ban_reason"]

        # Save to database
        db_session.commit()

        return format_response(user.to_dict()), 200

    except Exception as e:
        db_session.rollback()
        return format_error(f"Failed to update user: {str(e)}"), 500


@user_bp.route("/<int:user_id>/ban", methods=["POST"])
@jwt_required()
def ban_user(user_id):
    """Ban a user"""
    try:
        # Check if current user has admin role
        claims = get_jwt()
        if claims.get("role") not in ["admin", "super_admin"]:
            return format_error("Admin access required"), 403

        user = db_session.query(User).get(user_id)

        if not user:
            return format_error("User not found"), 404

        if user.is_banned:
            return format_error("User is already banned"), 400

        data = request.get_json() or {}
        reason = data.get("reason", "Violation of terms of service")

        user.is_banned = True
        user.ban_reason = reason
        user.banned_at = datetime.utcnow()
        user.banned_by = int(get_jwt_identity())

        db_session.commit()

        return format_response(
            {"message": "User banned successfully", "user": user.to_dict()}
        ), 200

    except Exception as e:
        return format_error(f"Failed to ban user: {str(e)}"), 500


@user_bp.route("/<int:user_id>/unban", methods=["POST"])
@jwt_required()
def unban_user(user_id):
    """Unban a user"""
    try:
        claims = get_jwt()
        if claims.get("role") not in ["admin", "super_admin"]:
            return format_error("Admin access required"), 403

        user = db_session.query(User).get(user_id)

        if not user:
            return format_error("User not found"), 404

        if not user.is_banned:
            return format_error("User is not banned"), 400

        user.is_banned = False
        user.ban_reason = None
        user.banned_at = None
        user.banned_by = None

        db_session.commit()

        return format_response(
            {"message": "User unbanned successfully", "user": user.to_dict()}
        ), 200

    except Exception as e:
        return format_error(f"Failed to unban user: {str(e)}"), 500


@user_bp.route("/<int:user_id>/verify", methods=["POST"])
@jwt_required()
def verify_user(user_id):
    """Verify a user"""
    try:
        claims = get_jwt()
        if claims.get("role") not in ["admin", "super_admin"]:
            return format_error("Admin access required"), 403

        user = db_session.query(User).get(user_id)

        if not user:
            return format_error("User not found"), 404

        user.is_verified = True

        db_session.commit()

        return format_response(
            {"message": "User verified successfully", "user": user.to_dict()}
        ), 200

    except Exception as e:
        return format_error(f"Failed to verify user: {str(e)}"), 500


@user_bp.route("/<int:user_id>/unverify", methods=["POST"])
@jwt_required()
def unverify_user(user_id):
    """Unverify a user"""
    try:
        claims = get_jwt()
        if claims.get("role") not in ["admin", "super_admin"]:
            return format_error("Admin access required"), 403

        user = db_session.query(User).get(user_id)

        if not user:
            return format_error("User not found"), 404

        user.is_verified = False

        db_session.commit()

        return format_response(
            {"message": "User verification removed", "user": user.to_dict()}
        ), 200

    except Exception as e:
        return format_error(f"Failed to unverify user: {str(e)}"), 500


@user_bp.route("/<int:user_id>/delete", methods=["DELETE"])
@jwt_required()
def delete_user(user_id):
    """Delete a user (soft delete)"""
    try:
        claims = get_jwt()
        if claims.get("role") != "super_admin":
            return format_error("Super admin access required"), 403

        user = db_session.query(User).get(user_id)

        if not user:
            return format_error("User not found"), 404

        # Soft delete
        user.deleted_at = datetime.utcnow()

        db_session.commit()

        return format_response({"message": "User deleted successfully"}), 200

    except Exception as e:
        return format_error(f"Failed to delete user: {str(e)}"), 500


@user_bp.route("/stats", methods=["GET"])
@jwt_required()
def get_user_stats():
    """Get user statistics"""
    try:
        total = db_session.query(User).count()
        active = db_session.query(User).filter(User.is_banned == False).count()
        banned = db_session.query(User).filter(User.is_banned == True).count()
        verified = db_session.query(User).filter(User.is_verified == True).count()

        # New users today
        today = datetime.utcnow().date()
        new_today = (
            db_session.query(User)
            .filter(db_session.query(User).filter(User.created_at >= today).count())
            .count()
        )

        return format_response(
            {
                "total": total,
                "active": active,
                "banned": banned,
                "verified": verified,
                "new_today": new_today,
            }
        ), 200

    except Exception as e:
        return format_error(f"Failed to get stats: {str(e)}"), 500
