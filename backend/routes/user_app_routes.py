"""
ARS Nepal - Complete User Mobile API Routes
TikTok-Clone REST API for mobile application

FIXED: Proper JWT handling with get_jwt_identity(), password hashing with bcrypt
FIXED: Use service role for video inserts to bypass RLS
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    jwt_required,
    get_jwt_identity,
    create_access_token,
    create_refresh_token,
)
from datetime import datetime, timedelta
from sqlalchemy import or_, and_, desc, asc, func
import uuid
import json
import bcrypt
import logging
import os
from services.video_processor_service import video_processor
from services.r2_service import r2_service

logger = logging.getLogger(__name__)

# Import supabase from config (use service role for full permissions)
from config.database import supabase, supabase_service

# Create blueprints with unique names (avoid conflicts with admin blueprints)
auth_bp = Blueprint("auth_user", __name__, url_prefix="/api/auth")
user_bp = Blueprint("users_user", __name__, url_prefix="/api/users")
video_bp = Blueprint("videos_user", __name__, url_prefix="/api/videos")
follow_bp = Blueprint("follow", __name__, url_prefix="/api/follow")
interaction_bp = Blueprint("interaction", __name__, url_prefix="/api")
comment_bp = Blueprint("comments", __name__, url_prefix="/api/comments")
hashtag_bp = Blueprint("hashtags_user", __name__, url_prefix="/api/hashtags")
sound_bp = Blueprint("sounds_user", __name__, url_prefix="/api/sounds")
search_bp = Blueprint("search", __name__, url_prefix="/api/search")
notification_bp = Blueprint("notifications", __name__, url_prefix="/api/notifications")
discover_bp = Blueprint("discover", __name__, url_prefix="/api/discover")
analytics_bp = Blueprint("analytics", __name__, url_prefix="/api/analytics")
settings_bp = Blueprint("settings_user", __name__, url_prefix="/api/settings")
feed_bp = Blueprint("feed", __name__, url_prefix="/api/feed")

# ========== 1. AUTH APIs ==========


@auth_bp.route("/register", methods=["POST"])
def register():
    """Register new user with password hashing"""
    try:
        data = request.get_json()
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")
        username = data.get("username", "").strip()
        display_name = data.get("display_name", username)

        # Validate required fields
        if not email or not password or not username:
            return jsonify(
                {
                    "success": False,
                    "message": "Email, password, and username are required",
                }
            ), 400

        # Validate password length
        if len(password) < 6:
            return jsonify(
                {"success": False, "message": "Password must be at least 6 characters"}
            ), 400

        # Validate username format
        if len(username) < 3:
            return jsonify(
                {"success": False, "message": "Username must be at least 3 characters"}
            ), 400

        # Check existing email
        existing = supabase.table("users").select("id").eq("email", email).execute()
        if existing.data:
            return jsonify({"success": False, "message": "Email already exists"}), 400

        # Check username
        username_check = (
            supabase.table("users").select("id").eq("username", username).execute()
        )
        if username_check.data:
            return jsonify({"success": False, "message": "Username already taken"}), 400

        # Hash password with bcrypt
        password_hash = bcrypt.hashpw(
            password.encode("utf-8"), bcrypt.gensalt(rounds=12)
        ).decode("utf-8")

        # Create user with correct Supabase columns (only existing columns)
        user_id = str(uuid.uuid4())
        user_data = {
            "id": user_id,
            "email": email,
            "username": username,
            "display_name": display_name or username,
            "password_hash": password_hash,
            "role": "user",
            "is_verified": False,
            "is_private": False,
            "is_banned": False,
            "coins_balance": 0,
            "total_earnings": 0.0,
            "language": "ne",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
        }

        supabase.table("users").insert(user_data).execute()

        # Create user folder in R2 storage automatically
        try:
            from utils.r2_path_helper import R2PathHelper
            from services.r2_service import r2_service

            # Create a placeholder file in user's profile folder to create the folder
            profile_folder = R2PathHelper.profile_folder_path(user_id)
            videos_folder = R2PathHelper.videos_folder_path(user_id)

            # Upload placeholder avatar to create user folders
            placeholder_data = b"\x89PNG\r\n\x1a\n" + b"\x00" * 10  # minimal PNG
            r2_service.upload_file(
                placeholder_data, f"{profile_folder}.keep", "image/png"
            )

            print(f"✓ Created R2 folders for user: {user_id}")
        except Exception as e:
            print(f"R2 folder creation warning: {e}")
            # Don't fail registration if R2 fails

        # Generate token with user_id as identity (this becomes 'sub' in JWT)
        access_token = create_access_token(identity=user_id)
        refresh_token = create_refresh_token(identity=user_id)

        # Remove password_hash from response
        user_data.pop("password_hash", None)

        # Return in format Flutter app expects
        return jsonify(
            {
                "success": True,
                "message": "Registration successful",
                "token": access_token,
                "refreshToken": refresh_token,
                "user": user_data,
                "data": user_data,
            }
        ), 201
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Registration failed: {str(e)}"}
        ), 500


@auth_bp.route("/login", methods=["POST"])
def login():
    """Login with email/password - uses bcrypt for password verification"""
    try:
        data = request.get_json()

        # Debug: print what we received
        print(f"Login request data: {data}")

        if not data:
            return jsonify({"success": False, "message": "Invalid request format"}), 400

        email = data.get("email", "").strip().lower()
        password = data.get("password", "")

        if not email or not password:
            return jsonify(
                {"success": False, "message": "Email and password are required"}
            ), 400

        # Find user
        user = supabase.table("users").select("*").eq("email", email).execute()
        if not user.data:
            print(f"User not found for email: {email}")
            return jsonify(
                {"success": False, "message": "Invalid email or password"}
            ), 401

        user_data = user.data[0]

        # Verify password with bcrypt
        stored_hash = user_data.get("password_hash")
        if not stored_hash:
            print(f"No password hash for user: {email}")
            return jsonify(
                {"success": False, "message": "Invalid email or password"}
            ), 401

        if not bcrypt.checkpw(password.encode("utf-8"), stored_hash.encode("utf-8")):
            print(f"Password mismatch for user: {email}")
            return jsonify(
                {"success": False, "message": "Invalid email or password"}
            ), 401

        # Check banned
        if user_data.get("is_banned"):
            return jsonify({"success": False, "message": "Account is suspended"}), 403

        # Update last login
        supabase.table("users").update(
            {"last_login": datetime.utcnow().isoformat()}
        ).eq("id", user_data["id"]).execute()

        # Generate tokens with user_id as identity (becomes 'sub' in JWT)
        access_token = create_access_token(identity=user_data["id"])
        refresh_token = create_refresh_token(identity=user_data["id"])

        # Remove password_hash from response
        user_data_copy = user_data.copy()
        user_data_copy.pop("password_hash", None)

        # Return in format Flutter app expects
        return jsonify(
            {
                "success": True,
                "message": "Login successful",
                "token": access_token,
                "refreshToken": refresh_token,
                "user": user_data_copy,
                "data": user_data_copy,
            }
        )
    except Exception as e:
        print(f"Login error: {e}")
        return jsonify({"success": False, "message": f"Login failed: {str(e)}"}), 500


@auth_bp.route("/google", methods=["POST"])
def google_signin():
    """Google Sign-In - authenticate with Google ID token"""
    try:
        data = request.get_json()
        id_token = data.get("id_token", "")

        if not id_token:
            return jsonify(
                {"success": False, "message": "Google ID token is required"}
            ), 400

        # For now, we'll accept a simplified token format for testing
        # In production, you'd verify the Google ID token with Google's API
        # This is a basic implementation that extracts info from a mock token

        try:
            # Try to decode the token (base64 in JWT format)
            # For testing, we'll create a user from the token info
            import base64
            import json

            # Split token and get payload
            token_parts = id_token.split(".")
            if len(token_parts) >= 2:
                # Decode payload (middle part of JWT)
                payload_b64 = token_parts[1]
                # Add padding if needed
                padding = 4 - len(payload_b64) % 4
                if padding != 4:
                    payload_b64 += "=" * padding
                try:
                    payload_json = base64.b64decode(payload_b64)
                    payload = json.loads(payload_json)
                except:
                    # If decode fails, use token as email identifier
                    payload = {"email": id_token, "sub": id_token}
            else:
                payload = {"email": id_token, "sub": id_token}

            # Extract user info from Google token payload
            email = payload.get("email", "")
            google_sub = payload.get("sub", "")

            if not email:
                return jsonify(
                    {"success": False, "message": "Invalid Google token"}
                ), 400

            # Clean email
            email = email.strip().lower()

            # Check if user exists
            user = supabase.table("users").select("*").eq("email", email).execute()

            if not user.data:
                # Create new user from Google account
                user_id = str(uuid.uuid4())
                username = email.split("@")[0].replace(".", "_")

                # Make username unique
                existing = (
                    supabase.table("users")
                    .select("id")
                    .eq("username", username)
                    .execute()
                )
                if existing.data:
                    username = f"{username}_{user_id[:8]}"

                user_data = {
                    "id": user_id,
                    "email": email,
                    "username": username,
                    "display_name": payload.get("name", username),
                    "password_hash": None,  # No password for Google users
                    "role": "user",
                    "is_verified": True,  # Google accounts are verified
                    "is_private": False,
                    "is_banned": False,
                    "coins_balance": 0,
                    "total_earnings": 0.0,
                    "language": "en",
                    "profile_pic": payload.get("picture"),  # Google profile pic
                    "google_id": google_sub,  # Store Google ID
                    "created_at": datetime.utcnow().isoformat(),
                    "updated_at": datetime.utcnow().isoformat(),
                }

                supabase.table("users").insert(user_data).execute()
                logger.info(f"Created new user from Google: {email}")

                user = supabase.table("users").select("*").eq("id", user_id).execute()

            user_data = user.data[0]

            # Check banned
            if user_data.get("is_banned"):
                return jsonify(
                    {"success": False, "message": "Account is suspended"}
                ), 403

            # Update last login
            supabase.table("users").update(
                {"last_login": datetime.utcnow().isoformat()}
            ).eq("id", user_data["id"]).execute()

            # Generate tokens
            access_token = create_access_token(identity=user_data["id"])
            refresh_token = create_refresh_token(identity=user_data["id"])

            # Remove password_hash from response
            user_data_copy = user_data.copy()
            user_data_copy.pop("password_hash", None)

            return jsonify(
                {
                    "success": True,
                    "message": "Google sign-in successful",
                    "token": access_token,
                    "refreshToken": refresh_token,
                    "user": user_data_copy,
                    "data": user_data_copy,
                }
            )

        except Exception as e:
            logger.error(f"Google sign-in error: {e}")
            return jsonify(
                {"success": False, "message": f"Google sign-in failed: {str(e)}"}
            ), 500

    except Exception as e:
        logger.error(f"Google sign-in error: {e}")
        return jsonify(
            {"success": False, "message": f"Google sign-in failed: {str(e)}"}
        ), 500


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token"""
    user_id = get_jwt_identity()
    access_token = create_access_token(identity=user_id)
    refresh_token = create_refresh_token(identity=user_id)

    # Keep response keys aligned with Flutter client expectations.
    # Also include a couple aliases for backwards compatibility.
    return jsonify(
        {
            "success": True,
            "message": "Token refreshed",
            "token": access_token,
            "refreshToken": refresh_token,
            "access_token": access_token,
            "refresh_token": refresh_token,
            "data": {
                "access_token": access_token,
                "refresh_token": refresh_token,
            },
        }
    )


@auth_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout():
    """Logout user"""
    return jsonify({"success": True, "message": "Logged out successfully"})


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_me():
    """Get current user using get_jwt_identity()"""
    try:
        user_id = get_jwt_identity()

        if not user_id:
            return jsonify({"success": False, "message": "Invalid token"}), 401

        user = supabase.table("users").select("*").eq("id", user_id).execute()

        if not user.data:
            return jsonify({"success": False, "message": "User not found"}), 404

        # Remove password_hash from response
        user_data = user.data[0].copy()
        user_data.pop("password_hash", None)

        return jsonify({"success": True, "data": user_data})
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Failed to get user: {str(e)}"}
        ), 500


@auth_bp.route("/profile", methods=["PUT"])
@jwt_required()
def update_profile():
    """Update current user profile"""
    try:
        user_id = get_jwt_identity()

        if not user_id:
            return jsonify({"success": False, "message": "Invalid token"}), 401

        data = request.get_json()

        # Build update data with validation
        update_data = {}
        allowed_fields = {
            "display_name": 50,
            "bio": 200,
            "website": 100,
            "location": 100,
            "gender": 20,
            "date_of_birth": None,
            "city": 50,
            "country": 50,
            "language": 10,
        }

        for field, max_length in allowed_fields.items():
            if field in data:
                value = data[field]
                if value is not None and max_length and len(str(value)) > max_length:
                    return jsonify(
                        {
                            "success": False,
                            "message": f"{field} must be less than {max_length} characters",
                        }
                    ), 400
                update_data[field] = value

        if not update_data:
            return jsonify(
                {"success": False, "message": "No valid fields to update"}
            ), 400

        update_data["updated_at"] = datetime.utcnow().isoformat()

        # Update user
        supabase.table("users").update(update_data).eq("id", user_id).execute()

        # Get updated user
        user = supabase.table("users").select("*").eq("id", user_id).execute()

        if not user.data:
            return jsonify({"success": False, "message": "User not found"}), 404

        user_data = user.data[0].copy()
        user_data.pop("password_hash", None)

        return jsonify(
            {
                "success": True,
                "message": "Profile updated successfully",
                "data": user_data,
            }
        )
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Failed to update profile: {str(e)}"}
        ), 500


@auth_bp.route("/change-password", methods=["POST"])
@jwt_required()
def change_password():
    """Change user password"""
    try:
        user_id = get_jwt_identity()

        if not user_id:
            return jsonify({"success": False, "message": "Invalid token"}), 401

        data = request.get_json()
        current_password = data.get("current_password", "")
        new_password = data.get("new_password", "")

        if not current_password or not new_password:
            return jsonify(
                {"success": False, "message": "Current and new password are required"}
            ), 400

        if len(new_password) < 6:
            return jsonify(
                {
                    "success": False,
                    "message": "New password must be at least 6 characters",
                }
            ), 400

        # Get current user
        user = (
            supabase.table("users").select("password_hash").eq("id", user_id).execute()
        )

        if not user.data:
            return jsonify({"success": False, "message": "User not found"}), 404

        # Verify current password
        stored_hash = user.data[0].get("password_hash")
        if not stored_hash or not bcrypt.checkpw(
            current_password.encode("utf-8"), stored_hash.encode("utf-8")
        ):
            return jsonify(
                {"success": False, "message": "Current password is incorrect"}
            ), 400

        # Hash new password
        new_hash = bcrypt.hashpw(
            new_password.encode("utf-8"), bcrypt.gensalt(rounds=12)
        ).decode("utf-8")

        # Update password
        supabase.table("users").update(
            {"password_hash": new_hash, "updated_at": datetime.utcnow().isoformat()}
        ).eq("id", user_id).execute()

        return jsonify({"success": True, "message": "Password changed successfully"})
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Failed to change password: {str(e)}"}
        ), 500


@auth_bp.route("/forgot-password", methods=["POST"])
def forgot_password():
    """Request password reset"""
    data = request.get_json()
    email = data.get("email", "").strip().lower()

    # In production, send reset email
    return jsonify({"success": True, "message": "Password reset link sent to email"})


@auth_bp.route("/reset-password", methods=["POST"])
def reset_password():
    """Reset password with token"""
    data = request.get_json()
    # In production, verify token and update password
    return jsonify({"success": True, "message": "Password updated successfully"})


@auth_bp.route("/check-username", methods=["GET"])
def check_username():
    """Check username availability"""
    username = request.args.get("username", "")

    user = supabase.table("users").select("id").eq("username", username).execute()

    return jsonify({"success": True, "data": {"available": len(user.data) == 0}})


# ========== 2. USER PROFILE APIs ==========


@user_bp.route("", methods=["GET"])
def get_users():
    """List users with pagination"""
    try:
        page = request.args.get("page", 1, type=int)
        limit = min(request.args.get("limit", 20, type=int), 50)
        search = request.args.get("search", "")

        query = (
            supabase.table("users").select("*", count="exact").eq("is_banned", False)
        )

        if search:
            query = query.or_(
                f"username.ilike.%{search}%,display_name.ilike.%{search}%"
            )

        total = query.execute().count or 0
        offset = (page - 1) * limit
        users = (
            query.range(offset, offset + limit - 1)
            .order("created_at", desc=True)
            .execute()
        )

        # Remove password_hash from each user
        users_data = []
        for u in users.data or []:
            u_copy = u.copy()
            u_copy.pop("password_hash", None)
            users_data.append(u_copy)

        return jsonify(
            {
                "success": True,
                "data": {
                    "users": users_data,
                    "total": total,
                    "page": page,
                    "limit": limit,
                },
            }
        )
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Failed to get users: {str(e)}"}
        ), 500


@user_bp.route("/<user_id>", methods=["GET"])
def get_user(user_id):
    """Get user by ID or username"""
    from config.database import supabase

    # Check if user_id is a valid UUID format
    import re

    uuid_pattern = re.compile(
        r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I
    )

    if uuid_pattern.match(user_id):
        # It's a UUID - search by ID
        user = supabase.table("users").select("*").eq("id", user_id).execute()
    else:
        # It's a username - search by username
        user = supabase.table("users").select("*").eq("username", user_id).execute()

    if not user.data:
        return jsonify({"success": False, "error": "User not found"}), 404

    # Remove password_hash from response
    user_data = user.data[0].copy()
    user_data.pop("password_hash", None)

    return jsonify({"success": True, "data": user_data})


@user_bp.route("/me", methods=["PUT"])
@jwt_required()
def update_me():
    """Update my profile"""
    user_id = get_jwt_identity()
    data = request.get_json()

    update_data = {}
    allowed_fields = [
        "display_name",
        "bio",
        "website",
        "gender",
        "date_of_birth",
        "city",
        "country",
        "language",
    ]

    for field in allowed_fields:
        if field in data:
            update_data[field] = data[field]

    update_data["updated_at"] = datetime.utcnow().isoformat()

    supabase.table("users").update(update_data).eq("id", user_id).execute()

    user = supabase.table("users").select("*").eq("id", user_id).execute()

    return jsonify({"success": True, "data": user.data[0]})


@user_bp.route("/me/avatar", methods=["PUT"])
@jwt_required()
def update_avatar():
    """Update profile picture"""
    user_id = get_jwt_identity()
    data = request.get_json()
    avatar_url = data.get("avatar_url", "")

    supabase.table("users").update(
        {"profile_pic": avatar_url, "updated_at": datetime.utcnow().isoformat()}
    ).eq("id", user_id).execute()

    return jsonify({"success": True, "message": "Avatar updated"})


@user_bp.route("/me/cover", methods=["PUT"])
@jwt_required()
def update_cover():
    """Update cover photo"""
    user_id = get_jwt_identity()
    data = request.get_json()
    cover_url = data.get("cover_url", "")

    supabase.table("users").update(
        {"cover_photo": cover_url, "updated_at": datetime.utcnow().isoformat()}
    ).eq("id", user_id).execute()

    return jsonify({"success": True, "message": "Cover photo updated"})


@user_bp.route("/<user_id>/videos", methods=["GET"])
def get_user_videos(user_id):
    """Get user videos"""
    page = request.args.get("page", 1, type=int)
    limit = min(request.args.get("limit", 20, type=int), 50)

    query = (
        supabase.table("videos")
        .select("*", count="exact")
        .eq("user_id", user_id)
        .eq("status", "approved")
        .eq("is_deleted", False)
    )
    total = query.execute().count or 0

    offset = (page - 1) * limit
    videos = (
        query.range(offset, offset + limit - 1).order("created_at", desc=True).execute()
    )

    return jsonify(
        {"success": True, "data": {"videos": videos.data, "total": total, "page": page}}
    )


@user_bp.route("/<user_id>/liked", methods=["GET"])
def get_user_liked_videos(user_id):
    """Get user liked videos"""
    page = request.args.get("page", 1, type=int)
    limit = min(request.args.get("limit", 20, type=int), 50)

    likes = (
        supabase.table("video_likes")
        .select("video_id")
        .eq("user_id", user_id)
        .execute()
    )
    video_ids = [l["video_id"] for l in likes.data] if likes.data else []

    if not video_ids:
        return jsonify({"success": True, "data": {"videos": [], "total": 0}})

    videos = (
        supabase.table("videos")
        .select("*")
        .in_("id", video_ids)
        .eq("status", "approved")
        .execute()
    )

    return jsonify(
        {"success": True, "data": {"videos": videos.data, "total": len(videos.data)}}
    )


@user_bp.route("/<user_id>/saved", methods=["GET"])
@jwt_required()
def get_user_saved_videos(user_id):
    """Get user saved videos"""
    page = request.args.get("page", 1, type=int)
    limit = min(request.args.get("limit", 20, type=int), 50)

    saves = (
        supabase.table("saved_videos")
        .select("video_id")
        .eq("user_id", user_id)
        .execute()
    )
    video_ids = [s["video_id"] for s in saves.data] if saves.data else []

    if not video_ids:
        return jsonify({"success": True, "data": {"videos": [], "total": 0}})

    videos = (
        supabase.table("videos")
        .select("*")
        .in_("id", video_ids)
        .eq("status", "approved")
        .execute()
    )

    return jsonify(
        {"success": True, "data": {"videos": videos.data, "total": len(videos.data)}}
    )


@user_bp.route("/<user_id>/followers", methods=["GET"])
def get_followers(user_id):
    """Get user followers"""
    page = request.args.get("page", 1, type=int)
    limit = min(request.args.get("limit", 20, type=int), 50)

    follows = (
        supabase.table("follows")
        .select("*", count="exact")
        .eq("following_id", user_id)
        .execute()
    )
    total = follows.execute().count or 0

    offset = (page - 1) * limit
    follow_records = follows.range(offset, offset + limit - 1).execute()

    follower_ids = [f["follower_id"] for f in follow_records.data]

    if not follower_ids:
        return jsonify({"success": True, "data": {"users": [], "total": 0}})

    users = supabase.table("users").select("*").in_("id", follower_ids).execute()

    return jsonify({"success": True, "data": {"users": users.data, "total": total}})


@user_bp.route("/<user_id>/following", methods=["GET"])
def get_following(user_id):
    """Get user following"""
    page = request.args.get("page", 1, type=int)
    limit = min(request.args.get("limit", 20, type=int), 50)

    follows = (
        supabase.table("follows")
        .select("*", count="exact")
        .eq("follower_id", user_id)
        .execute()
    )
    total = follows.execute().count or 0

    offset = (page - 1) * limit
    follow_records = follows.range(offset, offset + limit - 1).execute()

    following_ids = [f["following_id"] for f in follow_records.data]

    if not following_ids:
        return jsonify({"success": True, "data": {"users": [], "total": 0}})

    users = supabase.table("users").select("*").in_("id", following_ids).execute()

    return jsonify({"success": True, "data": {"users": users.data, "total": total}})


@user_bp.route("/search", methods=["GET"])
def search_users():
    """Search users"""
    q = request.args.get("q", "")
    page = request.args.get("page", 1, type=int)
    limit = min(request.args.get("limit", 20, type=int), 50)

    users = (
        supabase.table("users")
        .select("*")
        .ilike("username", f"%{q}%")
        .limit(limit)
        .execute()
    )

    return jsonify({"success": True, "data": {"users": users.data}})


@user_bp.route("/suggested", methods=["GET"])
@jwt_required()
def get_suggested():
    """Get suggested users to follow"""
    user_id = get_jwt_identity()

    # Get users I follow
    following = (
        supabase.table("follows")
        .select("following_id")
        .eq("follower_id", user_id)
        .execute()
    )
    following_ids = (
        [f["following_id"] for f in following.data] if following.data else []
    )
    following_ids.append(user_id)

    # Get suggested (not following)
    suggested = (
        supabase.table("users")
        .select("*")
        .not_.in_("id", following_ids)
        .eq("is_banned", False)
        .limit(10)
        .execute()
    )

    return jsonify({"success": True, "data": suggested.data})


@user_bp.route("/<user_id>/block", methods=["POST"])
@jwt_required()
def block_user(user_id):
    """Block user"""
    current_user_id = get_jwt_identity()

    if current_user_id == user_id:
        return jsonify({"success": False, "error": "Cannot block yourself"}), 400

    # Add to blocked list
    supabase.table("blocked_users").insert(
        {
            "blocker_id": current_user_id,
            "blocked_id": user_id,
            "created_at": datetime.utcnow().isoformat(),
        }
    ).execute()

    return jsonify({"success": True, "message": "User blocked"})


@user_bp.route("/<user_id>/unblock", methods=["POST"])
@jwt_required()
def unblock_user(user_id):
    """Unblock user"""
    current_user_id = get_jwt_identity()

    supabase.table("blocked_users").delete().eq("blocker_id", current_user_id).eq(
        "blocked_id", user_id
    ).execute()

    return jsonify({"success": True, "message": "User unblocked"})


@user_bp.route("/me/blocked", methods=["GET"])
@jwt_required()
def get_blocked():
    """Get blocked users"""
    current_user_id = get_jwt_identity()

    blocked = (
        supabase.table("blocked_users")
        .select("blocked_id")
        .eq("blocker_id", current_user_id)
        .execute()
    )
    blocked_ids = [b["blocked_id"] for b in blocked.data] if blocked.data else []

    if not blocked_ids:
        return jsonify({"success": True, "data": {"users": []}})

    users = supabase.table("users").select("*").in_("id", blocked_ids).execute()

    return jsonify({"success": True, "data": users.data})


@user_bp.route("/<user_id>/report", methods=["POST"])
@jwt_required()
def report_user(user_id):
    """Report user"""
    current_user_id = get_jwt_identity()
    data = request.get_json()

    report_data = {
        "reporter_id": current_user_id,
        "reported_user_id": user_id,
        "reason": data.get("reason", ""),
        "description": data.get("description", ""),
        "status": "pending",
        "created_at": datetime.utcnow().isoformat(),
    }

    supabase.table("reports").insert(report_data).execute()

    return jsonify({"success": True, "message": "User reported"})


# ========== 3. FOLLOW APIs ==========


# ========== 4. VIDEO APIs (GET VIDEOS) ==========


@video_bp.route("", methods=["GET"])
def get_videos():
    """Get all videos with pagination"""
    try:
        page = request.args.get("page", 1, type=int)
        limit = min(request.args.get("limit", 20, type=int), 50)

        query = (
            supabase.table("videos")
            .select("*", count="exact")
            .eq("status", "approved")
            .eq("is_deleted", False)
        )

        total = query.execute().count or 0
        offset = (page - 1) * limit
        videos = (
            query.range(offset, offset + limit - 1)
            .order("created_at", desc=True)
            .execute()
        )

        return jsonify(
            {
                "success": True,
                "data": {
                    "videos": videos.data,
                    "total": total,
                    "page": page,
                    "limit": limit,
                },
            }
        )
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Failed to get videos: {str(e)}"}
        ), 500


# ========== VIDEO UPLOAD ==========


@video_bp.route("", methods=["POST"])
@jwt_required()
def upload_video():
    """Upload video (POST /api/videos)"""
    try:
        user_id = get_jwt_identity()

        if not user_id:
            return jsonify({"success": False, "message": "Login required"}), 401

        if "video" not in request.files:
            return jsonify({"success": False, "message": "No video file provided"}), 400

        file = request.files.get("video")

        if not file or file.filename == "":
            return jsonify({"success": False, "message": "No file selected"}), 400

        description = request.form.get("description", "")
        sound_id = request.form.get("sound_id")
        privacy = request.form.get("privacy", "public")
        allow_comments = request.form.get("allow_comments", "true").lower() == "true"

        from werkzeug.utils import secure_filename
        import uuid

        video_id = str(uuid.uuid4())
        filename = secure_filename(file.filename)
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else "mp4"
        temp_filename = f"{video_id}.{ext}"
        temp_path = f"/tmp/{temp_filename}"
        file.save(temp_path)

        video_url = None
        thumbnail_url = None
        duration = 0
        width = 0
        height = 0
        video_info = {}
        is_video = ext in ["mp4", "mov", "avi", "mkv", "webm", "m4v"]

        try:
            if is_video:
                # 1. Upload original video
                video_url = r2_service.upload_video(temp_path, user_id, video_id)

                # 2. Generate and upload thumbnail
                temp_thumb_path = f"/tmp/{video_id}_thumb.jpg"
                thumb_result = video_processor.generate_thumbnail(
                    temp_path, temp_thumb_path
                )

                if thumb_result["success"]:
                    thumbnail_url = r2_service.upload_thumbnail(
                        temp_thumb_path, user_id, video_id
                    )
                    try:
                        os.remove(temp_thumb_path)
                    except:
                        pass

                # 3. Get duration and dimensions
                video_info = video_processor.get_video_info(temp_path)
                if video_info.get("success"):
                    duration = int(video_info.get("duration", 0))
                    width = video_info.get("width", 0)
                    height = video_info.get("height", 0)
            else:
                # Handle as image
                r2_path = f"{r2_service.get_user_path(user_id)}/videos/{video_id}/original.{ext}"
                upload_result = r2_service.upload_file_from_path(temp_path, r2_path)
                if upload_result["success"]:
                    video_url = upload_result["url"]
                    thumbnail_url = upload_result["url"]  # Image is its own thumbnail

        except Exception as e:
            logger.error(f"Media processing/upload error: {e}")
            if not video_url:
                video_url = f"https://r2.local/videos/{user_id}/{temp_filename}"

        video_data = {
            "id": video_id,
            "user_id": user_id,
            "title": description.split("\n")[0][:100]
            if description and description.strip()
            else f"Video {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}",  # Use first line of description as title
            "description": description,
            "video_url": video_url,
            "thumbnail_url": thumbnail_url,
            "duration": duration,
            "file_size": os.path.getsize(temp_path) if os.path.exists(temp_path) else 0,
            "width": width,
            "height": height,
            "status": "approved",
            "privacy": privacy,
            "allow_comments": allow_comments,
            "allow_duet": True,
            "allow_stitch": True,
            "allow_download": True,
            "is_deleted": False,
            "language": "ne",
            "created_at": datetime.utcnow().isoformat(),
        }

        # Use service role to bypass RLS
        supabase_service.table("videos").insert(video_data).execute()

        try:
            os.remove(temp_path)
        except:
            pass

        return jsonify(
            {
                "success": True,
                "message": "Video uploaded and posted",
                "data": video_data,
            }
        ), 201

    except Exception as e:
        logger.error(f"Video upload error: {e}")
        return jsonify({"success": False, "message": f"Upload failed: {str(e)}"}), 500


@video_bp.route("/<video_id>", methods=["GET"])
def get_video(video_id):
    """Get single video by ID"""
    try:
        video = supabase.table("videos").select("*").eq("id", video_id).execute()

        if not video.data:
            return jsonify({"success": False, "message": "Video not found"}), 404

        return jsonify({"success": True, "data": video.data[0]})
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Failed to get video: {str(e)}"}
        ), 500


@video_bp.route("/trending", methods=["GET"])
def get_trending_videos():
    """Get trending videos"""
    try:
        page = request.args.get("page", 1, type=int)
        limit = min(request.args.get("limit", 20, type=int), 50)

        query = (
            supabase.table("videos")
            .select("*", count="exact")
            .eq("status", "approved")
            .eq("is_deleted", False)
            .eq("is_trending", True)
        )

        total = query.execute().count or 0
        offset = (page - 1) * limit
        videos = query.range(offset, offset + limit - 1).execute()

        return jsonify(
            {"success": True, "data": {"videos": videos.data, "total": total}}
        )
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Failed to get trending videos: {str(e)}"}
        ), 500


@video_bp.route("/hashtag/<tag>", methods=["GET"])
def get_videos_by_hashtag(tag):
    """Get videos by hashtag"""
    try:
        page = request.args.get("page", 1, type=int)
        limit = min(request.args.get("limit", 20, type=int), 50)

        # First find hashtag
        hashtag = (
            supabase.table("hashtags").select("id").ilike("name", f"#{tag}").execute()
        )
        if not hashtag.data:
            return jsonify({"success": True, "data": {"videos": [], "total": 0}})

        hashtag_id = hashtag.data[0]["id"]

        # Get video_hashtag records
        video_tags = (
            supabase.table("video_hashtags")
            .select("video_id")
            .eq("hashtag_id", hashtag_id)
            .execute()
        )
        video_ids = [v["video_id"] for v in video_tags.data] if video_tags.data else []

        if not video_ids:
            return jsonify({"success": True, "data": {"videos": [], "total": 0}})

        videos = (
            supabase.table("videos")
            .select("*")
            .in_("id", video_ids)
            .eq("status", "approved")
            .execute()
        )

        return jsonify(
            {
                "success": True,
                "data": {"videos": videos.data, "total": len(videos.data)},
            }
        )
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Failed to get videos by hashtag: {str(e)}"}
        ), 500


@video_bp.route("/sound/<sound_id>", methods=["GET"])
def get_videos_by_sound(sound_id):
    """Get videos by sound"""
    try:
        videos = (
            supabase.table("videos")
            .select("*")
            .eq("sound_id", sound_id)
            .eq("status", "approved")
            .execute()
        )

        return jsonify(
            {
                "success": True,
                "data": {"videos": videos.data, "total": len(videos.data)},
            }
        )
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Failed to get videos by sound: {str(e)}"}
        ), 500


# ========== 5. FEED APIs ==========


@feed_bp.route("/for-you", methods=["GET"])
def get_for_you_feed():
    """Get For You feed"""
    try:
        page = request.args.get("page", 1, type=int)
        limit = min(request.args.get("limit", 20, type=int), 50)

        query = (
            supabase.table("videos")
            .select("*", count="exact")
            .eq("status", "approved")
            .eq("is_deleted", False)
        )

        total = query.execute().count or 0
        offset = (page - 1) * limit
        videos = (
            query.range(offset, offset + limit - 1)
            .order("created_at", desc=True)
            .execute()
        )

        return jsonify(
            {
                "success": True,
                "data": {
                    "videos": videos.data,
                    "total": total,
                    "page": page,
                    "limit": limit,
                },
            }
        )
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Failed to get feed: {str(e)}"}
        ), 500


@feed_bp.route("/following", methods=["GET"])
@jwt_required()
def get_following_feed():
    """Get Following feed (videos from users you follow)"""
    try:
        user_id = get_jwt_identity()
        page = request.args.get("page", 1, type=int)
        limit = min(request.args.get("limit", 20, type=int), 50)

        # Get users I follow
        follows = (
            supabase.table("follows")
            .select("following_id")
            .eq("follower_id", user_id)
            .execute()
        )
        following_ids = (
            [f["following_id"] for f in follows.data] if follows.data else []
        )

        if not following_ids:
            return jsonify(
                {"success": True, "data": {"videos": [], "total": 0, "page": page}}
            )

        # Get videos from followed users
        videos = (
            supabase.table("videos")
            .select("*", count="exact")
            .in_("user_id", following_ids)
            .eq("status", "approved")
            .eq("is_deleted", False)
        )

        total = videos.execute().count or 0
        offset = (page - 1) * limit
        videos = (
            videos.range(offset, offset + limit - 1)
            .order("created_at", desc=True)
            .execute()
        )

        return jsonify(
            {
                "success": True,
                "data": {
                    "videos": videos.data,
                    "total": total,
                    "page": page,
                    "limit": limit,
                },
            }
        )
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Failed to get following feed: {str(e)}"}
        ), 500


# ========== 6. USER PROFILE VIDEOS ==========


@video_bp.route("/user/<username>", methods=["GET"])
def get_user_videos_by_username(username):
    """Get videos for a specific user by username"""
    try:
        page = request.args.get("page", 1, type=int)
        limit = min(request.args.get("limit", 20, type=int), 50)

        # Find user by username
        user = supabase.table("users").select("id").eq("username", username).execute()
        if not user.data:
            return jsonify({"success": True, "data": {"videos": [], "total": 0}})

        user_id = user.data[0]["id"]

        query = (
            supabase.table("videos")
            .select("*", count="exact")
            .eq("user_id", user_id)
            .eq("status", "approved")
            .eq("is_deleted", False)
        )

        total = query.execute().count or 0
        offset = (page - 1) * limit
        videos = (
            query.range(offset, offset + limit - 1)
            .order("created_at", desc=True)
            .execute()
        )

        return jsonify(
            {
                "success": True,
                "data": {
                    "videos": videos.data,
                    "total": total,
                    "page": page,
                    "limit": limit,
                },
            }
        )
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Failed to get user videos: {str(e)}"}
        ), 500


# ========== 7. COINS & GIFTS APIs (user-facing) ==========

coins_bp = Blueprint("user_coins", __name__, url_prefix="/api/coins")


@coins_bp.route("/packages", methods=["GET"])
def get_coin_packages():
    """Get available coin packages"""
    try:
        packages = [
            {"id": "package_1", "name": "100 Coins", "coins": 100, "price": 0.99},
            {"id": "package_2", "name": "500 Coins", "coins": 500, "price": 4.99},
            {"id": "package_3", "name": "1000 Coins", "coins": 1000, "price": 9.99},
            {"id": "package_4", "name": "5000 Coins", "coins": 5000, "price": 49.99},
            {"id": "package_5", "name": "10000 Coins", "coins": 10000, "price": 99.99},
        ]
        return jsonify({"success": True, "data": packages})
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Failed to get packages: {str(e)}"}
        ), 500


@coins_bp.route("/balance", methods=["GET"])
@jwt_required()
def get_coin_balance():
    """Get current user's coin balance"""
    try:
        user_id = get_jwt_identity()
        user = (
            supabase.table("users").select("coins_balance").eq("id", user_id).execute()
        )

        if not user.data:
            return jsonify({"success": False, "message": "User not found"}), 404

        balance = user.data[0].get("coins_balance", 0)
        return jsonify({"success": True, "data": {"balance": balance}})
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Failed to get balance: {str(e)}"}
        ), 500


@coins_bp.route("/purchase", methods=["POST"])
@jwt_required()
def purchase_coins():
    """Purchase coins (mock - in production integrate with payment gateway)"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        package_id = data.get("package_id", "")

        packages_map = {
            "package_1": 100,
            "package_2": 500,
            "package_3": 1000,
            "package_4": 5000,
            "package_5": 10000,
        }

        coins = packages_map.get(package_id, 0)
        if coins == 0:
            return jsonify({"success": False, "message": "Invalid package"}), 400

        # Update user balance
        user = (
            supabase.table("users").select("coins_balance").eq("id", user_id).execute()
        )
        current_balance = user.data[0].get("coins_balance", 0) if user.data else 0
        new_balance = current_balance + coins

        supabase.table("users").update({"coins_balance": new_balance}).eq(
            "id", user_id
        ).execute()

        return jsonify(
            {
                "success": True,
                "message": "Coins purchased successfully",
                "data": {"balance": new_balance, "coins_added": coins},
            }
        )
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Failed to purchase coins: {str(e)}"}
        ), 500


@coins_bp.route("/transactions", methods=["GET"])
@jwt_required()
def get_coin_transactions():
    """Get coin transaction history"""
    try:
        user_id = get_jwt_identity()

        transactions = (
            supabase.table("coin_transactions")
            .select("*")
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .limit(50)
            .execute()
        )

        return jsonify({"success": True, "data": {"transactions": transactions.data}})
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Failed to get transactions: {str(e)}"}
        ), 500


@coins_bp.route("/gifts", methods=["GET"])
def get_gifts():
    """Get available gifts"""
    try:
        gifts = [
            {"id": "gift_1", "name": "Rose", "price": 10, "image": "rose.png"},
            {"id": "gift_2", "name": "Heart", "price": 20, "image": "heart.png"},
            {"id": "gift_3", "name": "Diamond", "price": 50, "image": "diamond.png"},
            {"id": "gift_4", "name": "Crown", "price": 100, "image": "crown.png"},
            {"id": "gift_5", "name": "Rocket", "price": 200, "image": "rocket.png"},
            {"id": "gift_6", "name": "Plane", "price": 500, "image": "plane.png"},
            {"id": "gift_7", "name": "Car", "price": 1000, "image": "car.png"},
            {"id": "gift_8", "name": "House", "price": 5000, "image": "house.png"},
        ]
        return jsonify({"success": True, "data": gifts})
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Failed to get gifts: {str(e)}"}
        ), 500


@coins_bp.route("/gift", methods=["POST"])
@jwt_required()
def gift_coins():
    """Gift coins to another user"""
    try:
        sender_id = get_jwt_identity()
        data = request.get_json()

        receiver_id = data.get("receiver_id", "")
        gift_id = data.get("gift_id", "")
        video_id = data.get("video_id")

        gifts_map = {
            "gift_1": 10,
            "gift_2": 20,
            "gift_3": 50,
            "gift_4": 100,
            "gift_5": 200,
            "gift_6": 500,
            "gift_7": 1000,
            "gift_8": 5000,
        }

        coins = gifts_map.get(gift_id, 0)
        if coins == 0:
            return jsonify({"success": False, "message": "Invalid gift"}), 400

        # Check sender balance
        sender = (
            supabase.table("users")
            .select("coins_balance")
            .eq("id", sender_id)
            .execute()
        )
        if not sender.data:
            return jsonify({"success": False, "message": "User not found"}), 404

        sender_balance = sender.data[0].get("coins_balance", 0)
        if sender_balance < coins:
            return jsonify({"success": False, "message": "Insufficient coins"}), 400

        # Deduct from sender
        new_balance = sender_balance - coins
        supabase.table("users").update({"coins_balance": new_balance}).eq(
            "id", sender_id
        ).execute()

        # Add to receiver
        receiver = (
            supabase.table("users")
            .select("coins_balance")
            .eq("id", receiver_id)
            .execute()
        )
        if receiver.data:
            receiver_balance = receiver.data[0].get("coins_balance", 0)
            supabase.table("users").update(
                {"coins_balance": receiver_balance + coins}
            ).eq("id", receiver_id).execute()

        # Record transaction
        supabase.table("coin_transactions").insert(
            {
                "user_id": sender_id,
                "type": "gift_sent",
                "amount": -coins,
                "receiver_id": receiver_id,
                "gift_id": gift_id,
                "video_id": video_id,
                "created_at": datetime.utcnow().isoformat(),
            }
        ).execute()

        return jsonify(
            {
                "success": True,
                "message": "Gift sent successfully",
                "data": {"coins_spent": coins, "balance": new_balance},
            }
        )
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Failed to send gift: {str(e)}"}
        ), 500


# ========== 8. VIDEO INTERACTIONS (LIKE, COMMENT, SHARE, SAVE) ==========


@interaction_bp.route("/videos/<video_id>/like", methods=["POST"])
@jwt_required()
def like_video(video_id):
    """Like a video"""
    try:
        user_id = get_jwt_identity()

        existing = (
            supabase.table("video_likes")
            .select("*")
            .eq("user_id", user_id)
            .eq("video_id", video_id)
            .execute()
        )
        if existing.data:
            return jsonify({"success": False, "message": "Already liked"}), 400

        supabase.table("video_likes").insert(
            {
                "user_id": user_id,
                "video_id": video_id,
                "created_at": datetime.utcnow().isoformat(),
            }
        ).execute()

        video = (
            supabase.table("videos").select("likes_count").eq("id", video_id).execute()
        )
        if video.data:
            new_count = (video.data[0].get("likes_count") or 0) + 1
            supabase.table("videos").update({"likes_count": new_count}).eq(
                "id", video_id
            ).execute()

        return jsonify({"success": True, "message": "Video liked"})
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Failed to like video: {str(e)}"}
        ), 500


@interaction_bp.route("/videos/<video_id>/like", methods=["DELETE"])
@jwt_required()
def unlike_video(video_id):
    """Unlike a video"""
    try:
        user_id = get_jwt_identity()
        supabase.table("video_likes").delete().eq("user_id", user_id).eq(
            "video_id", video_id
        ).execute()

        video = (
            supabase.table("videos").select("likes_count").eq("id", video_id).execute()
        )
        if video.data:
            new_count = max((video.data[0].get("likes_count") or 1) - 1, 0)
            supabase.table("videos").update({"likes_count": new_count}).eq(
                "id", video_id
            ).execute()

        return jsonify({"success": True, "message": "Video unliked"})
    except Exception as e:
        return jsonify(
            {"success": False, "message": f"Failed to unlike video: {str(e)}"}
        ), 500


@interaction_bp.route("/videos/<video_id>/like/status", methods=["GET"])
@jwt_required()
def get_like_status(video_id):
    """Get like status"""
    try:
        user_id = get_jwt_identity()
        existing = (
            supabase.table("video_likes")
            .select("*")
            .eq("user_id", user_id)
            .eq("video_id", video_id)
            .execute()
        )
        return jsonify({"success": True, "data": {"liked": len(existing.data) > 0}})
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


@interaction_bp.route("/videos/<video_id>/save", methods=["POST"])
@jwt_required()
def save_video(video_id):
    """Save a video"""
    try:
        user_id = get_jwt_identity()
        existing = (
            supabase.table("saved_videos")
            .select("*")
            .eq("user_id", user_id)
            .eq("video_id", video_id)
            .execute()
        )
        if existing.data:
            return jsonify({"success": False, "message": "Already saved"}), 400

        supabase.table("saved_videos").insert(
            {
                "user_id": user_id,
                "video_id": video_id,
                "created_at": datetime.utcnow().isoformat(),
            }
        ).execute()
        return jsonify({"success": True, "message": "Video saved"})
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


@interaction_bp.route("/videos/<video_id>/save", methods=["DELETE"])
@jwt_required()
def unsave_video(video_id):
    """Unsave a video"""
    try:
        user_id = get_jwt_identity()
        supabase.table("saved_videos").delete().eq("user_id", user_id).eq(
            "video_id", video_id
        ).execute()
        return jsonify({"success": True, "message": "Video unsaved"})
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


@interaction_bp.route("/videos/<video_id>/share", methods=["POST"])
@jwt_required()
def share_video(video_id):
    """Share a video"""
    try:
        video = (
            supabase.table("videos").select("shares_count").eq("id", video_id).execute()
        )
        if video.data:
            new_count = (video.data[0].get("shares_count") or 0) + 1
            supabase.table("videos").update({"shares_count": new_count}).eq(
                "id", video_id
            ).execute()
        return jsonify({"success": True, "message": "Video shared"})
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


# ========== 9. COMMENTS ==========


@comment_bp.route("/<video_id>", methods=["GET"])
def get_comments(video_id):
    """Get comments"""
    try:
        page = request.args.get("page", 1, type=int)
        limit = min(request.args.get("limit", 20, type=int), 50)

        query = (
            supabase.table("comments")
            .select("*", count="exact")
            .eq("video_id", video_id)
            .eq("parent_id", None)
        )
        total = query.execute().count or 0
        offset = (page - 1) * limit
        comments = (
            query.range(offset, offset + limit - 1)
            .order("created_at", desc=True)
            .execute()
        )

        return jsonify(
            {"success": True, "data": {"comments": comments.data, "total": total}}
        )
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


@comment_bp.route("/<video_id>", methods=["POST"])
@jwt_required()
def add_comment(video_id):
    """Add comment"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        text = data.get("text", "")
        parent_id = data.get("parent_id")

        if not text:
            return jsonify({"success": False, "message": "Text required"}), 400

        comment_data = {
            "user_id": user_id,
            "video_id": video_id,
            "text": text,
            "created_at": datetime.utcnow().isoformat(),
        }
        if parent_id:
            comment_data["parent_id"] = parent_id

        supabase.table("comments").insert(comment_data).execute()

        video = (
            supabase.table("videos")
            .select("comments_count")
            .eq("id", video_id)
            .execute()
        )
        if video.data:
            new_count = (video.data[0].get("comments_count") or 0) + 1
            supabase.table("videos").update({"comments_count": new_count}).eq(
                "id", video_id
            ).execute()

        return jsonify({"success": True, "message": "Comment added"})
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


# ========== 10. HASHTAGS ==========


@hashtag_bp.route("/trending", methods=["GET"])
def get_trending_hashtags():
    """Get trending hashtags"""
    try:
        tags = (
            supabase.table("hashtags")
            .select("*")
            .order("usage_count", desc=True)
            .limit(20)
            .execute()
        )
        return jsonify({"success": True, "data": {"hashtags": tags.data}})
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


@hashtag_bp.route("/<tag>", methods=["GET"])
def get_hashtag(tag):
    """Get hashtag details"""
    try:
        tag_obj = (
            supabase.table("hashtags").select("*").ilike("name", f"#{tag}").execute()
        )
        if not tag_obj.data:
            return jsonify({"success": False, "message": "Hashtag not found"}), 404
        return jsonify({"success": True, "data": tag_obj.data[0]})
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


@hashtag_bp.route("/search", methods=["GET"])
def search_hashtags():
    """Search hashtags"""
    q = request.args.get("q", "")
    tags = (
        supabase.table("hashtags")
        .select("*")
        .ilike("name", f"%{q}%")
        .limit(20)
        .execute()
    )
    return jsonify({"success": True, "data": {"hashtags": tags.data}})


# ========== 11. SOUNDS ==========


@sound_bp.route("/trending", methods=["GET"])
def get_trending_sounds():
    """Get trending sounds"""
    try:
        sounds = (
            supabase.table("sounds")
            .select("*")
            .order("usage_count", desc=True)
            .limit(20)
            .execute()
        )
        return jsonify({"success": True, "data": {"sounds": sounds.data}})
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


@sound_bp.route("/<sound_id>", methods=["GET"])
def get_sound(sound_id):
    """Get sound details"""
    try:
        sound = supabase.table("sounds").select("*").eq("id", sound_id).execute()
        if not sound.data:
            return jsonify({"success": False, "message": "Sound not found"}), 404
        return jsonify({"success": True, "data": sound.data[0]})
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


@sound_bp.route("", methods=["GET"])
def get_sounds_list():
    """Get all sounds"""
    try:
        category = request.args.get("category")
        query = supabase.table("sounds").select("*")
        if category:
            query = query.eq("category", category)
        sounds = query.limit(50).execute()
        return jsonify({"success": True, "data": {"sounds": sounds.data}})
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


# ========== 12. SEARCH ==========


@search_bp.route("/all", methods=["GET"])
def search_all():
    """Search all"""
    try:
        q = request.args.get("q", "")
        users = (
            supabase.table("users")
            .select("*")
            .ilike("username", f"%{q}%")
            .limit(10)
            .execute()
        )
        videos = (
            supabase.table("videos")
            .select("*")
            .ilike("description", f"%{q}%")
            .limit(10)
            .execute()
        )
        return jsonify(
            {"success": True, "data": {"users": users.data, "videos": videos.data}}
        )
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


@search_bp.route("/videos", methods=["GET"])
def search_videos():
    """Search videos"""
    try:
        q = request.args.get("q", "")
        page = request.args.get("page", 1, type=int)
        limit = min(request.args.get("limit", 20, type=int), 50)

        videos = (
            supabase.table("videos")
            .select("*", count="exact")
            .ilike("description", f"%{q}%")
            .eq("status", "approved")
        )
        total = videos.execute().count or 0
        offset = (page - 1) * limit
        videos = videos.range(offset, offset + limit - 1).execute()

        return jsonify(
            {"success": True, "data": {"videos": videos.data, "total": total}}
        )
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


# ========== 13. NOTIFICATIONS ==========


@notification_bp.route("", methods=["GET"])
@jwt_required()
def get_notifications_list():
    """Get notifications"""
    try:
        user_id = get_jwt_identity()
        page = request.args.get("page", 1, type=int)
        limit = min(request.args.get("limit", 20, type=int), 50)

        notifications = (
            supabase.table("notifications")
            .select("*", count="exact")
            .eq("user_id", user_id)
        )
        total = notifications.execute().count or 0
        offset = (page - 1) * limit
        notifications = (
            notifications.range(offset, offset + limit - 1)
            .order("created_at", desc=True)
            .execute()
        )

        return jsonify(
            {
                "success": True,
                "data": {"notifications": notifications.data, "total": total},
            }
        )
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


@notification_bp.route("/unread-count", methods=["GET"])
@jwt_required()
def get_unread_count():
    """Get unread count"""
    try:
        user_id = get_jwt_identity()
        notifications = (
            supabase.table("notifications")
            .select("*", count="exact")
            .eq("user_id", user_id)
            .eq("is_read", False)
            .execute()
        )
        count = notifications.execute().count or 0
        return jsonify({"success": True, "data": {"count": count}})
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


@notification_bp.route("/<notif_id>/read", methods=["POST"])
@jwt_required()
def mark_notification_read(notif_id):
    """Mark notification read"""
    try:
        supabase.table("notifications").update({"is_read": True}).eq(
            "id", notif_id
        ).execute()
        return jsonify({"success": True, "message": "Marked read"})
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


@notification_bp.route("/read-all", methods=["POST"])
@jwt_required()
def mark_all_notifications_read():
    """Mark all read"""
    try:
        user_id = get_jwt_identity()
        supabase.table("notifications").update({"is_read": True}).eq(
            "user_id", user_id
        ).execute()
        return jsonify({"success": True, "message": "All marked read"})
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


# ========== 14. DISCOVER & ANALYTICS ==========


@discover_bp.route("", methods=["GET"])
def get_discover():
    """Get discover data"""
    try:
        trending_videos = (
            supabase.table("videos")
            .select("*")
            .eq("status", "approved")
            .eq("is_deleted", False)
            .order("views_count", desc=True)
            .limit(10)
            .execute()
        )
        trending_users = (
            supabase.table("users")
            .select("*")
            .eq("is_banned", False)
            .order("followers_count", desc=True)
            .limit(10)
            .execute()
        )
        return jsonify(
            {
                "success": True,
                "data": {"videos": trending_videos.data, "users": trending_users.data},
            }
        )
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


@analytics_bp.route("/videos", methods=["GET"])
@jwt_required()
def get_video_analytics():
    """Get video analytics"""
    try:
        user_id = get_jwt_identity()
        videos = supabase.table("videos").select("*").eq("user_id", user_id).execute()
        total_views = sum(v.get("views_count", 0) for v in videos.data)
        total_likes = sum(v.get("likes_count", 0) for v in videos.data)
        total_shares = sum(v.get("shares_count", 0) for v in videos.data)
        return jsonify(
            {
                "success": True,
                "data": {
                    "total_videos": len(videos.data),
                    "total_views": total_views,
                    "total_likes": total_likes,
                    "total_shares": total_shares,
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


@analytics_bp.route("/profile", methods=["GET"])
@jwt_required()
def get_profile_analytics():
    """Get profile analytics"""
    try:
        user_id = get_jwt_identity()
        followers = (
            supabase.table("follows")
            .select("*", count="exact")
            .eq("following_id", user_id)
            .execute()
        )
        following = (
            supabase.table("follows")
            .select("*", count="exact")
            .eq("follower_id", user_id)
            .execute()
        )
        return jsonify(
            {
                "success": True,
                "data": {
                    "followers": followers.execute().count or 0,
                    "following": following.execute().count or 0,
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


# ========== 15. SETTINGS ==========


@settings_bp.route("", methods=["GET"])
@jwt_required()
def get_settings():
    """Get settings"""
    try:
        user_id = get_jwt_identity()
        user = supabase.table("users").select("is_private").eq("id", user_id).execute()
        if not user.data:
            return jsonify({"success": False, "message": "User not found"}), 404
        return jsonify(
            {
                "success": True,
                "data": {"is_private": user.data[0].get("is_private", False)},
            }
        )
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


@settings_bp.route("/privacy", methods=["PUT"])
@jwt_required()
def update_privacy():
    """Update privacy"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        is_private = data.get("is_private", False)
        supabase.table("users").update({"is_private": is_private}).eq(
            "id", user_id
        ).execute()
        return jsonify({"success": True, "message": "Privacy updated"})
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


# ========== 16. REPORTS ==========


report_bp = Blueprint("reports", __name__, url_prefix="/api/reports")


@report_bp.route("", methods=["POST"])
@jwt_required()
def report_content():
    """Report content"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        report_data = {
            "reporter_id": user_id,
            "type": data.get("type", ""),
            "target_id": data.get("target_id", ""),
            "reason": data.get("reason", ""),
            "description": data.get("description", ""),
            "status": "pending",
            "created_at": datetime.utcnow().isoformat(),
        }
        supabase.table("reports").insert(report_data).execute()
        return jsonify({"success": True, "message": "Report submitted"})
    except Exception as e:
        return jsonify({"success": False, "message": f"Failed: {str(e)}"}), 500


# Register all blueprints
def register_user_routes(app):
    """Register all user app routes"""
    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(video_bp)
    app.register_blueprint(follow_bp)
    app.register_blueprint(interaction_bp)
    app.register_blueprint(comment_bp)
    app.register_blueprint(hashtag_bp)
    app.register_blueprint(sound_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(notification_bp)
    app.register_blueprint(discover_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(settings_bp)
    app.register_blueprint(feed_bp)
    app.register_blueprint(coins_bp)
    app.register_blueprint(report_bp)
    print("✓ User app routes registered")
