"""
ARS Nepal Admin Panel - Coin Routes
Coin packages and transactions management
"""

from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta

from config.admin_auth import require_admin_auth
from config.database import supabase

# Create blueprint
coin_bp = Blueprint("coins", __name__)


@coin_bp.route("/packages", methods=["GET"])
@require_admin_auth
def get_coin_packages():
    """Get all coin packages"""
    try:
        result = (
            supabase.table("coin_packages")
            .select("*")
            .order("price", asc=True)
            .execute()
        )

        return jsonify({"success": True, "data": result.data or []})

    except Exception as e:
        print(f"Error getting coin packages: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@coin_bp.route("/packages", methods=["POST"])
@require_admin_auth
def create_coin_package():
    """Create a new coin package"""
    try:
        data = request.get_json()

        if not data.get("name"):
            return jsonify({"success": False, "error": "Package name is required"}), 400
        if not data.get("coins"):
            return jsonify({"success": False, "error": "Coin amount is required"}), 400
        if not data.get("price"):
            return jsonify({"success": False, "error": "Price is required"}), 400

        package_data = {
            "name": data.get("name"),
            "coins": data.get("coins"),
            "bonus_coins": data.get("bonus_coins", 0),
            "price": data.get("price"),
            "badge_label": data.get("badge_label"),
            "is_active": data.get("is_active", True),
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
        }

        result = supabase.table("coin_packages").insert(package_data).execute()

        if result.data:
            return jsonify(
                {
                    "success": True,
                    "message": "Coin package created successfully",
                    "data": result.data[0],
                }
            )
        else:
            return jsonify({"success": False, "error": "Failed to create package"}), 500

    except Exception as e:
        print(f"Error creating coin package: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@coin_bp.route("/packages/<package_id>", methods=["PUT"])
@require_admin_auth
def update_coin_package(package_id):
    """Update a coin package"""
    try:
        data = request.get_json()

        update_data = {
            "updated_at": datetime.utcnow().isoformat(),
        }

        if data.get("name"):
            update_data["name"] = data["name"]
        if data.get("coins") is not None:
            update_data["coins"] = data["coins"]
        if data.get("bonus_coins") is not None:
            update_data["bonus_coins"] = data["bonus_coins"]
        if data.get("price") is not None:
            update_data["price"] = data["price"]
        if data.get("badge_label") is not None:
            update_data["badge_label"] = data["badge_label"]
        if "is_active" in data:
            update_data["is_active"] = data["is_active"]

        result = (
            supabase.table("coin_packages")
            .update(update_data)
            .eq("id", package_id)
            .execute()
        )

        if result.data:
            return jsonify({"success": True, "message": "Package updated successfully"})
        else:
            return jsonify({"success": False, "error": "Package not found"}), 404

    except Exception as e:
        print(f"Error updating coin package: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@coin_bp.route("/packages/<package_id>", methods=["DELETE"])
@require_admin_auth
def delete_coin_package(package_id):
    """Delete a coin package"""
    try:
        result = supabase.table("coin_packages").delete().eq("id", package_id).execute()

        if result.data:
            return jsonify({"success": True, "message": "Package deleted successfully"})
        else:
            return jsonify({"success": False, "error": "Package not found"}), 404

    except Exception as e:
        print(f"Error deleting coin package: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@coin_bp.route("/packages/<package_id>/toggle", methods=["POST"])
@require_admin_auth
def toggle_package(package_id):
    """Toggle package active status"""
    try:
        data = request.get_json()
        is_active = data.get("is_active", True)

        result = (
            supabase.table("coin_packages")
            .update(
                {
                    "is_active": is_active,
                    "updated_at": datetime.utcnow().isoformat(),
                }
            )
            .eq("id", package_id)
            .execute()
        )

        if result.data:
            return jsonify(
                {
                    "success": True,
                    "message": f"Package {'activated' if is_active else 'deactivated'}",
                }
            )
        else:
            return jsonify({"success": False, "error": "Package not found"}), 404

    except Exception as e:
        print(f"Error toggling package: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@coin_bp.route("/transactions", methods=["GET"])
@require_admin_auth
def get_coin_transactions():
    """Get coin transactions with pagination"""
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)
        filter_type = request.args.get("filter", "all")

        per_page = min(per_page, 100)
        offset = (page - 1) * per_page

        query = supabase.table("coin_transactions").select("*", count="exact")

        if filter_type == "today":
            today = datetime.utcnow().date().isoformat()
            query = query.gte("created_at", today)

        query = query.order("created_at", desc=True).range(
            offset, offset + per_page - 1
        )

        result = query.execute()
        transactions = result.data or []
        total = result.count or 0

        # Get user details
        user_ids = list(
            set([t.get("user_id") for t in transactions if t.get("user_id")])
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

        # Get package details
        package_ids = list(
            set([t.get("package_id") for t in transactions if t.get("package_id")])
        )
        packages_data = {}
        if package_ids:
            packages_result = (
                supabase.table("coin_packages")
                .select("id,name")
                .in_("id", package_ids)
                .execute()
            )
            for pkg in packages_result.data or []:
                packages_data[pkg["id"]] = pkg

        formatted = []
        for t in transactions:
            user = users_data.get(t.get("user_id"), {})
            package = packages_data.get(t.get("package_id"), {})
            formatted.append(
                {
                    "id": t.get("id"),
                    "user_id": t.get("user_id"),
                    "username": user.get("username", "Unknown"),
                    "avatar_url": user.get("avatar_url"),
                    "package_id": t.get("package_id"),
                    "package_name": package.get("name", "Unknown"),
                    "coins": t.get("coins"),
                    "amount_paid": t.get("amount_paid"),
                    "payment_method": t.get("payment_method"),
                    "status": t.get("status"),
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
        print(f"Error getting coin transactions: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@coin_bp.route("/stats", methods=["GET"])
@require_admin_auth
def get_coin_stats():
    """Get coin statistics"""
    try:
        today = datetime.utcnow().date().isoformat()

        # Purchases today
        purchases_today = (
            supabase.table("coin_transactions")
            .select("id", count="exact")
            .eq("status", "completed")
            .execute()
        )
        total_purchases_today = purchases_today.count or 0

        # Revenue today
        revenue_today = (
            supabase.table("coin_transactions")
            .select("amount_paid")
            .eq("status", "completed")
            .execute()
        )
        total_revenue_today = sum(
            r.get("amount_paid", 0) for r in revenue_today.data or []
        )

        # Most popular package
        popular_result = (
            supabase.table("coin_transactions")
            .select("package_id")
            .eq("status", "completed")
            .execute()
        )
        package_counts = {}
        for r in popular_result.data or []:
            pid = r.get("package_id")
            package_counts[pid] = package_counts.get(pid, 0) + 1

        most_popular_id = (
            max(package_counts, key=package_counts.get) if package_counts else None
        )
        most_popular = None
        if most_popular_id:
            pkg_result = (
                supabase.table("coin_packages")
                .select("name")
                .eq("id", most_popular_id)
                .execute()
            )
            if pkg_result.data:
                most_popular = pkg_result.data[0]["name"]

        # Total coins sold today
        coins_today = (
            supabase.table("coin_transactions")
            .select("coins")
            .eq("status", "completed")
            .execute()
        )
        total_coins_today = sum(r.get("coins", 0) for r in coins_today.data or [])

        return jsonify(
            {
                "success": True,
                "data": {
                    "purchases_today": total_purchases_today,
                    "revenue_today": total_revenue_today,
                    "most_popular_package": most_popular,
                    "coins_sold_today": total_coins_today,
                },
            }
        )

    except Exception as e:
        print(f"Error getting coin stats: {e}")
        return jsonify({"success": False, "error": str(e)}), 500
