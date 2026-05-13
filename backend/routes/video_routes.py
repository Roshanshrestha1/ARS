"""
ARS Nepal Admin Panel - Video Routes
Video management endpoints for listing, approving, rejecting, and trending videos
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from datetime import datetime
from sqlalchemy import or_, and_

from models.video import Video
from models.user import User
from utils.formatters import format_response, format_error
from config.database import db_session

# Create blueprint
video_bp = Blueprint("videos", __name__)


@video_bp.route("", methods=["GET"])
@jwt_required()
def get_videos():
    """Get all videos with pagination and filters"""
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)
        search = request.args.get("search", "").strip()
        status = request.args.get(
            "status", "all"
        )  # all, pending, approved, rejected, trending
        sort_by = request.args.get("sort_by", "created_at")
        order = request.args.get("order", "desc")

        per_page = min(per_page, 100)

        query = db_session.query(Video)

        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                or_(
                    Video.title.ilike(search_pattern),
                    Video.description.ilike(search_pattern),
                )
            )

        if status == "pending":
            query = query.filter(Video.status == "pending")
        elif status == "approved":
            query = query.filter(Video.status == "approved")
        elif status == "rejected":
            query = query.filter(Video.status == "rejected")
        elif status == "trending":
            query = query.filter(Video.is_trending == True)
        elif status == "reported":
            query = query.filter(Video.is_reported == True)

        if sort_by == "views":
            query = query.order_by(
                Video.views_count.asc() if order == "asc" else Video.views_count.desc()
            )
        elif sort_by == "likes":
            query = query.order_by(
                Video.likes_count.asc() if order == "asc" else Video.likes_count.desc()
            )
        elif sort_by == "title":
            query = query.order_by(
                Video.title.asc() if order == "asc" else Video.title.desc()
            )
        else:
            query = query.order_by(
                Video.created_at.asc() if order == "asc" else Video.created_at.desc()
            )

        total = query.count()

        offset = (page - 1) * per_page
        videos = query.offset(offset).limit(per_page).all()

        return format_response(
            {
                "videos": [video.to_dict(include_user=True) for video in videos],
                "total": total,
                "page": page,
                "per_page": per_page,
                "total_pages": (total + per_page - 1) // per_page,
            }
        ), 200

    except Exception as e:
        return format_error(f"Failed to get videos: {str(e)}"), 500


@video_bp.route("/<int:video_id>", methods=["GET"])
@jwt_required()
def get_video(video_id):
    """Get video by ID"""
    try:
        video = db_session.query(Video).get(video_id)

        if not video:
            return format_error("Video not found"), 404

        return format_response(
            video.to_dict(include_user=True, include_stats=True)
        ), 200

    except Exception as e:
        return format_error(f"Failed to get video: {str(e)}"), 500


@video_bp.route("/<int:video_id>/status", methods=["PUT"])
@jwt_required()
def update_video_status(video_id):
    """Update video status (approve/reject)"""
    try:
        claims = get_jwt()
        if claims.get("role") not in ["admin", "super_admin"]:
            return format_error("Admin access required"), 403

        video = db_session.query(Video).get(video_id)

        if not video:
            return format_error("Video not found"), 404

        data = request.get_json()
        new_status = data.get("status")
        reason = data.get("reason", "")

        if new_status not in ["pending", "approved", "rejected"]:
            return format_error("Invalid status"), 400

        video.status = new_status
        video.rejection_reason = reason if new_status == "rejected" else None
        video.moderated_by = int(get_jwt_identity())
        video.moderated_at = datetime.utcnow()

        if new_status == "approved":
            video.approved_at = datetime.utcnow()

        db_session.commit()

        return format_response(
            {"message": f"Video {new_status} successfully", "video": video.to_dict()}
        ), 200

    except Exception as e:
        return format_error(f"Failed to update status: {str(e)}"), 500


@video_bp.route("/<int:video_id>/trending", methods=["POST"])
@jwt_required()
def set_trending(video_id):
    """Set video as trending"""
    try:
        claims = get_jwt()
        if claims.get("role") not in ["admin", "super_admin"]:
            return format_error("Admin access required"), 403

        video = db_session.query(Video).get(video_id)

        if not video:
            return format_error("Video not found"), 404

        video.is_trending = True

        db_session.commit()

        return format_response(
            {"message": "Video set as trending", "video": video.to_dict()}
        ), 200

    except Exception as e:
        return format_error(f"Failed to set trending: {str(e)}"), 500


@video_bp.route("/<int:video_id>/trending", methods=["DELETE"])
@jwt_required()
def remove_trending(video_id):
    """Remove video from trending"""
    try:
        claims = get_jwt()
        if claims.get("role") not in ["admin", "super_admin"]:
            return format_error("Admin access required"), 403

        video = db_session.query(Video).get(video_id)

        if not video:
            return format_error("Video not found"), 404

        video.is_trending = False

        db_session.commit()

        return format_response(
            {"message": "Video removed from trending", "video": video.to_dict()}
        ), 200

    except Exception as e:
        return format_error(f"Failed to remove trending: {str(e)}"), 500


@video_bp.route("/<int:video_id>/featured", methods=["POST"])
@jwt_required()
def set_featured(video_id):
    """Set video as featured"""
    try:
        claims = get_jwt()
        if claims.get("role") not in ["admin", "super_admin"]:
            return format_error("Admin access required"), 403

        video = db_session.query(Video).get(video_id)

        if not video:
            return format_error("Video not found"), 404

        video.is_featured = True

        db_session.commit()

        return format_response(
            {"message": "Video set as featured", "video": video.to_dict()}
        ), 200

    except Exception as e:
        return format_error(f"Failed to set featured: {str(e)}"), 500


@video_bp.route("/<int:video_id>/featured", methods=["DELETE"])
@jwt_required()
def remove_featured(video_id):
    """Remove video from featured"""
    try:
        claims = get_jwt()
        if claims.get("role") not in ["admin", "super_admin"]:
            return format_error("Admin access required"), 403

        video = db_session.query(Video).get(video_id)

        if not video:
            return format_error("Video not found"), 404

        video.is_featured = False

        db_session.commit()

        return format_response(
            {"message": "Video removed from featured", "video": video.to_dict()}
        ), 200

    except Exception as e:
        return format_error(f"Failed to remove featured: {str(e)}"), 500


@video_bp.route("/<int:video_id>", methods=["DELETE"])
@jwt_required()
def delete_video(video_id):
    """Delete a video"""
    try:
        claims = get_jwt()
        if claims.get("role") not in ["admin", "super_admin"]:
            return format_error("Admin access required"), 403

        video = db_session.query(Video).get(video_id)

        if not video:
            return format_error("Video not found"), 404

        video.deleted_at = datetime.utcnow()

        db_session.commit()

        return format_response({"message": "Video deleted successfully"}), 200

    except Exception as e:
        return format_error(f"Failed to delete video: {str(e)}"), 500


@video_bp.route("/stats", methods=["GET"])
@jwt_required()
def get_video_stats():
    """Get video statistics"""
    try:
        total = db_session.query(Video).count()
        pending = db_session.query(Video).filter(Video.status == "pending").count()
        approved = db_session.query(Video).filter(Video.status == "approved").count()
        rejected = db_session.query(Video).filter(Video.status == "rejected").count()
        trending = db_session.query(Video).filter(Video.is_trending == True).count()
        reported = db_session.query(Video).filter(Video.is_reported == True).count()

        return format_response(
            {
                "total": total,
                "pending": pending,
                "approved": approved,
                "rejected": rejected,
                "trending": trending,
                "reported": reported,
            }
        ), 200

    except Exception as e:
        return format_error(f"Failed to get stats: {str(e)}"), 500
