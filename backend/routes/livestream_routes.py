"""
ARS Nepal Admin Panel - Livestream Routes
Live streams management endpoints
"""

from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta

from config.admin_auth import require_admin_auth
from config.database import supabase

# Create blueprint
livestream_bp = Blueprint("livestreams", __name__)


@livestream_bp.route("/active", methods=["GET"])
@require_admin_auth
def get_active_streams():
    """Get currently active live streams"""
    try:
        result = (
            supabase.table("live_streams").select("*").eq("status", "live").execute()
        )

        # Get creator details
        user_ids = list(
            set([s.get("user_id") for s in result.data or [] if s.get("user_id")])
        )
        users_data = {}
        if user_ids:
            users_result = (
                supabase.table("users")
                .select("id,username,avatar_url")
                .in_("id", user_ids)
                .execute()
            )
            for user in users_result.data or []:
                users_data[user["id"]] = user

        formatted = []
        for s in result.data or []:
            user = users_data.get(s.get("user_id"), {})
            # Calculate duration
            started_at = s.get("started_at")
            duration = "0m"
            if started_at:
                try:
                    start_time = datetime.fromisoformat(
                        started_at.replace("Z", "+00:00")
                    )
                    duration_seconds = (
                        datetime.utcnow() - start_time.replace(tzinfo=None)
                    ).seconds
                    hours = duration_seconds // 3600
                    minutes = (duration_seconds % 3600) // 60
                    duration = f"{hours}h {minutes}m" if hours > 0 else f"{minutes}m"
                except:
                    pass

            formatted.append(
                {
                    "id": s.get("id"),
                    "user_id": s.get("user_id"),
                    "username": user.get("username", "Unknown"),
                    "avatar_url": user.get("avatar_url"),
                    "title": s.get("title"),
                    "viewer_count": s.get("viewer_count", 0),
                    "coins_earned": s.get("coins_earned", 0),
                    "started_at": s.get("started_at"),
                    "duration": duration,
                }
            )

        return jsonify({"success": True, "data": formatted})

    except Exception as e:
        print(f"Error getting active streams: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@livestream_bp.route("/history", methods=["GET"])
@require_admin_auth
def get_stream_history():
    """Get stream history with pagination"""
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)

        per_page = min(per_page, 100)
        offset = (page - 1) * per_page

        query = supabase.table("live_streams").select("*", count="exact")
        query = query.order("ended_at", desc=True).range(offset, offset + per_page - 1)

        result = query.execute()
        streams = result.data or []
        total = result.count or 0

        # Get creator details
        user_ids = list(set([s.get("user_id") for s in streams if s.get("user_id")]))
        users_data = {}
        if user_ids:
            users_result = (
                supabase.table("users")
                .select("id,username,avatar_url")
                .in_("id", user_ids)
                .execute()
            )
            for user in users_result.data or []:
                users_data[user["id"]] = user

        formatted = []
        for s in streams:
            user = users_data.get(s.get("user_id"), {})
            formatted.append(
                {
                    "id": s.get("id"),
                    "user_id": s.get("user_id"),
                    "username": user.get("username", "Unknown"),
                    "avatar_url": user.get("avatar_url"),
                    "title": s.get("title"),
                    "duration": s.get("duration", "0m"),
                    "max_viewers": s.get("max_viewers", 0),
                    "total_viewers": s.get("total_viewers", 0),
                    "coins_earned": s.get("coins_earned", 0),
                    "status": s.get("status"),
                    "started_at": s.get("started_at"),
                    "ended_at": s.get("ended_at"),
                }
            )

        return jsonify(
            {
                "success": True,
                "data": {
                    "streams": formatted,
                    "total": total,
                    "page": page,
                    "per_page": per_page,
                },
            }
        )

    except Exception as e:
        print(f"Error getting stream history: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@livestream_bp.route("/<stream_id>/force-stop", methods=["POST"])
@require_admin_auth
def force_stop_stream(stream_id):
    """Force stop a live stream"""
    try:
        result = (
            supabase.table("live_streams")
            .update(
                {
                    "status": "stopped",
                    "ended_at": datetime.utcnow().isoformat(),
                    "updated_at": datetime.utcnow().isoformat(),
                }
            )
            .eq("id", stream_id)
            .execute()
        )

        if result.data:
            return jsonify({"success": True, "message": "Stream stopped successfully"})
        else:
            return jsonify({"success": False, "error": "Stream not found"}), 404

    except Exception as e:
        print(f"Error stopping stream: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@livestream_bp.route("/<stream_id>/details", methods=["GET"])
@require_admin_auth
def get_stream_details(stream_id):
    """Get detailed info about a stream"""
    try:
        result = (
            supabase.table("live_streams").select("*").eq("id", stream_id).execute()
        )

        if not result.data:
            return jsonify({"success": False, "error": "Stream not found"}), 404

        stream = result.data[0]

        # Get creator info
        user_result = (
            supabase.table("users")
            .select("id,username,avatar_url,email")
            .eq("id", stream.get("user_id"))
            .execute()
        )
        user = user_result.data[0] if user_result.data else {}

        return jsonify(
            {
                "success": True,
                "data": {
                    "stream": stream,
                    "creator": user,
                },
            }
        )

    except Exception as e:
        print(f"Error getting stream details: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@livestream_bp.route("/stats", methods=["GET"])
@require_admin_auth
def get_stream_stats():
    """Get livestream statistics"""
    try:
        # Currently live
        live_result = (
            supabase.table("live_streams")
            .select("id", count="exact")
            .eq("status", "live")
            .execute()
        )
        currently_live = live_result.count or 0

        # Streams today
        today = datetime.utcnow().date().isoformat()
        streams_today = (
            supabase.table("live_streams")
            .select("id", count="exact")
            .gte("created_at", today)
            .execute()
        )
        total_streams_today = streams_today.count or 0

        # Total viewers now
        viewers_result = (
            supabase.table("live_streams")
            .select("viewer_count")
            .eq("status", "live")
            .execute()
        )
        total_viewers_now = sum(
            r.get("viewer_count", 0) for r in viewers_result.data or []
        )

        # Coins earned today
        coins_result = supabase.table("live_streams").select("coins_earned").execute()
        coins_today = sum(r.get("coins_earned", 0) for r in coins_result.data or [])

        return jsonify(
            {
                "success": True,
                "data": {
                    "currently_live": currently_live,
                    "streams_today": total_streams_today,
                    "viewers_now": total_viewers_now,
                    "coins_earned_today": coins_today,
                },
            }
        )

    except Exception as e:
        print(f"Error getting stream stats: {e}")
        return jsonify({"success": False, "error": str(e)}), 500
