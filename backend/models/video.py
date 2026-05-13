"""
ARS Nepal Admin Panel - Video Model
Video database model with metadata, stats, and status tracking
"""

from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    Text,
    BigInteger,
    Float,
    ForeignKey,
)
from sqlalchemy.orm import relationship
from config.database import Base
import datetime


class Video(Base):
    """Video model for ARS Nepal platform"""

    __tablename__ = "videos"

    # Primary key
    id = Column(Integer, primary_key=True, autoincrement=True)

    # User reference
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    # Video content
    video_url = Column(String(500), nullable=False)
    thumbnail_url = Column(String(500))
    duration = Column(Integer)  # seconds

    # Title and description
    title = Column(String(255), nullable=False)
    description = Column(Text)

    # Status
    status = Column(
        String(50), default="pending"
    )  # pending, approved, rejected, removed
    rejection_reason = Column(Text)
    is_trending = Column(Boolean, default=False)
    is_featured = Column(Boolean, default=False)
    is_reported = Column(Boolean, default=False)

    # Stats
    views_count = Column(BigInteger, default=0)
    likes_count = Column(BigInteger, default=0)
    comments_count = Column(BigInteger, default=0)
    shares_count = Column(BigInteger, default=0)
    saves_count = Column(BigInteger, default=0)
    report_count = Column(Integer, default=0)

    # Watch time
    total_watch_time = Column(BigInteger, default=0)  # seconds
    avg_watch_percentage = Column(Float, default=0.0)  # percentage

    # Content moderation
    is_flagged = Column(Boolean, default=False)
    flag_reason = Column(String(255))
    moderation_notes = Column(Text)
    moderated_by = Column(Integer)
    moderated_at = Column(DateTime)

    # Hashtags and sounds
    hashtags = Column(String(500))  # comma-separated
    sound_id = Column(Integer, ForeignKey("sounds.id"))
    original_sound_id = Column(Integer)

    # Location
    latitude = Column(Float)
    longitude = Column(Float)
    location = Column(String(255))

    # Visibility
    is_public = Column(Boolean, default=True)
    allow_comments = Column(Boolean, default=True)
    allow_duet = Column(Boolean, default=True)
    allow_stitch = Column(Boolean, default=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(
        DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow
    )
    approved_at = Column(DateTime)
    deleted_at = Column(DateTime, nullable=True)

    # Relationships
    user = relationship("User", back_populates="videos")
    reports = relationship(
        "Report",
        foreign_keys="Report.reported_video_id",
        back_populates="reported_video",
        lazy="dynamic",
    )
    comments = relationship("Comment", back_populates="video", lazy="dynamic")

    def to_dict(self, include_user=False, include_stats=True):
        """Convert to dictionary"""
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "video_url": self.video_url,
            "thumbnail_url": self.thumbnail_url,
            "duration": self.duration,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "is_trending": self.is_trending,
            "is_featured": self.is_featured,
            "is_reported": self.is_reported,
            "hashtags": self.hashtags,
            "location": self.location,
            "is_public": self.is_public,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

        if include_user and self.user:
            data["user"] = self.user.to_dict(include_stats=False)

        if include_stats:
            data.update(
                {
                    "views_count": self.views_count,
                    "likes_count": self.likes_count,
                    "comments_count": self.comments_count,
                    "shares_count": self.shares_count,
                    "saves_count": self.saves_count,
                    "report_count": self.report_count,
                    "total_watch_time": self.total_watch_time,
                    "avg_watch_percentage": self.avg_watch_percentage,
                }
            )

        return data

    def __repr__(self):
        return f"<Video {self.id}: {self.title}>"


# Sound model for video sounds
class Sound(Base):
    """Sound/Music model for videos"""

    __tablename__ = "sounds"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(255), nullable=False)
    artist = Column(String(255))
    audio_url = Column(String(500), nullable=False)
    duration = Column(Integer)  # seconds
    cover_url = Column(String(500))

    usage_count = Column(Integer, default=0)
    is_original = Column(Boolean, default=False)
    is_trending = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "artist": self.artist,
            "audio_url": self.audio_url,
            "duration": self.duration,
            "cover_url": self.cover_url,
            "usage_count": self.usage_count,
        }


# Comment model
class Comment(Base):
    """Comment model for videos"""

    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    video_id = Column(Integer, ForeignKey("videos.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    parent_id = Column(Integer, ForeignKey("comments.id"))  # for replies

    content = Column(Text, nullable=False)
    likes_count = Column(Integer, default=0)

    is_flagged = Column(Boolean, default=False)
    is_reported = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(
        DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow
    )
    deleted_at = Column(DateTime, nullable=True)

    video = relationship("Video", back_populates="comments")

    def to_dict(self):
        return {
            "id": self.id,
            "video_id": self.video_id,
            "user_id": self.user_id,
            "parent_id": self.parent_id,
            "content": self.content,
            "likes_count": self.likes_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


# Import relationships
from models.user import User
from models.report import Report
