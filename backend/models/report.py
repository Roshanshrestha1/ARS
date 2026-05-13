"""
ARS Nepal Admin Panel - Report Model
Report database model for content and user moderation
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from config.database import Base
import datetime


class Report(Base):
    """Report model for content and user moderation"""

    __tablename__ = "reports"

    # Primary key
    id = Column(Integer, primary_key=True, autoincrement=True)

    # Report type
    report_type = Column(String(50), nullable=False)  # video, user, comment

    # Reporter
    reporter_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    # Reported content/user
    reported_video_id = Column(Integer, ForeignKey("videos.id"), nullable=True)
    reported_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    reported_comment_id = Column(Integer, ForeignKey("comments.id"), nullable=True)

    # Report details
    reason = Column(
        String(100), nullable=False
    )  # spam, inappropriate, harassment, etc.
    description = Column(Text)

    # Status
    status = Column(
        String(50), default="pending"
    )  # pending, reviewing, resolved, dismissed
    resolution = Column(
        String(50)
    )  # content_removed, user_banned, warning_issued, dismissed
    resolution_notes = Column(Text)

    # Moderation
    assigned_moderator_id = Column(Integer, ForeignKey("users.id"))
    resolved_by = Column(Integer, ForeignKey("users.id"))
    resolved_at = Column(DateTime)

    # Timestamps
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(
        DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow
    )

    # Relationships
    reporter = relationship("User", foreign_keys=[reporter_id])
    reported_video = relationship("Video", foreign_keys=[reported_video_id])
    reported_user = relationship("User", foreign_keys=[reported_user_id])
    assigned_moderator = relationship("User", foreign_keys=[assigned_moderator_id])
    resolver = relationship("User", foreign_keys=[resolved_by])

    def to_dict(self, include_details=True):
        """Convert to dictionary"""
        data = {
            "id": self.id,
            "report_type": self.report_type,
            "reporter_id": self.reporter_id,
            "reason": self.reason,
            "status": self.status,
            "resolution": self.resolution,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
        }

        if include_details:
            data.update(
                {
                    "description": self.description,
                    "resolution_notes": self.resolution_notes,
                    "reported_video_id": self.reported_video_id,
                    "reported_user_id": self.reported_user_id,
                    "reported_comment_id": self.reported_comment_id,
                    "assigned_moderator_id": self.assigned_moderator_id,
                    "resolved_by": self.resolved_by,
                }
            )

        return data

    def __repr__(self):
        return f"<Report {self.id}: {self.report_type} - {self.reason}>"


# Import related models
from models.user import User
from models.video import Video
