"""
ARS Nepal Admin Panel - Security Routes
Security dashboard endpoints
"""

from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta

from config.admin_auth import require_admin_auth
from config.database import supabase

# Create blueprint
security_bp = Blueprint("security", __name__)


@security_bp.route("/stats", methods=["GET"])
@require_admin_auth
def get_security_stats():
    """Get security statistics"""
    try:
        today = datetime.utcnow().date().isoformat()

        # Failed login attempts today
        failed_logins = (
            supabase.table("admin_logs")
            .select("id", count="exact")
            .gte("created_at", today)
            .eq("action", "login_failed")
            .execute()
        )
        failed_login_count = failed_logins.count or 0

        # Suspicious accounts (flagged)
        suspicious = (
            supabase.table("users")
            .select("id", count="exact")
            .eq("is_suspicious", True)
            .execute()
        )
        suspicious_count = suspicious.count or 0

        # Auto banned today
        auto_banned = (
            supabase.table("users")
            .select("id", count="exact")
            .eq("is_banned", True)
            .execute()
        )
        auto_banned_count = auto_banned.count or 0

        # Blocked IPs
        blocked_ips = (
            supabase.table("blocked_ips").select("id", count="exact").execute()
        )
        blocked_ip_count = blocked_ips.count or 0

        # Active sessions (approximate - users with recent activity)
        recent_time = (datetime.utcnow() - timedelta(hours=1)).isoformat()
        sessions = (
            supabase.table("users")
            .select("id", count="exact")
            .gte("last_login", recent_time)
            .execute()
        )
        active_sessions = sessions.count or 0

        return jsonify(
            {
                "success": True,
                "data": {
                    "failed_logins_today": failed_login_count,
                    "suspicious_accounts": suspicious_count,
                    "auto_banned_today": auto_banned_count,
                    "blocked_ips": blocked_ip_count,
                    "active_sessions": active_sessions,
                },
            }
        )

    except Exception as e:
        print(f"Error getting security stats: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@security_bp.route("/failed-logins", methods=["GET"])
@require_admin_auth
def get_failed_logins():
    """Get failed login attempts"""
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)

        per_page = min(per_page, 100)
        offset = (page - 1) * per_page

        query = (
            supabase.table("admin_logs")
            .select("*", count="exact")
            .eq("action", "login_failed")
        )
        query = query.order("created_at", desc=True).range(
            offset, offset + per_page - 1
        )

        result = query.execute()
        logins = result.data or []
        total = result.count or 0

        return jsonify(
            {
                "success": True,
                "data": {
                    "logins": logins,
                    "total": total,
                    "page": page,
                    "per_page": per_page,
                },
            }
        )

    except Exception as e:
        print(f"Error getting failed logins: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@security_bp.route("/suspicious-accounts", methods=["GET"])
@require_admin_auth
def get_suspicious_accounts():
    """Get suspicious accounts"""
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)

        per_page = min(per_page, 100)
        offset = (page - 1) * per_page

        query = (
            supabase.table("users").select("*", count="exact").eq("is_suspicious", True)
        )
        query = query.order("created_at", desc=True).range(
            offset, offset + per_page - 1
        )

        result = query.execute()
        users = result.data or []
        total = result.count or 0

        return jsonify(
            {
                "success": True,
                "data": {
                    "users": users,
                    "total": total,
                    "page": page,
                    "per_page": per_page,
                },
            }
        )

    except Exception as e:
        print(f"Error getting suspicious accounts: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@security_bp.route("/blocked-ips", methods=["GET"])
@require_admin_auth
def get_blocked_ips():
    """Get blocked IP addresses"""
    try:
        result = (
            supabase.table("blocked_ips")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )

        return jsonify({"success": True, "data": result.data or []})

    except Exception as e:
        print(f"Error getting blocked IPs: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@security_bp.route("/block-ip", methods=["POST"])
@require_admin_auth
def block_ip():
    """Block an IP address"""
    try:
        data = request.get_json()

        if not data.get("ip_address"):
            return jsonify({"success": False, "error": "IP address is required"}), 400

        # Check if already blocked
        existing = (
            supabase.table("blocked_ips")
            .select("id")
            .eq("ip_address", data.get("ip_address"))
            .execute()
        )
        if existing.data:
            return jsonify({"success": False, "error": "IP already blocked"}), 400

        ip_data = {
            "ip_address": data.get("ip_address"),
            "reason": data.get("reason", "Manual block"),
            "blocked_by": request.admin_id,
            "created_at": datetime.utcnow().isoformat(),
        }

        result = supabase.table("blocked_ips").insert(ip_data).execute()

        if result.data:
            return jsonify({"success": True, "message": "IP blocked successfully"})
        else:
            return jsonify({"success": False, "error": "Failed to block IP"}), 500

    except Exception as e:
        print(f"Error blocking IP: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@security_bp.route("/blocked-ips/<ip_address>", methods=["DELETE"])
@require_admin_auth
def unblock_ip(ip_address):
    """Unblock an IP address"""
    try:
        result = (
            supabase.table("blocked_ips")
            .delete()
            .eq("ip_address", ip_address)
            .execute()
        )

        if result.data:
            return jsonify({"success": True, "message": "IP unblocked successfully"})
        else:
            return jsonify({"success": False, "error": "IP not found"}), 404

    except Exception as e:
        print(f"Error unblocking IP: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@security_bp.route("/auto-ban-rules", methods=["GET"])
@require_admin_auth
def get_auto_ban_rules():
    """Get auto-ban rules"""
    try:
        result = supabase.table("auto_ban_rules").select("*").execute()

        return jsonify({"success": True, "data": result.data or []})

    except Exception as e:
        print(f"Error getting auto-ban rules: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@security_bp.route("/auto-ban-rules", methods=["PUT"])
@require_admin_auth
def update_auto_ban_rules():
    """Update auto-ban rules"""
    try:
        data = request.get_json()
        rules = data.get("rules", [])

        # Delete existing rules
        supabase.table("auto_ban_rules").delete().execute()

        # Insert new rules
        for rule in rules:
            rule_data = {
                "rule_name": rule.get("rule_name"),
                "condition": rule.get("condition"),
                "threshold": rule.get("threshold"),
                "is_active": rule.get("is_active", True),
                "created_at": datetime.utcnow().isoformat(),
            }
            supabase.table("auto_ban_rules").insert(rule_data).execute()

        return jsonify({"success": True, "message": "Auto-ban rules updated"})

    except Exception as e:
        print(f"Error updating auto-ban rules: {e}")
        return jsonify({"success": False, "error": str(e)}), 500
