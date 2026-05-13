"""
ARS Nepal Admin Panel - Gift Routes
Gift management endpoints
"""

from flask import Blueprint, request, jsonify
from datetime import datetime

from config.admin_auth import require_admin_auth
from config.database import supabase

# Create blueprint
gift_bp = Blueprint("gifts", __name__)


@gift_bp.route("", methods=["GET"])
@require_admin_auth
def get_gifts():
    """Get all gifts"""
    try:
        result = (
            supabase.table("gifts").select("*").order("coin_cost", asc=True).execute()
        )

        return jsonify({"success": True, "data": result.data or []})

    except Exception as e:
        print(f"Error getting gifts: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@gift_bp.route("", methods=["POST"])
@require_admin_auth
def create_gift():
    """Create a new gift"""
    try:
        data = request.get_json()

        if not data.get("name"):
            return jsonify({"success": False, "error": "Gift name is required"}), 400
        if not data.get("coin_cost"):
            return jsonify({"success": False, "error": "Coin cost is required"}), 400

        gift_data = {
            "name": data.get("name"),
            "coin_cost": data.get("coin_cost"),
            "image_url": data.get("image_url"),
            "animation_url": data.get("animation_url"),
            "category": data.get("category", "basic"),
            "is_active": data.get("is_active", True),
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
        }

        result = supabase.table("gifts").insert(gift_data).execute()

        if result.data:
            return jsonify(
                {
                    "success": True,
                    "message": "Gift created successfully",
                    "data": result.data[0],
                }
            )
        else:
            return jsonify({"success": False, "error": "Failed to create gift"}), 500

    except Exception as e:
        print(f"Error creating gift: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@gift_bp.route("/<gift_id>", methods=["PUT"])
@require_admin_auth
def update_gift(gift_id):
    """Update a gift"""
    try:
        data = request.get_json()

        update_data = {
            "updated_at": datetime.utcnow().isoformat(),
        }

        if data.get("name"):
            update_data["name"] = data["name"]
        if data.get("coin_cost") is not None:
            update_data["coin_cost"] = data["coin_cost"]
        if data.get("image_url") is not None:
            update_data["image_url"] = data["image_url"]
        if data.get("animation_url") is not None:
            update_data["animation_url"] = data["animation_url"]
        if data.get("category") is not None:
            update_data["category"] = data["category"]
        if "is_active" in data:
            update_data["is_active"] = data["is_active"]

        result = supabase.table("gifts").update(update_data).eq("id", gift_id).execute()

        if result.data:
            return jsonify({"success": True, "message": "Gift updated successfully"})
        else:
            return jsonify({"success": False, "error": "Gift not found"}), 404

    except Exception as e:
        print(f"Error updating gift: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@gift_bp.route("/<gift_id>", methods=["DELETE"])
@require_admin_auth
def delete_gift(gift_id):
    """Delete a gift"""
    try:
        result = supabase.table("gifts").delete().eq("id", gift_id).execute()

        if result.data:
            return jsonify({"success": True, "message": "Gift deleted successfully"})
        else:
            return jsonify({"success": False, "error": "Gift not found"}), 404

    except Exception as e:
        print(f"Error deleting gift: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@gift_bp.route("/<gift_id>/toggle", methods=["POST"])
@require_admin_auth
def toggle_gift(gift_id):
    """Toggle gift active status"""
    try:
        data = request.get_json()
        is_active = data.get("is_active", True)

        result = (
            supabase.table("gifts")
            .update(
                {
                    "is_active": is_active,
                    "updated_at": datetime.utcnow().isoformat(),
                }
            )
            .eq("id", gift_id)
            .execute()
        )

        if result.data:
            return jsonify(
                {
                    "success": True,
                    "message": f"Gift {'activated' if is_active else 'deactivated'}",
                }
            )
        else:
            return jsonify({"success": False, "error": "Gift not found"}), 404

    except Exception as e:
        print(f"Error toggling gift: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@gift_bp.route("/transactions", methods=["GET"])
@require_admin_auth
def get_gift_transactions():
    """Get gift transactions with pagination"""
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)

        per_page = min(per_page, 100)
        offset = (page - 1) * per_page

        query = supabase.table("user_gifts").select("*", count="exact")
        query = query.order("created_at", desc=True).range(
            offset, offset + per_page - 1
        )

        result = query.execute()
        transactions = result.data or []
        total = result.count or 0

        # Get sender details
        sender_ids = list(
            set([t.get("sender_id") for t in transactions if t.get("sender_id")])
        )
        senders_data = {}
        if sender_ids:
            senders_result = (
                supabase.table("users")
                .select("id,username,avatar_url")
                .in_("id", sender_ids)
                .execute()
            )
            for user in senders_result.data or []:
                senders_data[user["id"]] = user

        # Get receiver details
        receiver_ids = list(
            set([t.get("receiver_id") for t in transactions if t.get("receiver_id")])
        )
        receivers_data = {}
        if receiver_ids:
            receivers_result = (
                supabase.table("users")
                .select("id,username,avatar_url")
                .in_("id", receiver_ids)
                .execute()
            )
            for user in receivers_result.data or []:
                receivers_data[user["id"]] = user

        # Get gift details
        gift_ids = list(
            set([t.get("gift_id") for t in transactions if t.get("gift_id")])
        )
        gifts_data = {}
        if gift_ids:
            gifts_result = (
                supabase.table("gifts")
                .select("id,name,coin_cost")
                .in_("id", gift_ids)
                .execute()
            )
            for gift in gifts_result.data or []:
                gifts_data[gift["id"]] = gift

        formatted = []
        for t in transactions:
            sender = senders_data.get(t.get("sender_id"), {})
            receiver = receivers_data.get(t.get("receiver_id"), {})
            gift = gifts_data.get(t.get("gift_id"), {})
            formatted.append(
                {
                    "id": t.get("id"),
                    "sender_id": t.get("sender_id"),
                    "sender_name": sender.get("username", "Unknown"),
                    "sender_avatar": sender.get("avatar_url"),
                    "receiver_id": t.get("receiver_id"),
                    "receiver_name": receiver.get("username", "Unknown"),
                    "receiver_avatar": receiver.get("avatar_url"),
                    "gift_id": t.get("gift_id"),
                    "gift_name": gift.get("name", "Unknown"),
                    "coins": gift.get("coin_cost", 0),
                    "video_id": t.get("video_id"),
                    "created_at": t.get("created_at"),
                }
            )

        return jsonify(
            {
                "success": True,
                "data": {
                    "transactions": formatted,
                    "total": total,
                    "page": page,
                    "per_page": per_page,
                },
            }
        )

    except Exception as e:
        print(f"Error getting gift transactions: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@gift_bp.route("/stats", methods=["GET"])
@require_admin_auth
def get_gift_stats():
    """Get gift statistics"""
    try:
        today = datetime.utcnow().date().isoformat()

        # Gifts sent today
        gifts_today = supabase.table("user_gifts").select("id", count="exact").execute()
        total_gifts_today = gifts_today.count or 0

        # Coins spent today
        gifts_data = supabase.table("user_gifts").select("gift_id").execute()
        gift_ids = [g.get("gift_id") for g in gifts_data.data or [] if g.get("gift_id")]

        coins_spent_today = 0
        if gift_ids:
            gifts_result = (
                supabase.table("gifts")
                .select("id,coin_cost")
                .in_("id", gift_ids)
                .execute()
            )
            gift_costs = {
                g["id"]: g.get("coin_cost", 0) for g in gifts_result.data or []
            }
            coins_spent_today = sum(
                gift_costs.get(g.get("gift_id"), 0) for g in gifts_data.data or []
            )

        # Most popular gift
        gift_counts = {}
        for g in gifts_data.data or []:
            gid = g.get("gift_id")
            if gid:
                gift_counts[gid] = gift_counts.get(gid, 0) + 1

        most_popular_id = max(gift_counts, key=gift_counts.get) if gift_counts else None
        most_popular = None
        if most_popular_id:
            gift_result = (
                supabase.table("gifts")
                .select("name")
                .eq("id", most_popular_id)
                .execute()
            )
            if gift_result.data:
                most_popular = gift_result.data[0]["name"]

        # Top receiver today
        receivers = {}
        for g in gifts_data.data or []:
            rid = g.get("receiver_id")
            if rid:
                receivers[rid] = receivers.get(rid, 0) + 1

        top_receiver_id = max(receivers, key=receivers.get) if receivers else None
        top_receiver = None
        if top_receiver_id:
            user_result = (
                supabase.table("users")
                .select("username")
                .eq("id", top_receiver_id)
                .execute()
            )
            if user_result.data:
                top_receiver = user_result.data[0]["username"]

        return jsonify(
            {
                "success": True,
                "data": {
                    "gifts_sent_today": total_gifts_today,
                    "coins_spent_today": coins_spent_today,
                    "most_popular_gift": most_popular,
                    "top_receiver": top_receiver,
                },
            }
        )

    except Exception as e:
        print(f"Error getting gift stats: {e}")
        return jsonify({"success": False, "error": str(e)}), 500
