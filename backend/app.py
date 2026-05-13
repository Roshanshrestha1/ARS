"""
ARS Nepal Admin Panel - Main Flask Application
COMPLETE ADMIN ISOLATION - Uses admins table (separate from users table)
"""

from flask import Flask, jsonify, send_from_directory, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager
import datetime
import os

# Import configuration
from config import get_config

from config.database import (
    init_db,
    supabase,
    User,
    Video,
    Report,
    Notification,
    Analytics,
    Settings,
)

# JWT Configuration
jwt = JWTManager()

# Import admin authentication (USES ADMINS TABLE)
from config.admin_auth import (
    get_admin_by_email,
    verify_admin_password,
    update_admin_last_login,
    log_admin_action,
    require_admin_auth,
)

# Import sound routes blueprint
from routes.sound_routes import sound_bp

# Import new route blueprints
from routes.withdrawal_routes import withdrawal_bp
from routes.coin_routes import coin_bp
from routes.gift_routes import gift_bp
from routes.ads_routes import ads_bp
from routes.livestream_routes import livestream_bp
from routes.hashtag_routes import hashtag_bp
from routes.admin_management_routes import admin_mgmt_bp
from routes.logs_routes import logs_bp
from routes.security_routes import security_bp

from routes.ai_routes import ai_bp

# Import upload routes (R2 Storage)
from routes.upload_routes import register_upload_routes

# Get the frontend directory path
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")

app = Flask(
    __name__,
    static_folder=os.path.join(FRONTEND_DIR, "static"),
    static_url_path="/static",
)

# Load configuration based on environment
config = get_config()
app.config.from_object(config)

# CORS - Enhanced for Flutter app and file uploads
# Use configuration from config.py which handles environment-based origins
CORS(
    app,
    resources={
        r"/api/*": {
            "origins": app.config.get("CORS_ORIGINS", ["*"]),
            "methods": app.config.get("CORS_METHODS", ["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"]),
            "allow_headers": app.config.get("CORS_ALLOW_HEADERS", ["Content-Type", "Authorization", "X-Requested-With"]),
            "expose_headers": ["Content-Length", "Content-Type"],
            "supports_credentials": app.config.get("CORS_SUPPORTS_CREDENTIALS", True),
        }
    },
)

# JWT - Already configured via app.config.from_object(config)
jwt.init_app(app)

# Register blueprints
app.register_blueprint(sound_bp, url_prefix="/api/admin/sounds")
app.register_blueprint(withdrawal_bp, url_prefix="/api/admin/withdrawals")
app.register_blueprint(coin_bp, url_prefix="/api/admin")
app.register_blueprint(gift_bp, url_prefix="/api/admin")
app.register_blueprint(ads_bp, url_prefix="/api/admin/ads")
app.register_blueprint(livestream_bp, url_prefix="/api/admin/livestreams")
app.register_blueprint(hashtag_bp, url_prefix="/api/admin/hashtags")
app.register_blueprint(admin_mgmt_bp, url_prefix="/api/admin/admins")
app.register_blueprint(logs_bp, url_prefix="/api/admin/logs")
app.register_blueprint(security_bp, url_prefix="/api/admin/security")
app.register_blueprint(ai_bp, url_prefix="/api/ai")

# Register upload routes (R2 Storage)
register_upload_routes(app)

# Register User App Routes (Mobile API)
from routes.user_app_routes import register_user_routes

register_user_routes(app)


# ===================== FRONTEND ROUTES =====================


@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/<path:filename>")
def serve_static(filename):
    if filename.startswith("static/"):
        return send_from_directory(app.static_folder, filename[7:])

    html_files = [
        "dashboard.html",
        "users.html",
        "videos.html",
        "sounds.html",
        "livestreams.html",
        "hashtags.html",
        "moderation.html",
        "notifications.html",
        "ads.html",
        "withdrawals.html",
        "coins.html",
        "gifts.html",
        "analytics.html",
        "security.html",
        "logs.html",
        "admins.html",
        "settings.html",
    ]
    if filename in html_files:
        return send_from_directory(FRONTEND_DIR, filename)

    return send_from_directory(FRONTEND_DIR, "index.html")


# ===================== HEALTH =====================


@app.route("/api/health")
def health():
    return jsonify({"status": "healthy", "service": "ARS Nepal Admin API"})


# ===================== ADMIN AUTH (USES ADMINS TABLE - SEPARATE FROM USERS) =====================


@app.route("/api/admin/auth/login", methods=["POST"])
def admin_login():
    """Admin login - ONLY checks admins table, NOT users table"""
    data = request.get_json()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"success": False, "error": "Email and password required"}), 400

    # Get admin from admins table (separate from users)
    admin = get_admin_by_email(email)

    if not admin:
        return jsonify({"success": False, "error": "Invalid email or password"}), 401

    # Verify password with bcrypt
    if not verify_admin_password(admin, password):
        return jsonify({"success": False, "error": "Invalid email or password"}), 401

    # Check if active
    if not admin.get("is_active", True):
        return jsonify({"success": False, "error": "Account disabled"}), 403

    # Check role
    role = admin.get("role", "")
    if role not in ["admin", "super_admin"]:
        return jsonify({"success": False, "error": "Admin access required"}), 403

    # Update last login with IP address
    client_ip = update_admin_last_login(admin.get("id"))

    # Generate admin token
    admin_token = f"admin-token-{admin.get('id')}"
    refresh_token = f"refresh-token-{admin.get('id')}"

    # Log the login action
    log_admin_action(
        admin.get("id"), "admin_login", details={"email": email, "role": role}
    )

    return jsonify(
        {
            "success": True,
            "data": {
                "access_token": admin_token,
                "refresh_token": refresh_token,
                "admin": {
                    "id": admin.get("id"),
                    "name": admin.get("name"),
                    "email": admin.get("email"),
                    "role": admin.get("role"),
                    "avatar": admin.get("avatar"),
                    "is_active": admin.get("is_active"),
                    "last_login": admin.get("last_login"),
                    "last_login_ip": client_ip,
                },
            },
        }
    )


# ===================== ADMIN LOGOUT =====================


@app.route("/api/admin/auth/logout", methods=["POST"])
@require_admin_auth
def admin_logout():
    """Admin logout - log the action and return success"""
    try:
        # Log the logout action
        log_admin_action(
            request.admin_id,
            "admin_logout",
            details={"email": request.admin.get("email")},
        )

        return jsonify({"success": True, "data": {"message": "Logout successful"}})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ===================== ADMIN VERIFY TOKEN =====================


@app.route("/api/admin/auth/verify", methods=["GET"])
@require_admin_auth
def admin_verify():
    """Verify admin token is valid"""
    return jsonify(
        {
            "success": True,
            "data": {
                "admin": {
                    "id": request.admin_id,
                    "email": request.admin.get("email"),
                    "name": request.admin.get("name"),
                    "role": request.admin.get("role"),
                }
            },
        }
    )


# ===================== ADMIN PROFILE =====================


@app.route("/api/admin/profile", methods=["PUT"])
@require_admin_auth
def admin_update_profile():
    """Update admin profile"""
    data = request.get_json()
    name = data.get("name")
    avatar = data.get("avatar")

    # Update in database
    from config.supabase_client import supabase

    result = (
        supabase.table("admins")
        .update(
            {
                "name": name,
                "avatar": avatar,
                "updated_at": datetime.utcnow().isoformat(),
            }
        )
        .eq("id", request.admin_id)
        .execute()
    )

    if result.data:
        return jsonify({"success": True, "data": {"admin": result.data[0]}})
    else:
        return jsonify({"success": False, "error": "Failed to update profile"}), 500


# ===================== ADMIN CHANGE PASSWORD =====================


@app.route("/api/admin/auth/change-password", methods=["POST"])
@require_admin_auth
def admin_change_password():
    """Admin change their own password"""
    import bcrypt

    data = request.get_json()
    current_password = data.get("current_password", "")
    new_password = data.get("new_password", "")

    if not current_password or not new_password:
        return jsonify(
            {"success": False, "error": "Current and new password required"}
        ), 400

    if len(new_password) < 8:
        return jsonify(
            {"success": False, "error": "New password must be at least 8 characters"}
        ), 400

    # Get current admin
    admin = get_admin_by_id(request.admin_id)
    if not admin:
        return jsonify({"success": False, "error": "Admin not found"}), 404

    # Verify current password
    if not verify_admin_password(admin, current_password):
        return jsonify(
            {"success": False, "error": "Current password is incorrect"}
        ), 400

    # Hash new password with bcrypt
    hashed_password = bcrypt.hashpw(
        new_password.encode("utf-8"), bcrypt.gensalt(rounds=12)
    ).decode("utf-8")

    # Update password
    try:
        supabase_service.table("admins").update(
            {
                "password": hashed_password,
                "updated_at": datetime.datetime.utcnow().isoformat(),
            }
        ).eq("id", request.admin_id).execute()

        # Log the action
        log_admin_action(
            request.admin_id,
            "admin_change_password",
            details={"email": admin.get("email")},
        )

        return jsonify({"success": True, "message": "Password changed successfully"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ===================== ADMIN DASHBOARD =====================


@app.route("/api/admin/dashboard")
@require_admin_auth
def get_dashboard():
    try:
        period = request.args.get("period", "daily")

        # Get total counts
        total_users = len(
            supabase.table("users").select("id", count="exact").execute().data or []
        )
        total_videos = len(
            supabase.table("videos").select("id", count="exact").execute().data or []
        )
        pending_reports = len(
            supabase.table("reports")
            .select("id", count="exact")
            .eq("status", "pending")
            .execute()
            .data
            or []
        )

        # Get today's new users
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        new_today = len(
            supabase.table("users")
            .select("id", count="exact")
            .gte("created_at", f"{today}T00:00:00")
            .execute()
            .data
            or []
        )

        # Get active users today (users who logged in today)
        # Note: active_today is estimated from recent activity since last_login column may not exist
        active_today = new_today  # Use new_today as approximation

        # Get user growth data (last 7 days)
        user_growth_labels = []
        user_growth_data = []
        for i in range(6, -1, -1):
            date = (datetime.datetime.now() - datetime.timedelta(days=i)).strftime(
                "%Y-%m-%d"
            )
            user_growth_labels.append(date)
            count = len(
                supabase.table("users")
                .select("id", count="exact")
                .gte("created_at", f"{date}T00:00:00")
                .lt("created_at", f"{date}T23:59:59")
                .execute()
                .data
                or []
            )
            user_growth_data.append(count)

        # Get video uploads data (last 7 days)
        video_uploads_labels = []
        video_uploads_data = []
        for i in range(6, -1, -1):
            date = (datetime.datetime.now() - datetime.timedelta(days=i)).strftime(
                "%Y-%m-%d"
            )
            video_uploads_labels.append(date)
            count = len(
                supabase.table("videos")
                .select("id", count="exact")
                .gte("created_at", f"{date}T00:00:00")
                .lt("created_at", f"{date}T23:59:59")
                .execute()
                .data
                or []
            )
            video_uploads_data.append(count)

        # Get recent users
        recent_users = (
            supabase.table("users")
            .select("*")
            .order("created_at", desc=True)
            .limit(5)
            .execute()
        )

        # Get top videos - order by created_at to avoid missing views_count column
        top_videos = (
            supabase.table("videos")
            .select("*")
            .order("created_at", desc=True)
            .limit(5)
            .execute()
        )

        # Get pending reports
        pending_reports_list = (
            supabase.table("reports")
            .select("*")
            .eq("status", "pending")
            .limit(5)
            .execute()
        )

        log_admin_action(request.admin_id, "view_dashboard")

        return jsonify(
            {
                "success": True,
                "data": {
                    "stats": {
                        "total_users": total_users,
                        "new_today": new_today,
                        "active_today": active_today,
                        "total_videos": total_videos,
                        "pending_reports": pending_reports,
                    },
                    "chart_data": {
                        "user_growth": {
                            "labels": user_growth_labels,
                            "data": user_growth_data,
                        },
                        "video_uploads": {
                            "labels": video_uploads_labels,
                            "data": video_uploads_data,
                        },
                    },
                    "recent_users": recent_users.data or [],
                    "top_videos": top_videos.data or [],
                    "pending_reports_list": pending_reports_list.data or [],
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ===================== ADMIN USERS =====================


@app.route("/api/admin/users")
@require_admin_auth
def get_users():
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)
        search = request.args.get("search", "")
        status = request.args.get("status", "all")
        role = request.args.get("role", "all")

        offset = (page - 1) * per_page

        # Build query
        query = supabase.table("users").select("*", count="exact")

        if search:
            query = query.or_(f"username.ilike.%{search}%,email.ilike.%{search}%")

        if status == "active":
            query = query.eq("is_banned", False)
        elif status == "banned":
            query = query.eq("is_banned", True)
        elif status == "verified":
            query = query.eq("is_verified", True)

        if role == "user":
            query = query.eq("role", "user")
        elif role == "creator":
            query = query.eq("role", "creator")
        elif role == "admin":
            query = query.eq("role", "admin")

        # Get total count
        total = query.execute().count or 0

        # Get paginated data
        users_data = (
            query.range(offset, offset + per_page - 1)
            .order("created_at", desc=True)
            .execute()
        )

        log_admin_action(
            request.admin_id, "view_users", details={"page": page, "search": search}
        )

        return jsonify(
            {
                "success": True,
                "data": {
                    "users": users_data.data or [],
                    "total": total,
                    "page": page,
                    "per_page": per_page,
                    "total_pages": (total + per_page - 1) // per_page
                    if total > 0
                    else 1,
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/users/<user_id>")
@require_admin_auth
def get_user(user_id):
    try:
        user_data = supabase.table("users").select("*").eq("id", user_id).execute()

        if not user_data.data:
            return jsonify({"success": False, "error": "User not found"}), 404

        # Get user's videos
        videos_data = (
            supabase.table("videos")
            .select("*")
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .limit(20)
            .execute()
        )

        log_admin_action(request.admin_id, "view_user", details={"user_id": user_id})

        return jsonify(
            {
                "success": True,
                "data": {
                    "user": user_data.data[0],
                    "videos": videos_data.data or [],
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/users/<user_id>", methods=["PUT"])
@require_admin_auth
def update_user(user_id):
    """Update user"""
    try:
        data = request.get_json()

        # Check if user exists
        user_data = supabase.table("users").select("*").eq("id", user_id).execute()

        if not user_data.data:
            return jsonify({"success": False, "error": "User not found"}), 404

        # Build update data
        update_data = {}
        allowed_fields = [
            "username",
            "display_name",
            "email",
            "bio",
            "country",
            "phone",
        ]

        for field in allowed_fields:
            if field in data:
                update_data[field] = data[field]

        if not update_data:
            return jsonify(
                {"success": False, "error": "No valid fields to update"}
            ), 400

        # Update user in Supabase
        result = supabase.table("users").update(update_data).eq("id", user_id).execute()

        log_admin_action(
            request.admin_id,
            "update_user",
            details={"user_id": user_id, "fields": list(update_data.keys())},
        )

        return jsonify({"success": True, "data": result.data[0]}), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/users/<user_id>/videos")
@require_admin_auth
def get_user_videos(user_id):
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 12, type=int)

        offset = (page - 1) * per_page

        videos_data = (
            supabase.table("videos")
            .select("*", count="exact")
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .range(offset, offset + per_page - 1)
            .execute()
        )

        total = videos_data.count or 0

        return jsonify(
            {
                "success": True,
                "data": {
                    "videos": videos_data.data or [],
                    "total": total,
                    "page": page,
                    "per_page": per_page,
                    "total_pages": (total + per_page - 1) // per_page
                    if total > 0
                    else 1,
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/users/<user_id>/ban", methods=["POST"])
@require_admin_auth
def ban_user(user_id):
    try:
        data = request.get_json()
        reason = data.get("reason", "")
        duration = data.get("duration", "permanent")

        # Calculate ban expiry
        ban_expiry = None
        if duration != "permanent":
            days = int(duration) if duration.isdigit() else 30
            ban_expiry = (
                datetime.datetime.now() + datetime.timedelta(days=days)
            ).isoformat()

        supabase.table("users").update(
            {
                "is_banned": True,
                "ban_reason": reason,
                "ban_duration": duration,
                "ban_expiry": ban_expiry,
                "banned_at": datetime.datetime.now().isoformat(),
                "banned_by": request.admin_id,
            }
        ).eq("id", user_id).execute()

        log_admin_action(
            request.admin_id,
            "ban_user",
            target_id=user_id,
            target_type="user",
            details={"reason": reason},
        )

        return jsonify({"success": True, "message": "User banned successfully"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/users/<user_id>/unban", methods=["POST"])
@require_admin_auth
def unban_user(user_id):
    try:
        supabase.table("users").update(
            {
                "is_banned": False,
                "ban_reason": None,
                "banned_at": None,
                "banned_by": None,
            }
        ).eq("id", user_id).execute()

        log_admin_action(
            request.admin_id, "unban_user", target_id=user_id, target_type="user"
        )

        return jsonify({"success": True, "message": "User unbanned successfully"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/users/<user_id>/verify", methods=["POST"])
@require_admin_auth
def verify_user(user_id):
    try:
        supabase.table("users").update(
            {"is_verified": True, "verified_at": datetime.datetime.now().isoformat()}
        ).eq("id", user_id).execute()

        log_admin_action(
            request.admin_id, "verify_user", target_id=user_id, target_type="user"
        )

        return jsonify({"success": True, "message": "User verified successfully"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/users/<user_id>/unverify", methods=["POST"])
@require_admin_auth
def unverify_user(user_id):
    try:
        supabase.table("users").update({"is_verified": False, "verified_at": None}).eq(
            "id", user_id
        ).execute()

        log_admin_action(
            request.admin_id, "unverify_user", target_id=user_id, target_type="user"
        )

        return jsonify({"success": True, "message": "User unverified successfully"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/users/<user_id>", methods=["DELETE"])
@require_admin_auth
def delete_user(user_id):
    try:
        supabase.table("users").delete().eq("id", user_id).execute()

        log_admin_action(
            request.admin_id, "delete_user", target_id=user_id, target_type="user"
        )

        return jsonify({"success": True, "message": "User deleted successfully"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/users/stats")
@require_admin_auth
def get_users_stats():
    try:
        total = len(
            supabase.table("users").select("id", count="exact").execute().data or []
        )
        active = len(
            supabase.table("users")
            .select("id", count="exact")
            .eq("is_banned", False)
            .execute()
            .data
            or []
        )
        banned = len(
            supabase.table("users")
            .select("id", count="exact")
            .eq("is_banned", True)
            .execute()
            .data
            or []
        )
        verified = len(
            supabase.table("users")
            .select("id", count="exact")
            .eq("is_verified", True)
            .execute()
            .data
            or []
        )

        return jsonify(
            {
                "success": True,
                "data": {
                    "total": total,
                    "active": active,
                    "banned": banned,
                    "verified": verified,
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ===================== ADMIN VIDEOS =====================


@app.route("/api/admin/videos")
@require_admin_auth
def get_videos():
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 12, type=int)
        search = request.args.get("search", "")
        status = request.args.get("status", "all")

        offset = (page - 1) * per_page

        query = supabase.table("videos").select("*", count="exact")

        if search:
            query = query.or_(f"title.ilike.%{search}%,description.ilike.%{search}%")

        if status == "pending":
            query = query.eq("status", "pending")
        elif status == "approved":
            query = query.eq("status", "approved")
        elif status == "rejected":
            query = query.eq("status", "rejected")
        elif status == "trending":
            query = query.eq("is_trending", True)

        total = query.execute().count or 0
        videos_data = (
            query.range(offset, offset + per_page - 1)
            .order("created_at", desc=True)
            .execute()
        )

        log_admin_action(request.admin_id, "view_videos", details={"page": page})

        return jsonify(
            {
                "success": True,
                "data": {
                    "videos": videos_data.data or [],
                    "total": total,
                    "page": page,
                    "per_page": per_page,
                    "total_pages": (total + per_page - 1) // per_page
                    if total > 0
                    else 1,
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/videos/<video_id>")
@require_admin_auth
def get_video(video_id):
    try:
        video_data = supabase.table("videos").select("*").eq("id", video_id).execute()

        if not video_data.data:
            return jsonify({"success": False, "error": "Video not found"}), 404

        # Get creator info
        user_data = (
            supabase.table("users")
            .select("*")
            .eq("id", video_data.data[0].get("user_id"))
            .execute()
        )

        log_admin_action(request.admin_id, "view_video", details={"video_id": video_id})

        return jsonify(
            {
                "success": True,
                "data": {
                    "video": video_data.data[0],
                    "creator": user_data.data[0] if user_data.data else None,
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/videos/<video_id>/status", methods=["PUT"])
@require_admin_auth
def update_video_status(video_id):
    try:
        data = request.get_json()
        status = data.get("status", "")
        reason = data.get("reason", "")

        update_data = {"status": status}
        if reason:
            update_data["rejection_reason"] = reason

        supabase.table("videos").update(update_data).eq("id", video_id).execute()

        log_admin_action(
            request.admin_id,
            "update_video_status",
            target_id=video_id,
            target_type="video",
            details={"status": status, "reason": reason},
        )

        return jsonify({"success": True, "message": f"Video {status} successfully"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/videos/<video_id>/trending", methods=["POST"])
@require_admin_auth
def set_video_trending(video_id):
    try:
        supabase.table("videos").update({"is_trending": True}).eq(
            "id", video_id
        ).execute()

        log_admin_action(
            request.admin_id,
            "set_video_trending",
            target_id=video_id,
            target_type="video",
        )

        return jsonify({"success": True, "message": "Video set as trending"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/videos/<video_id>/trending", methods=["DELETE"])
@require_admin_auth
def remove_video_trending(video_id):
    try:
        supabase.table("videos").update({"is_trending": False}).eq(
            "id", video_id
        ).execute()

        log_admin_action(
            request.admin_id,
            "remove_video_trending",
            target_id=video_id,
            target_type="video",
        )

        return jsonify({"success": True, "message": "Video removed from trending"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/videos/<video_id>/featured", methods=["POST"])
@require_admin_auth
def set_video_featured(video_id):
    try:
        supabase.table("videos").update({"is_featured": True}).eq(
            "id", video_id
        ).execute()

        log_admin_action(
            request.admin_id,
            "set_video_featured",
            target_id=video_id,
            target_type="video",
        )

        return jsonify({"success": True, "message": "Video set as featured"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/videos/<video_id>/featured", methods=["DELETE"])
@require_admin_auth
def remove_video_featured(video_id):
    try:
        supabase.table("videos").update({"is_featured": False}).eq(
            "id", video_id
        ).execute()

        log_admin_action(
            request.admin_id,
            "remove_video_featured",
            target_id=video_id,
            target_type="video",
        )

        return jsonify({"success": True, "message": "Video removed from featured"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/videos/<video_id>", methods=["DELETE"])
@require_admin_auth
def delete_video(video_id):
    try:
        supabase.table("videos").delete().eq("id", video_id).execute()

        log_admin_action(
            request.admin_id, "delete_video", target_id=video_id, target_type="video"
        )

        return jsonify({"success": True, "message": "Video deleted successfully"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/videos/stats")
@require_admin_auth
def get_videos_stats():
    try:
        total = len(
            supabase.table("videos").select("id", count="exact").execute().data or []
        )
        pending = len(
            supabase.table("videos")
            .select("id", count="exact")
            .eq("status", "pending")
            .execute()
            .data
            or []
        )
        approved = len(
            supabase.table("videos")
            .select("id", count="exact")
            .eq("status", "approved")
            .execute()
            .data
            or []
        )
        rejected = len(
            supabase.table("videos")
            .select("id", count="exact")
            .eq("status", "rejected")
            .execute()
            .data
            or []
        )

        return jsonify(
            {
                "success": True,
                "data": {
                    "total": total,
                    "pending": pending,
                    "approved": approved,
                    "rejected": rejected,
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ===================== ADMIN REPORTS =====================


@app.route("/api/admin/reports")
@require_admin_auth
def get_reports():
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)
        status = request.args.get("status", "all")
        report_type = request.args.get("type", "all")

        offset = (page - 1) * per_page

        query = supabase.table("reports").select("*", count="exact")

        if status == "pending":
            query = query.eq("status", "pending")
        elif status == "resolved":
            query = query.eq("status", "resolved")
        elif status == "dismissed":
            query = query.eq("status", "dismissed")

        if report_type == "video":
            query = query.not_.is_("reported_video_id", "null")
        elif report_type == "user":
            query = query.not_.is_("reported_user_id", "null")

        total = query.execute().count or 0
        reports_data = (
            query.range(offset, offset + per_page - 1)
            .order("created_at", desc=True)
            .execute()
        )

        log_admin_action(request.admin_id, "view_reports", details={"page": page})

        return jsonify(
            {
                "success": True,
                "data": {
                    "reports": reports_data.data or [],
                    "total": total,
                    "page": page,
                    "per_page": per_page,
                    "total_pages": (total + per_page - 1) // per_page
                    if total > 0
                    else 1,
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/reports/<report_id>")
@require_admin_auth
def get_report(report_id):
    try:
        report_data = (
            supabase.table("reports").select("*").eq("id", report_id).execute()
        )

        if not report_data.data:
            return jsonify({"success": False, "error": "Report not found"}), 404

        return jsonify({"success": True, "data": report_data.data[0]})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/reports/<report_id>/resolve", methods=["POST"])
@require_admin_auth
def resolve_report(report_id):
    try:
        data = request.get_json()
        resolution = data.get("resolution", "")  # dismissed, content_removed, warned
        notes = data.get("notes", "")

        supabase.table("reports").update(
            {
                "status": "resolved",
                "resolution": resolution,
                "resolved_notes": notes,
                "resolved_by": request.admin_id,
                "resolved_at": datetime.datetime.now().isoformat(),
            }
        ).eq("id", report_id).execute()

        log_admin_action(
            request.admin_id,
            "resolve_report",
            target_id=report_id,
            target_type="report",
            details={"resolution": resolution, "notes": notes},
        )

        return jsonify({"success": True, "message": "Report resolved successfully"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/reports/stats")
@require_admin_auth
def get_reports_stats():
    try:
        total = len(
            supabase.table("reports").select("id", count="exact").execute().data or []
        )
        pending = len(
            supabase.table("reports")
            .select("id", count="exact")
            .eq("status", "pending")
            .execute()
            .data
            or []
        )
        resolved = len(
            supabase.table("reports")
            .select("id", count="exact")
            .eq("status", "resolved")
            .execute()
            .data
            or []
        )
        dismissed = len(
            supabase.table("reports")
            .select("id", count="exact")
            .eq("status", "dismissed")
            .execute()
            .data
            or []
        )

        return jsonify(
            {
                "success": True,
                "data": {
                    "total": total,
                    "pending": pending,
                    "resolved": resolved,
                    "dismissed": dismissed,
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ===================== ADMIN APPEALS =====================


@app.route("/api/admin/appeals")
@require_admin_auth
def get_appeals():
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)
        status = request.args.get("status", "all")

        offset = (page - 1) * per_page

        query = supabase.table("user_appeals").select("*", count="exact")

        if status == "pending":
            query = query.eq("status", "pending")
        elif status == "approved":
            query = query.eq("status", "approved")
        elif status == "rejected":
            query = query.eq("status", "rejected")

        total = query.execute().count or 0
        appeals_data = (
            query.range(offset, offset + per_page - 1)
            .order("created_at", desc=True)
            .execute()
        )

        return jsonify(
            {
                "success": True,
                "data": {
                    "appeals": appeals_data.data or [],
                    "total": total,
                    "page": page,
                    "per_page": per_page,
                    "total_pages": (total + per_page - 1) // per_page
                    if total > 0
                    else 1,
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/appeals/<appeal_id>/approve", methods=["POST"])
@require_admin_auth
def approve_appeal(appeal_id):
    try:
        data = request.get_json()
        notes = data.get("notes", "")

        # Get appeal to find user
        appeal_data = (
            supabase.table("user_appeals").select("*").eq("id", appeal_id).execute()
        )
        if not appeal_data.data:
            return jsonify({"success": False, "error": "Appeal not found"}), 404

        user_id = appeal_data.data[0].get("user_id")

        # Unban the user
        if user_id:
            supabase.table("users").update(
                {
                    "is_banned": False,
                    "ban_reason": None,
                    "banned_at": None,
                    "banned_by": None,
                }
            ).eq("id", user_id).execute()

        # Update appeal status
        supabase.table("user_appeals").update(
            {
                "status": "approved",
                "notes": notes,
                "reviewed_by": request.admin_id,
                "reviewed_at": datetime.datetime.now().isoformat(),
            }
        ).eq("id", appeal_id).execute()

        log_admin_action(
            request.admin_id,
            "approve_appeal",
            target_id=appeal_id,
            target_type="appeal",
            details={"user_id": user_id},
        )

        return jsonify({"success": True, "message": "Appeal approved successfully"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/appeals/<appeal_id>/reject", methods=["POST"])
@require_admin_auth
def reject_appeal(appeal_id):
    try:
        data = request.get_json()
        notes = data.get("notes", "")

        supabase.table("user_appeals").update(
            {
                "status": "rejected",
                "notes": notes,
                "reviewed_by": request.admin_id,
                "reviewed_at": datetime.datetime.now().isoformat(),
            }
        ).eq("id", appeal_id).execute()

        log_admin_action(
            request.admin_id, "reject_appeal", target_id=appeal_id, target_type="appeal"
        )

        return jsonify({"success": True, "message": "Appeal rejected"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ===================== ADMIN SETTINGS =====================


@app.route("/api/admin/settings")
@require_admin_auth
def get_settings():
    try:
        settings_data = supabase.table("settings").select("*").execute()

        settings_dict = {}
        for s in settings_data.data or []:
            key = s.get("key", "")
            value = s.get("value", "")
            # Parse JSON values
            if value in ("true", "false"):
                settings_dict[key] = value == "true"
            elif value.isdigit():
                settings_dict[key] = int(value)
            else:
                settings_dict[key] = value

        # Get banned words
        banned_words_data = supabase.table("banned_words").select("*").execute()

        # Get app version
        app_version_data = (
            supabase.table("app_versions")
            .select("*")
            .order("created_at", desc=True)
            .limit(1)
            .execute()
        )

        log_admin_action(request.admin_id, "view_settings")

        return jsonify(
            {
                "success": True,
                "data": {
                    "settings": settings_dict,
                    "banned_words": banned_words_data.data or [],
                    "app_version": app_version_data.data[0]
                    if app_version_data.data
                    else None,
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/settings", methods=["PUT"])
@require_admin_auth
def update_settings():
    try:
        data = request.get_json()

        for key, value in data.items():
            # Check if setting exists
            existing = supabase.table("settings").select("id").eq("key", key).execute()

            if existing.data:
                supabase.table("settings").update({"value": str(value)}).eq(
                    "key", key
                ).execute()
            else:
                supabase.table("settings").insert(
                    {"key": key, "value": str(value)}
                ).execute()

        log_admin_action(
            request.admin_id, "update_settings", details={"keys": list(data.keys())}
        )

        return jsonify({"success": True, "message": "Settings saved successfully"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/settings/banned-words", methods=["POST"])
@require_admin_auth
def add_banned_word():
    try:
        data = request.get_json()
        word = data.get("word", "")
        category = data.get("category", "inappropriate")
        severity = data.get("severity", "medium")

        supabase.table("banned_words").insert(
            {
                "word": word,
                "category": category,
                "severity": severity,
                "created_by": request.admin_id,
            }
        ).execute()

        log_admin_action(request.admin_id, "add_banned_word", details={"word": word})

        return jsonify({"success": True, "message": "Banned word added"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/settings/banned-words/<word_id>", methods=["DELETE"])
@require_admin_auth
def delete_banned_word(word_id):
    try:
        supabase.table("banned_words").delete().eq("id", word_id).execute()

        log_admin_action(request.admin_id, "delete_banned_word", target_id=word_id)

        return jsonify({"success": True, "message": "Banned word removed"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ===================== APP VERSION =====================


@app.route("/api/admin/app-version")
@require_admin_auth
def get_app_version():
    try:
        version_data = (
            supabase.table("app_versions")
            .select("*")
            .order("created_at", desc=True)
            .limit(1)
            .execute()
        )

        return jsonify(
            {
                "success": True,
                "data": version_data.data[0]
                if version_data.data
                else {
                    "ios_version": "1.0.0",
                    "android_version": "1.0.0",
                    "ios_min_version": "1.0.0",
                    "android_min_version": "1.0.0",
                    "force_update": False,
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/app-version", methods=["PUT"])
@require_admin_auth
def update_app_version():
    try:
        data = request.get_json()

        # Check if version exists
        existing = supabase.table("app_versions").select("id").execute()

        if existing.data:
            supabase.table("app_versions").update(data).execute()
        else:
            supabase.table("app_versions").insert(data).execute()

        log_admin_action(request.admin_id, "update_app_version")

        return jsonify({"success": True, "message": "App version updated"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/app-version/history")
@require_admin_auth
def get_version_history():
    try:
        history_data = (
            supabase.table("app_versions")
            .select("*")
            .order("created_at", desc=True)
            .limit(20)
            .execute()
        )

        return jsonify({"success": True, "data": history_data.data or []})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ===================== ADMIN NOTIFICATIONS =====================


@app.route("/api/admin/notifications/send", methods=["POST"])
@require_admin_auth
def send_notification():
    try:
        data = request.get_json()

        title = data.get("title", "")
        message = data.get("message", "")
        target_type = data.get("target_type", "all")  # all, specific, group
        target_users = data.get("target_users", [])
        user_group = data.get("user_group", "")
        scheduled_at = data.get("scheduled_at", None)

        # Get total users count
        if target_type == "all":
            users_count = len(
                supabase.table("users").select("id", count="exact").execute().data or []
            )
        elif target_type == "specific":
            users_count = len(target_users)
        elif target_type == "group":
            query = supabase.table("users").select("id", count="exact")
            if user_group == "creators":
                query = query.eq("role", "creator")
            users_count = query.execute().count or 0
        else:
            users_count = 0

        # Create notification
        notification_data = {
            "title": title,
            "message": message,
            "target_type": target_type,
            "target_users": target_users,
            "user_group": user_group,
            "sender_id": request.admin_id,
            "status": "scheduled" if scheduled_at else "sent",
            "sent_count": 0,
            "scheduled_at": scheduled_at,
        }

        result = supabase.table("notifications").insert(notification_data).execute()

        log_admin_action(
            request.admin_id,
            "send_notification",
            details={
                "title": title,
                "target_type": target_type,
                "users_count": users_count,
            },
        )

        return jsonify(
            {"success": True, "message": f"Notification sent to {users_count} users"}
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/notifications")
@require_admin_auth
def get_notifications():
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)

        offset = (page - 1) * per_page

        notifications_data = (
            supabase.table("notifications")
            .select("*", count="exact")
            .range(offset, offset + per_page - 1)
            .order("created_at", desc=True)
            .execute()
        )
        total = notifications_data.count or 0

        return jsonify(
            {
                "success": True,
                "data": {
                    "notifications": notifications_data.data or [],
                    "total": total,
                    "page": page,
                    "per_page": per_page,
                    "total_pages": (total + per_page - 1) // per_page
                    if total > 0
                    else 1,
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/notifications/<notification_id>")
@require_admin_auth
def get_notification(notification_id):
    try:
        notification_data = (
            supabase.table("notifications")
            .select("*")
            .eq("id", notification_id)
            .execute()
        )

        if not notification_data.data:
            return jsonify({"success": False, "error": "Notification not found"}), 404

        return jsonify({"success": True, "data": notification_data.data[0]})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/notifications/<notification_id>", methods=["DELETE"])
@require_admin_auth
def delete_notification(notification_id):
    try:
        supabase.table("notifications").delete().eq("id", notification_id).execute()

        log_admin_action(
            request.admin_id,
            "delete_notification",
            target_id=notification_id,
            target_type="notification",
        )

        return jsonify({"success": True, "message": "Notification deleted"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/notification-templates")
@require_admin_auth
def get_notification_templates():
    try:
        templates_data = (
            supabase.table("notification_templates")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )

        return jsonify({"success": True, "data": templates_data.data or []})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/notification-templates", methods=["POST"])
@require_admin_auth
def create_notification_template():
    try:
        data = request.get_json()

        supabase.table("notification_templates").insert(
            {
                "name": data.get("name", ""),
                "title": data.get("title", ""),
                "message": data.get("message", ""),
                "created_by": request.admin_id,
            }
        ).execute()

        return jsonify({"success": True, "message": "Template created"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/notification-templates/<template_id>", methods=["PUT"])
@require_admin_auth
def update_notification_template(template_id):
    try:
        data = request.get_json()

        supabase.table("notification_templates").update(
            {
                "name": data.get("name", ""),
                "title": data.get("title", ""),
                "message": data.get("message", ""),
            }
        ).eq("id", template_id).execute()

        return jsonify({"success": True, "message": "Template updated"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/notification-templates/<template_id>", methods=["DELETE"])
@require_admin_auth
def delete_notification_template(template_id):
    try:
        supabase.table("notification_templates").delete().eq(
            "id", template_id
        ).execute()

        return jsonify({"success": True, "message": "Template deleted"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ===================== ADMIN ANALYTICS =====================


@app.route("/api/admin/analytics")
@require_admin_auth
def get_analytics():
    try:
        period = request.args.get("period", "daily")

        # Get stats
        total_users = len(
            supabase.table("users").select("id", count="exact").execute().data or []
        )
        total_videos = len(
            supabase.table("videos").select("id", count="exact").execute().data or []
        )
        total_views = 0  # Would need to sum from videos

        # Get growth data
        days = 7 if period == "daily" else 30 if period == "weekly" else 365
        user_growth_labels = []
        user_growth_data = []
        for i in range(days - 1, -1, -1):
            date = (datetime.datetime.now() - datetime.timedelta(days=i)).strftime(
                "%Y-%m-%d"
            )
            user_growth_labels.append(date)
            count = len(
                supabase.table("users")
                .select("id", count="exact")
                .gte("created_at", f"{date}T00:00:00")
                .lt("created_at", f"{date}T23:59:59")
                .execute()
                .data
                or []
            )
            user_growth_data.append(count)

        # Get video uploads
        video_uploads_labels = []
        video_uploads_data = []
        for i in range(days - 1, -1, -1):
            date = (datetime.datetime.now() - datetime.timedelta(days=i)).strftime(
                "%Y-%m-%d"
            )
            video_uploads_labels.append(date)
            count = len(
                supabase.table("videos")
                .select("id", count="exact")
                .gte("created_at", f"{date}T00:00:00")
                .lt("created_at", f"{date}T23:59:59")
                .execute()
                .data
                or []
            )
            video_uploads_data.append(count)

        # Get top videos
        top_videos = (
            supabase.table("videos")
            .select("*")
            .order("views_count", desc=True)
            .limit(5)
            .execute()
        )

        # Get top creators
        top_creators = (
            supabase.table("users")
            .select("*")
            .eq("role", "creator")
            .order("followers_count", desc=True)
            .limit(5)
            .execute()
        )

        log_admin_action(request.admin_id, "view_analytics", details={"period": period})

        return jsonify(
            {
                "success": True,
                "data": {
                    "stats": {
                        "total_users": total_users,
                        "total_videos": total_videos,
                        "total_views": total_views,
                        "active_users": total_users,  # Simplified
                    },
                    "user_growth": {
                        "labels": user_growth_labels,
                        "data": user_growth_data,
                    },
                    "video_uploads": {
                        "labels": video_uploads_labels,
                        "data": video_uploads_data,
                    },
                    "top_videos": top_videos.data or [],
                    "top_creators": top_creators.data or [],
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/admin/analytics/demographics")
@require_admin_auth
def get_demographics():
    try:
        # Get age distribution (simplified)
        age_groups = {"13-17": 0, "18-24": 0, "25-34": 0, "35-44": 0, "45+": 0}

        # Get gender distribution (simplified)
        gender_dist = {"male": 0, "female": 0, "other": 0}

        # Get country distribution
        users_data = supabase.table("users").select("country").execute()
        country_counts = {}
        for user in users_data.data or []:
            country = user.get("country", "Unknown")
            country_counts[country] = country_counts.get(country, 0) + 1

        # Sort by count
        countries = sorted(country_counts.items(), key=lambda x: x[1], reverse=True)[
            :10
        ]

        return jsonify(
            {
                "success": True,
                "data": {
                    "age_groups": age_groups,
                    "gender": gender_dist,
                    "countries": [{"country": c[0], "count": c[1]} for c in countries],
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ===================== INITIALIZE =====================

with app.app_context():
    init_db(app)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
