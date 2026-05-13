"""
ARS Nepal Admin Panel - Analytics Routes
Analytics endpoints for dashboard and reporting data
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from datetime import datetime, timedelta
from sqlalchemy import func, and_, or_

from models.user import User
from models.video import Video
from models.report import Report
from models.analytics import Analytics, Demographics
from utils.formatters import format_response, format_error
from config.database import db_session

# Create blueprint
analytics_bp = Blueprint("analytics", __name__)


@analytics_bp.route("/dashboard", methods=["GET"])
@jwt_required()
def get_dashboard():
    """Get dashboard data with stats and charts"""
    try:
        claims = get_jwt()
        if claims.get("role") not in ["admin", "super_admin"]:
            return format_error("Admin access required"), 403

        # Get time period
        period = request.args.get("period", "daily")

        # User stats
        total_users = db_session.query(User).count()
        today = datetime.utcnow().date()

        new_today = db_session.query(User).filter(User.created_at >= today).count()

        active_today = db_session.query(User).filter(User.last_login >= today).count()

        # Video stats
        total_videos = db_session.query(Video).count()
        pending_reports = (
            db_session.query(Report).filter(Report.status == "pending").count()
        )

        # Chart data - last 7 days
        chart_data = get_chart_data(period)

        return format_response(
            {
                "stats": {
                    "total_users": total_users,
                    "new_today": new_today,
                    "active_today": active_today,
                    "total_videos": total_videos,
                    "pending_reports": pending_reports,
                },
                "chart_data": chart_data,
            }
        ), 200

    except Exception as e:
        return format_error(f"Failed to get dashboard: {str(e)}"), 500


@analytics_bp.route("", methods=["GET"])
@jwt_required()
def get_analytics():
    """Get analytics data with period filtering"""
    try:
        claims = get_jwt()
        if claims.get("role") not in ["admin", "super_admin"]:
            return format_error("Admin access required"), 403

        period = request.args.get("period", "daily")  # daily, weekly, monthly, yearly

        # Get date range
        if period == "daily":
            start_date = datetime.utcnow() - timedelta(days=7)
        elif period == "weekly":
            start_date = datetime.utcnow() - timedelta(weeks=4)
        elif period == "monthly":
            start_date = datetime.utcnow() - timedelta(days=90)
        else:
            start_date = datetime.utcnow() - timedelta(days=365)

        # Get analytics records
        records = (
            db_session.query(Analytics)
            .filter(Analytics.date >= start_date)
            .order_by(Analytics.date)
            .all()
        )

        # Aggregate data
        total_users = sum(r.total_users for r in records) if records else 0
        new_users = sum(r.new_users for r in records) if records else 0
        active_users = sum(r.active_users for r in records) if records else 0
        total_videos = sum(r.total_videos for r in records) if records else 0
        new_videos = sum(r.new_videos for r in records) if records else 0
        total_views = sum(r.total_views for r in records) if records else 0
        total_watch_time = sum(r.total_watch_time for r in records) if records else 0

        avg_watch_time = (
            total_watch_time / len(records) if records and total_views > 0 else 0
        )

        return format_response(
            {
                "period": period,
                "stats": {
                    "total_users": total_users,
                    "new_today": new_users,
                    "active_today": active_users,
                    "total_videos": total_videos,
                    "new_videos": new_videos,
                    "total_views": total_views,
                    "total_watch_time": total_watch_time,
                    "avg_watch_time": round(avg_watch_time, 2),
                },
                "chart_data": [r.to_dict() for r in records],
            }
        ), 200

    except Exception as e:
        return format_error(f"Failed to get analytics: {str(e)}"), 500


@analytics_bp.route("/growth", methods=["GET"])
@jwt_required()
def get_growth_data():
    """Get user growth chart data"""
    try:
        days = request.args.get("days", 7, type=int)
        days = min(days, 90)  # Max 90 days

        start_date = datetime.utcnow() - timedelta(days=days)

        # Get daily new users
        query = (
            db_session.query(
                func.date(User.created_at).label("date"),
                func.count(User.id).label("count"),
            )
            .filter(User.created_at >= start_date)
            .group_by(func.date(User.created_at))
            .order_by("date")
        )

        results = query.all()

        return format_response(
            {
                "labels": [r.date.isoformat() if r.date else None for r in results],
                "data": [r.count for r in results],
            }
        ), 200

    except Exception as e:
        return format_error(f"Failed to get growth data: {str(e)}"), 500


@analytics_bp.route("/video-uploads", methods=["GET"])
@jwt_required()
def get_video_uploads():
    """Get video uploads chart data"""
    try:
        days = request.args.get("days", 7, type=int)
        days = min(days, 90)

        start_date = datetime.utcnow() - timedelta(days=days)

        query = (
            db_session.query(
                func.date(Video.created_at).label("date"),
                func.count(Video.id).label("count"),
            )
            .filter(Video.created_at >= start_date)
            .group_by(func.date(Video.created_at))
            .order_by("date")
        )

        results = query.all()

        return format_response(
            {
                "labels": [r.date.isoformat() if r.date else None for r in results],
                "data": [r.count for r in results],
            }
        ), 200

    except Exception as e:
        return format_error(f"Failed to get video uploads: {str(e)}"), 500


@analytics_bp.route("/demographics", methods=["GET"])
@jwt_required()
def get_demographics():
    """Get user demographics data"""
    try:
        # Get latest demographics
        demographics = (
            db_session.query(Demographics).order_by(Demographics.date.desc()).first()
        )

        if not demographics:
            # Get users directly
            total = db_session.query(User).count()
            males = db_session.query(User).filter(User.gender == "male").count()
            females = db_session.query(User).filter(User.gender == "female").count()
            other = db_session.query(User).filter(User.gender == "other").count()

            return format_response(
                {
                    "age_groups": [0, 0, 0, 0, 0, 0],
                    "gender": {"male": males, "female": females, "other": other},
                    "countries": [],
                }
            ), 200

        return format_response(demographics.to_dict()), 200

    except Exception as e:
        return format_error(f"Failed to get demographics: {str(e)}"), 500


@analytics_bp.route("/top-videos", methods=["GET"])
@jwt_required()
def get_top_videos():
    """Get top videos by views"""
    try:
        limit = request.args.get("limit", 5, type=int)
        limit = min(limit, 20)

        videos = (
            db_session.query(Video)
            .filter(Video.status == "approved")
            .order_by(Video.views_count.desc())
            .limit(limit)
            .all()
        )

        return format_response(
            {
                "videos": [
                    video.to_dict(include_user=True, include_stats=True)
                    for video in videos
                ]
            }
        ), 200

    except Exception as e:
        return format_error(f"Failed to get top videos: {str(e)}"), 500


@analytics_bp.route("/top-creators", methods=["GET"])
@jwt_required()
def get_top_creators():
    """Get top creators by followers"""
    try:
        limit = request.args.get("limit", 5, type=int)
        limit = min(limit, 20)

        users = (
            db_session.query(User)
            .filter(User.role == "creator", User.is_banned == False)
            .order_by(User.followers_count.desc())
            .limit(limit)
            .all()
        )

        return format_response({"creators": [user.to_dict() for user in users]}), 200

    except Exception as e:
        return format_error(f"Failed to get top creators: {str(e)}"), 500


@analytics_bp.route("/export", methods=["GET"])
@jwt_required()
def export_analytics():
    """Export analytics as PDF/Excel"""
    try:
        format_type = request.args.get("format", "json")
        period = request.args.get("period", "daily")

        # In production, would generate actual PDF/Excel
        # For now, return data that can be exported

        start_date = datetime.utcnow() - timedelta(days=30)

        records = (
            db_session.query(Analytics)
            .filter(Analytics.date >= start_date)
            .order_by(Analytics.date)
            .all()
        )

        return format_response(
            {
                "format": format_type,
                "period": period,
                "data": [r.to_dict() for r in records],
            }
        ), 200

    except Exception as e:
        return format_error(f"Failed to export: {str(e)}"), 500


def get_chart_data(period):
    """Get chart data for dashboard"""
    if period == "daily":
        days = 7
    elif period == "weekly":
        days = 28
    elif period == "monthly":
        days = 90
    else:
        days = 365

    start_date = datetime.utcnow() - timedelta(days=days)

    # User growth
    user_query = (
        db_session.query(
            func.date(User.created_at).label("date"), func.count(User.id).label("count")
        )
        .filter(User.created_at >= start_date)
        .group_by(func.date(User.created_at))
        .order_by("date")
    )

    user_results = user_query.all()

    # Video uploads
    video_query = (
        db_session.query(
            func.date(Video.created_at).label("date"),
            func.count(Video.id).label("count"),
        )
        .filter(Video.created_at >= start_date)
        .group_by(func.date(Video.created_at))
        .order_by("date")
    )

    video_results = video_query.all()

    return {
        "user_growth": {
            "labels": [r.date.isoformat() if r.date else None for r in user_results],
            "data": [r.count for r in user_results],
        },
        "video_uploads": {
            "labels": [r.date.isoformat() if r.date else None for r in video_results],
            "data": [r.count for r in video_results],
        },
    }
