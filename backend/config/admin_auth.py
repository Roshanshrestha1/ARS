"""
Admin Authentication - Reads from Supabase admins table
COMPLETELY SEPARATE from users table
Saves IP to admin_logs AND updates last_login_ip in admins table
"""

import bcrypt
import datetime
from functools import wraps

from flask import request
from config.database import supabase_service


def get_admin_by_email(email):
    """Get admin by email from Supabase admins table"""
    email = email.strip().lower()

    try:
        response = (
            supabase_service.table("admins")
            .select("*")
            .eq("email", email)
            .single()
            .execute()
        )
        if response.data:
            return response.data
    except Exception as e:
        print(f"Error getting admin: {e}")

    return None


def get_admin_by_id(admin_id):
    """Get admin by ID from Supabase admins table"""
    try:
        response = (
            supabase_service.table("admins")
            .select("*")
            .eq("id", admin_id)
            .single()
            .execute()
        )
        if response.data:
            return response.data
    except:
        pass
    return None


def get_real_ip():
    """Get REAL client IP address"""
    # Cloudflare
    cf_ip = request.headers.get("CF-Connecting-IP")
    if cf_ip:
        return cf_ip.strip()

    # X-Forwarded-For - take FIRST (real public IP)
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        ips = [ip.strip() for ip in forwarded.split(",")]
        # Find first non-private IP
        for ip in ips:
            if not ip.startswith(
                ("10.", "192.168.", "172.16.", "127.", "localhost", "::1")
            ):
                return ip
        return ips[0] if ips else "0.0.0.0"

    # X-Real-IP (nginx)
    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        return real_ip.strip()

    # Direct connection
    return request.remote_addr or "127.0.0.1"


def verify_admin_password(admin, password):
    """Verify password - supports both bcrypt AND legacy plain text for migration"""
    pw = admin.get("password", "")

    if not pw or not password:
        return False

    # First try bcrypt (new hashed passwords)
    try:
        if bcrypt.checkpw(password.encode("utf-8"), pw.encode("utf-8")):
            return True
    except Exception as e:
        # Not a bcrypt hash, try plain text (legacy support)
        pass

    # Legacy support: accept plain text passwords (for existing admins)
    # But log a warning to migrate to bcrypt
    if pw == password:
        print(
            f"WARNING: Admin {admin.get('email')} is using plain text password. Please update to bcrypt."
        )
        return True

    return False


def update_admin_last_login(admin_id):
    """Update last_login AND IP in admins table"""
    client_ip = get_real_ip()
    now = datetime.datetime.utcnow().isoformat()

    try:
        supabase_service.table("admins").update(
            {"last_login": now, "updated_at": now, "last_login_ip": client_ip}
        ).eq("id", admin_id).execute()
    except Exception as e:
        print(f"Updating last_login: {e}")

    return client_ip


def log_admin_action(admin_id, action, **kwargs):
    """Log EVERY admin action to admin_logs table"""
    client_ip = get_real_ip()
    user_agent = ""

    try:
        user_agent = request.headers.get("User-Agent", "")[:500] if request else ""
    except:
        pass

    try:
        supabase_service.table("admin_logs").insert(
            {
                "admin_id": admin_id,
                "action": action,
                "ip_address": client_ip,
                "user_agent": user_agent,
                "details": kwargs.get("details"),
                "target_type": kwargs.get("target_type"),
                "target_id": kwargs.get("target_id"),
            }
        ).execute()
    except Exception as e:
        print(f"Logging action: {e}")


def require_admin_auth(f):
    """Decorator - requires valid admin token from admins table"""
    from flask import jsonify

    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.headers.get("Authorization", "")
        if not auth:
            return jsonify(
                {"success": False, "error": "Missing authorization header"}
            ), 401

        token = auth.replace("Bearer ", "").replace("Bearer", "")

        if not token.startswith("admin-token-"):
            return jsonify({"success": False, "error": "Invalid admin token"}), 401

        admin_id = token.replace("admin-token-", "")
        admin = get_admin_by_id(admin_id)

        if not admin:
            return jsonify({"success": False, "error": "Admin not found"}), 401

        is_active = admin.get("is_active", True)
        if not is_active:
            return jsonify({"success": False, "error": "Account disabled"}), 403

        role = admin.get("role", "")
        if role not in ["admin", "super_admin"]:
            return jsonify({"success": False, "error": "Admin access required"}), 403

        request.admin = admin
        request.admin_id = admin.get("id")

        return f(*args, **kwargs)

    return decorated
