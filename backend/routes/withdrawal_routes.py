"""
ARS Nepal Admin Panel - Withdrawal Routes
Withdrawal management endpoints
"""

from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta

from config.admin_auth import require_admin_auth
from config.database import supabase

# Create blueprint
withdrawal_bp = Blueprint("withdrawals", __name__)


@withdrawal_bp.route("", methods=["GET"])
@require_admin_auth
def get_withdrawals():
    """Get all withdrawals with pagination and filters"""
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)
        status = request.args.get("status", "all")
        method = request.args.get("method", "all")
        search = request.args.get("search", "").strip()

        per_page = min(per_page, 100)
        offset = (page - 1) * per_page

        # Build query
        query = supabase.table("withdrawals").select("*", count="exact")

        # Status filter
        if status == "pending":
            query = query.eq("status", "pending")
        elif status == "approved":
            query = query.eq("status", "approved")
        elif status == "rejected":
            query = query.eq("status", "rejected")
        elif status == "paid":
            query = query.eq("status", "paid")

        # Method filter
        if method != "all" and method != "":
            query = query.eq("payment_method", method)

        # Search filter
        if search:
            query = query.or_(
                f"user_id.ilike.%{search}%,transaction_id.ilike.%{search}%"
            )

        # Order and paginate
        query = query.order("created_at", desc=True).range(
            offset, offset + per_page - 1
        )

        result = query.execute()
        withdrawals = result.data or []
        total = result.count or 0

        # Get user details for each withdrawal
        user_ids = list(
            set([w.get("user_id") for w in withdrawals if w.get("user_id")])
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

        # Format withdrawals with user data
        formatted = []
        for w in withdrawals:
            user = users_data.get(w.get("user_id"), {})
            formatted.append(
                {
                    "id": w.get("id"),
                    "user_id": w.get("user_id"),
                    "username": user.get("username", "Unknown"),
                    "avatar_url": user.get("avatar_url"),
                    "amount": w.get("amount"),
                    "coins_spent": w.get("coins_spent"),
                    "payment_method": w.get("payment_method"),
                    "account_details": w.get("account_details"),
                    "transaction_id": w.get("transaction_id"),
                    "status": w.get("status"),
                    "created_at": w.get("created_at"),
                    "updated_at": w.get("updated_at"),
                }
            )

        return jsonify(
            {
                "success": True,
                "data": {
                    "withdrawals": formatted,
                    "total": total,
                    "page": page,
                    "per_page": per_page,
                },
            }
        )

    except Exception as e:
        print(f"Error getting withdrawals: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@withdrawal_bp.route("/<withdrawal_id>/approve", methods=["POST"])
@require_admin_auth
def approve_withdrawal(withdrawal_id):
    """Approve a withdrawal request"""
    try:
        result = (
            supabase.table("withdrawals")
            .update(
                {
                    "status": "approved",
                    "approved_by": request.admin_id,
                    "approved_at": datetime.utcnow().isoformat(),
                    "updated_at": datetime.utcnow().isoformat(),
                }
            )
            .eq("id", withdrawal_id)
            .execute()
        )

        if result.data:
            return jsonify(
                {"success": True, "message": "Withdrawal approved successfully"}
            )
        else:
            return jsonify({"success": False, "error": "Withdrawal not found"}), 404

    except Exception as e:
        print(f"Error approving withdrawal: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@withdrawal_bp.route("/<withdrawal_id>/reject", methods=["POST"])
@require_admin_auth
def reject_withdrawal(withdrawal_id):
    """Reject a withdrawal request"""
    try:
        data = request.get_json()
        reason = data.get("reason", "")

        result = (
            supabase.table("withdrawals")
            .update(
                {
                    "status": "rejected",
                    "rejected_by": request.admin_id,
                    "rejected_at": datetime.utcnow().isoformat(),
                    "reject_reason": reason,
                    "updated_at": datetime.utcnow().isoformat(),
                }
            )
            .eq("id", withdrawal_id)
            .execute()
        )

        if result.data:
            return jsonify({"success": True, "message": "Withdrawal rejected"})
        else:
            return jsonify({"success": False, "error": "Withdrawal not found"}), 404

    except Exception as e:
        print(f"Error rejecting withdrawal: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@withdrawal_bp.route("/<withdrawal_id>/mark-paid", methods=["POST"])
@require_admin_auth
def mark_as_paid(withdrawal_id):
    """Mark withdrawal as paid"""
    try:
        result = (
            supabase.table("withdrawals")
            .update(
                {
                    "status": "paid",
                    "paid_at": datetime.utcnow().isoformat(),
                    "updated_at": datetime.utcnow().isoformat(),
                }
            )
            .eq("id", withdrawal_id)
            .execute()
        )

        if result.data:
            return jsonify({"success": True, "message": "Withdrawal marked as paid"})
        else:
            return jsonify({"success": False, "error": "Withdrawal not found"}), 404

    except Exception as e:
        print(f"Error marking withdrawal as paid: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@withdrawal_bp.route("/stats", methods=["GET"])
@require_admin_auth
def get_withdrawal_stats():
    """Get withdrawal statistics"""
    try:
        today = datetime.utcnow().date().isoformat()

        # Total pending
        pending_result = (
            supabase.table("withdrawals")
            .select("id", count="exact")
            .eq("status", "pending")
            .execute()
        )
        total_pending = pending_result.count or 0

        # Pending amount
        pending_amount_result = (
            supabase.table("withdrawals")
            .select("amount")
            .eq("status", "pending")
            .execute()
        )
        total_pending_amount = sum(
            r.get("amount", 0) for r in pending_amount_result.data or []
        )

        # Approved today
        approved_today_result = (
            supabase.table("withdrawals")
            .select("id", count="exact")
            .eq("status", "approved")
            .execute()
        )
        approved_today = approved_today_result.count or 0

        # Amount paid today
        paid_today_result = (
            supabase.table("withdrawals")
            .select("amount")
            .eq("status", "paid")
            .execute()
        )
        amount_paid_today = sum(
            r.get("amount", 0) for r in paid_today_result.data or []
        )

        return jsonify(
            {
                "success": True,
                "data": {
                    "total_pending": total_pending,
                    "total_pending_amount": total_pending_amount,
                    "approved_today": approved_today,
                    "amount_paid_today": amount_paid_today,
                },
            }
        )

    except Exception as e:
        print(f"Error getting withdrawal stats: {e}")
        return jsonify({"success": False, "error": str(e)}), 500
