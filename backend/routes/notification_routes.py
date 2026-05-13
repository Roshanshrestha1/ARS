"""
ARS Nepal Admin Panel - Notification Routes
Notification management endpoints for broadcasting and sending notifications
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from datetime import datetime, timedelta
import json

from models.notification import Notification
from models.user import User
from utils.formatters import format_response, format_error
from config.database import db_session

# Create blueprint
notification_bp = Blueprint("notifications", __name__)


@notification_bp.route("/send", methods=["POST"])
@jwt_required()
def send_notification():
    """Send notification to users"""
    try:
        claims = get_jwt()
        if claims.get("role") not in ["admin", "super_admin"]:
            return format_error("Admin access required"), 403

        data = request.get_json()

        # Validate required fields
        title = data.get("title", "").strip()
        message = data.get("message", "").strip()
        target_type = data.get("target_type", "all")  # all, specific, group

        if not title or not message:
            return format_error("Title and message are required"), 400

        if target_type not in ["all", "specific", "group"]:
            return format_error("Invalid target type"), 400

        admin_id = int(get_jwt_identity())

        # Handle scheduled notifications
        schedule = data.get("schedule", False)
        scheduled_at = None
        if schedule:
            scheduled_str = data.get("scheduled_at")
            if scheduled_str:
                try:
                    scheduled_at = datetime.fromisoformat(
                        scheduled_str.replace("Z", "+00:00")
                    )
                except:
                    return format_error("Invalid scheduled date format"), 400

        # Create notification
        notification = Notification(
            sender_id=admin_id,
            target_type=target_type,
            target_user_id=data.get("target_user_id"),
            target_group=data.get("target_group"),
            title=title,
            message=message,
            image_url=data.get("image_url"),
            action_url=data.get("action_url"),
            priority=data.get("priority", "normal"),
            scheduled_at=scheduled_at,
        )

        if scheduled_at:
            notification.status = "scheduled"
        else:
            notification.status = "sent"
            notification.sent_at = datetime.utcnow()

        db_session.add(notification)
        db_session.commit()

        # Calculate sent count for immediate notifications
        if not schedule:
            if target_type == "all":
                target_count = (
                    db_session.query(User).filter(User.is_banned == False).count()
                )
            elif target_type == "specific":
                target_count = 1 if notification.target_user_id else 0
            else:
                # Count by group
                if notification.target_group == "verified":
                    target_count = (
                        db_session.query(User).filter(User.is_verified == True).count()
                    )
                elif notification.target_group == "creators":
                    target_count = (
                        db_session.query(User).filter(User.role == "creator").count()
                    )
                else:
                    target_count = 0

            notification.sent_count = target_count
            db_session.commit()

        return format_response(
            {
                "message": "Notification sent successfully",
                "notification": notification.to_dict(),
            }
        ), 200

    except Exception as e:
        return format_error(f"Failed to send notification: {str(e)}"), 500


@notification_bp.route("", methods=["GET"])
@jwt_required()
def get_notifications():
    """Get all notifications with pagination"""
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)

        per_page = min(per_page, 100)

        query = db_session.query(Notification)
        query = query.order_by(Notification.created_at.desc())

        total = query.count()

        offset = (page - 1) * per_page
        notifications = query.offset(offset).limit(per_page).all()

        return format_response(
            {
                "notifications": [notif.to_dict() for notif in notifications],
                "total": total,
                "page": page,
                "per_page": per_page,
                "total_pages": (total + per_page - 1) // per_page,
            }
        ), 200

    except Exception as e:
        return format_error(f"Failed to get notifications: {str(e)}"), 500


@notification_bp.route("/<int:notification_id>", methods=["GET"])
@jwt_required()
def get_notification(notification_id):
    """Get notification by ID"""
    try:
        notification = db_session.query(Notification).get(notification_id)

        if not notification:
            return format_error("Notification not found"), 404

        return format_response(notification.to_dict()), 200

    except Exception as e:
        return format_error(f"Failed to get notification: {str(e)}"), 500


@notification_bp.route("/<int:notification_id>", methods=["DELETE"])
@jwt_required()
def delete_notification(notification_id):
    """Delete a notification"""
    try:
        claims = get_jwt()
        if claims.get("role") not in ["admin", "super_admin"]:
            return format_error("Admin access required"), 403

        notification = db_session.query(Notification).get(notification_id)

        if not notification:
            return format_error("Notification not found"), 404

        db_session.delete(notification)
        db_session.commit()

        return format_response({"message": "Notification deleted successfully"}), 200

    except Exception as e:
        return format_error(f"Failed to delete notification: {str(e)}"), 500


@notification_bp.route("/<int:notification_id>/resend", methods=["POST"])
@jwt_required()
def resend_notification(notification_id):
    """Resend a notification"""
    try:
        claims = get_jwt()
        if claims.get("role") not in ["admin", "super_admin"]:
            return format_error("Admin access required"), 403

        notification = db_session.query(Notification).get(notification_id)

        if not notification:
            return format_error("Notification not found"), 404

        # Reset and resend
        notification.status = "sent"
        notification.sent_at = datetime.utcnow()
        notification.sent_count = 0
        notification.failed_count = 0

        db_session.commit()

        return format_response(
            {
                "message": "Notification resent successfully",
                "notification": notification.to_dict(),
            }
        ), 200

    except Exception as e:
        return format_error(f"Failed to resend notification: {str(e)}"), 500


@notification_bp.route("/groups", methods=["GET"])
@jwt_required()
def get_notification_groups():
    """Get available notification target groups"""
    try:
        # Get counts for each group
        total_users = db_session.query(User).filter(User.is_banned == False).count()
        verified = (
            db_session.query(User)
            .filter(User.is_verified == True, User.is_banned == False)
            .count()
        )
        creators = (
            db_session.query(User)
            .filter(User.role == "creator", User.is_banned == False)
            .count()
        )
        admins = (
            db_session.query(User)
            .filter(User.role.in_(["admin", "super_admin"]))
            .count()
        )

        return format_response(
            {
                "groups": {
                    "all": total_users,
                    "verified": verified,
                    "creators": creators,
                    "admins": admins,
                }
            }
        ), 200

    except Exception as e:
        return format_error(f"Failed to get groups: {str(e)}"), 500
