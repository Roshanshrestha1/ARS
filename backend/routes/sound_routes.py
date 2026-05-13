"""
ARS Nepal Admin Panel - Sound Routes
Sound management endpoints for listing, creating, updating, and managing sounds
Uses Supabase directly (not SQLAlchemy)
"""

from flask import Blueprint, request, jsonify
from datetime import datetime

from config.admin_auth import require_admin_auth
from config.database import supabase

# Create blueprint
sound_bp = Blueprint("sounds", __name__)


@sound_bp.route("", methods=["GET"])
@require_admin_auth
def get_sounds():
    """Get all sounds with pagination and filters"""
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)
        search = request.args.get("search", "").strip()
        filter_type = request.args.get("filter", "all")

        per_page = min(per_page, 100)
        offset = (page - 1) * per_page

        # Build query
        query = supabase.table("sounds").select("*", count="exact")

        # Search filter
        if search:
            query = query.or_(f"name.ilike.%{search}%,artist.ilike.%{search}%")

        # Type filter
        if filter_type == "trending":
            query = query.eq("is_trending", True)
        elif filter_type == "licensed":
            query = query.eq("is_licensed", True)
        elif filter_type == "blocked":
            query = query.eq("is_blocked", True)
        elif filter_type == "original":
            query = query.eq("is_original", True)

        # Order and paginate
        query = query.order("created_at", desc=True).range(
            offset, offset + per_page - 1
        )

        result = query.execute()
        sounds = result.data or []
        total = result.count or 0

        # Get usage counts from video_sounds table
        sound_ids = [s["id"] for s in sounds]
        usage_counts = {}
        if sound_ids:
            usage_result = (
                supabase.table("video_sounds")
                .select("sound_id,video_id")
                .in_("sound_id", sound_ids)
                .execute()
            )
            for vs in usage_result.data or []:
                sid = vs.get("sound_id")
                usage_counts[sid] = usage_counts.get(sid, 0) + 1

        sounds_data = []
        for sound in sounds:
            sounds_data.append(
                {
                    "id": sound.get("id"),
                    "name": sound.get("name"),
                    "artist": sound.get("artist"),
                    "audio_url": sound.get("audio_url"),
                    "cover_url": sound.get("cover_url"),
                    "duration": sound.get("duration"),
                    "category": sound.get("category"),
                    "is_licensed": sound.get("is_licensed", False),
                    "is_original": sound.get("is_original", False),
                    "is_trending": sound.get("is_trending", False),
                    "is_blocked": sound.get("is_blocked", False),
                    "usage_count": usage_counts.get(sound.get("id"), 0),
                    "created_at": sound.get("created_at"),
                    "updated_at": sound.get("updated_at"),
                }
            )

        return jsonify(
            {
                "success": True,
                "data": {
                    "sounds": sounds_data,
                    "total": total,
                    "page": page,
                    "per_page": per_page,
                },
            }
        )

    except Exception as e:
        print(f"Error getting sounds: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@sound_bp.route("", methods=["POST"])
@require_admin_auth
def create_sound():
    """Create a new sound"""
    try:
        data = request.get_json()

        # Validate required fields
        if not data.get("name"):
            return jsonify({"success": False, "error": "Sound name is required"}), 400
        if not data.get("artist"):
            return jsonify({"success": False, "error": "Artist name is required"}), 400
        if not data.get("audio_url"):
            return jsonify({"success": False, "error": "Audio URL is required"}), 400

        # Insert into Supabase
        sound_data = {
            "name": data.get("name"),
            "artist": data.get("artist"),
            "audio_url": data.get("audio_url"),
            "cover_url": data.get("cover_url"),
            "duration": data.get("duration", 0),
            "category": data.get("category", "music"),
            "is_licensed": data.get("is_licensed", False),
            "is_original": data.get("is_original", False),
            "is_trending": False,
            "is_blocked": False,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
        }

        result = supabase.table("sounds").insert(sound_data).execute()

        if result.data:
            return jsonify(
                {
                    "success": True,
                    "message": "Sound created successfully",
                    "data": result.data[0],
                }
            )
        else:
            return jsonify({"success": False, "error": "Failed to create sound"}), 500

    except Exception as e:
        print(f"Error creating sound: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@sound_bp.route("/<sound_id>", methods=["PUT"])
@require_admin_auth
def update_sound(sound_id):
    """Update an existing sound"""
    try:
        data = request.get_json()

        # Build update data
        update_data = {}
        if data.get("name"):
            update_data["name"] = data["name"]
        if data.get("artist"):
            update_data["artist"] = data["artist"]
        if data.get("audio_url"):
            update_data["audio_url"] = data["audio_url"]
        if "cover_url" in data:
            update_data["cover_url"] = data["cover_url"]
        if "duration" in data:
            update_data["duration"] = data["duration"]
        if "category" in data:
            update_data["category"] = data["category"]
        if "is_licensed" in data:
            update_data["is_licensed"] = data["is_licensed"]
        if "is_original" in data:
            update_data["is_original"] = data["is_original"]

        update_data["updated_at"] = datetime.utcnow().isoformat()

        result = (
            supabase.table("sounds").update(update_data).eq("id", sound_id).execute()
        )

        if result.data:
            return jsonify({"success": True, "message": "Sound updated successfully"})
        else:
            return jsonify({"success": False, "error": "Sound not found"}), 404

    except Exception as e:
        print(f"Error updating sound: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@sound_bp.route("/<sound_id>", methods=["DELETE"])
@require_admin_auth
def delete_sound(sound_id):
    """Delete a sound"""
    try:
        # First delete associated video_sound records
        supabase.table("video_sounds").delete().eq("sound_id", sound_id).execute()

        # Delete the sound
        result = supabase.table("sounds").delete().eq("id", sound_id).execute()

        if result.data:
            return jsonify({"success": True, "message": "Sound deleted successfully"})
        else:
            return jsonify({"success": False, "error": "Sound not found"}), 404

    except Exception as e:
        print(f"Error deleting sound: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@sound_bp.route("/<sound_id>/trending", methods=["POST"])
@require_admin_auth
def toggle_trending(sound_id):
    """Toggle trending status of a sound"""
    try:
        data = request.get_json()
        is_trending = data.get("is_trending", False)

        result = (
            supabase.table("sounds")
            .update(
                {
                    "is_trending": is_trending,
                    "updated_at": datetime.utcnow().isoformat(),
                }
            )
            .eq("id", sound_id)
            .execute()
        )

        if result.data:
            return jsonify(
                {
                    "success": True,
                    "message": f"Sound {'set to' if is_trending else 'removed from'} trending",
                }
            )
        else:
            return jsonify({"success": False, "error": "Sound not found"}), 404

    except Exception as e:
        print(f"Error toggling trending: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@sound_bp.route("/<sound_id>/block", methods=["POST"])
@require_admin_auth
def toggle_block(sound_id):
    """Toggle block status of a sound"""
    try:
        data = request.get_json()
        is_blocked = data.get("is_blocked", False)

        result = (
            supabase.table("sounds")
            .update(
                {"is_blocked": is_blocked, "updated_at": datetime.utcnow().isoformat()}
            )
            .eq("id", sound_id)
            .execute()
        )

        if result.data:
            return jsonify(
                {
                    "success": True,
                    "message": f"Sound {'blocked' if is_blocked else 'unblocked'}",
                }
            )
        else:
            return jsonify({"success": False, "error": "Sound not found"}), 404

    except Exception as e:
        print(f"Error toggling block: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@sound_bp.route("/<sound_id>/videos", methods=["GET"])
@require_admin_auth
def get_sound_videos(sound_id):
    """Get videos using a specific sound"""
    try:
        # Check if sound exists
        sound_result = (
            supabase.table("sounds").select("id").eq("id", sound_id).execute()
        )
        if not sound_result.data:
            return jsonify({"success": False, "error": "Sound not found"}), 404

        # Get video IDs that use this sound
        video_sounds = (
            supabase.table("video_sounds")
            .select("video_id")
            .eq("sound_id", sound_id)
            .execute()
        )

        video_ids = [vs["video_id"] for vs in video_sounds.data or []]

        videos = []
        if video_ids:
            video_records = (
                supabase.table("videos")
                .select("id,title,thumbnail_url,views_count,created_at")
                .in_("id", video_ids)
                .execute()
            )
            videos = video_records.data or []

        return jsonify({"success": True, "data": videos, "total": len(videos)})

    except Exception as e:
        print(f"Error getting sound videos: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@sound_bp.route("/stats", methods=["GET"])
@require_admin_auth
def get_stats():
    """Get sound statistics"""
    try:
        # Total sounds
        total_result = supabase.table("sounds").select("id", count="exact").execute()
        total = total_result.count or 0

        # Trending sounds
        trending_result = (
            supabase.table("sounds")
            .select("id", count="exact")
            .eq("is_trending", True)
            .execute()
        )
        trending = trending_result.count or 0

        # Licensed sounds
        licensed_result = (
            supabase.table("sounds")
            .select("id", count="exact")
            .eq("is_licensed", True)
            .execute()
        )
        licensed = licensed_result.count or 0

        # Most used sound
        usage_result = supabase.table("video_sounds").select("sound_id").execute()

        usage_counts = {}
        for vs in usage_result.data or []:
            sid = vs.get("sound_id")
            usage_counts[sid] = usage_counts.get(sid, 0) + 1

        most_used = None
        if usage_counts:
            max_sound_id = max(usage_counts, key=usage_counts.get)
            sound_result = (
                supabase.table("sounds")
                .select("id,name")
                .eq("id", max_sound_id)
                .execute()
            )
            if sound_result.data:
                most_used = {
                    "id": sound_result.data[0]["id"],
                    "name": sound_result.data[0]["name"],
                    "usage_count": usage_counts[max_sound_id],
                }

        return jsonify(
            {
                "success": True,
                "data": {
                    "total": total,
                    "trending": trending,
                    "licensed": licensed,
                    "most_used": most_used,
                },
            }
        )

    except Exception as e:
        print(f"Error getting sound stats: {e}")
        return jsonify({"success": False, "error": str(e)}), 500
