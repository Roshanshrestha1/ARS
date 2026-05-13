"""
ARS Nepal Admin Panel - Analytics Model
Analytics database model for tracking platform metrics and statistics
"""

from sqlalchemy import Column, Integer, String, DateTime, BigInteger, Float
from config.database import Base
import datetime


class Analytics(Base):
    """Analytics model for daily platform metrics"""

    __tablename__ = "analytics"

    # Primary key
    id = Column(Integer, primary_key=True, autoincrement=True)

    # Date
    date = Column(DateTime, nullable=False, unique=True, index=True)

    # User stats
    total_users = Column(BigInteger, default=0)
    new_users = Column(BigInteger, default=0)
    active_users = Column(BigInteger, default=0)
    returning_users = Column(BigInteger, default=0)

    # Video stats
    total_videos = Column(BigInteger, default=0)
    new_videos = Column(BigInteger, default=0)
    approved_videos = Column(BigInteger, default=0)
    rejected_videos = Column(BigInteger, default=0)

    # Engagement stats
    total_views = Column(BigInteger, default=0)
    total_likes = Column(BigInteger, default=0)
    total_comments = Column(BigInteger, default=0)
    total_shares = Column(BigInteger, default=0)

    # Watch time
    total_watch_time = Column(BigInteger, default=0)  # seconds
    avg_watch_time = Column(Float, default=0.0)  # seconds

    # Report stats
    total_reports = Column(Integer, default=0)
    resolved_reports = Column(Integer, default=0)
    pending_reports = Column(Integer, default=0)

    # Revenue (if applicable)
    total_revenue = Column(Float, default=0.0)

    # Timestamps
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(
        DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow
    )

    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": self.id,
            "date": self.date.isoformat() if self.date else None,
            "total_users": self.total_users,
            "new_users": self.new_users,
            "active_users": self.active_users,
            "returning_users": self.returning_users,
            "total_videos": self.total_videos,
            "new_videos": self.new_videos,
            "approved_videos": self.approved_videos,
            "rejected_videos": self.rejected_videos,
            "total_views": self.total_views,
            "total_likes": self.total_likes,
            "total_comments": self.total_comments,
            "total_shares": self.total_shares,
            "total_watch_time": self.total_watch_time,
            "avg_watch_time": self.avg_watch_time,
            "total_reports": self.total_reports,
            "resolved_reports": self.resolved_reports,
            "pending_reports": self.pending_reports,
            "total_revenue": self.total_revenue,
        }

    def __repr__(self):
        return f"<Analytics {self.date}>"


# User Analytics - user-specific analytics
class UserAnalytics(Base):
    """User-specific analytics"""

    __tablename__ = "user_analytics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False, index=True)
    date = Column(DateTime, nullable=False, index=True)

    # Stats for this user
    videos_count = Column(Integer, default=0)
    total_views = Column(BigInteger, default=0)
    total_likes = Column(BigInteger, default=0)
    total_comments = Column(BigInteger, default=0)
    followers_count = Column(Integer, default=0)
    following_count = Column(Integer, default=0)

    total_watch_time = Column(BigInteger, default=0)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "date": self.date.isoformat() if self.date else None,
            "videos_count": self.videos_count,
            "total_views": self.total_views,
            "total_likes": self.total_likes,
            "total_comments": self.total_comments,
            "followers_count": self.followers_count,
            "following_count": self.following_count,
        }


# Video Analytics - video-specific analytics
class VideoAnalytics(Base):
    """Video-specific analytics"""

    __tablename__ = "video_analytics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    video_id = Column(Integer, nullable=False, index=True)
    date = Column(DateTime, nullable=False, index=True)

    views_count = Column(BigInteger, default=0)
    likes_count = Column(BigInteger, default=0)
    comments_count = Column(BigInteger, default=0)
    shares_count = Column(BigInteger, default=0)
    saves_count = Column(BigInteger, default=0)

    watch_time = Column(BigInteger, default=0)
    avg_watch_percentage = Column(Float, default=0.0)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "video_id": self.video_id,
            "date": self.date.isoformat() if self.date else None,
            "views_count": self.views_count,
            "likes_count": self.likes_count,
            "comments_count": self.comments_count,
            "shares_count": self.shares_count,
            "saves_count": self.saves_count,
            "watch_time": self.watch_time,
            "avg_watch_percentage": self.avg_watch_percentage,
        }


# Demographics - user demographics data
class Demographics(Base):
    """User demographics data"""

    __tablename__ = "demographics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(DateTime, nullable=False, index=True)

    # Age distribution
    age_13_17 = Column(Integer, default=0)
    age_18_24 = Column(Integer, default=0)
    age_25_34 = Column(Integer, default=0)
    age_35_44 = Column(Integer, default=0)
    age_45_54 = Column(Integer, default=0)
    age_55_plus = Column(Integer, default=0)

    # Gender distribution
    male_count = Column(Integer, default=0)
    female_count = Column(Integer, default=0)
    other_count = Column(Integer, default=0)
    unknown_count = Column(Integer, default=0)

    # Country distribution (stored as JSON string)
    countries = Column(String(2000))  # JSON

    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "date": self.date.isoformat() if self.date else None,
            "age_groups": {
                "13_17": self.age_13_17,
                "18_24": self.age_18_24,
                "25_34": self.age_25_34,
                "35_44": self.age_35_44,
                "45_54": self.age_45_54,
                "55_plus": self.age_55_plus,
            },
            "gender": {
                "male": self.male_count,
                "female": self.female_count,
                "other": self.other_count,
                "unknown": self.unknown_count,
            },
        }
