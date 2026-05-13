"""
ARS Nepal Admin Panel - Notification Model
Notification database model for admin broadcasts and user notifications
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from config.database import Base
import datetime


class Notification(Base):
    """Notification model for admin broadcasts"""

    __tablename__ = "notifications"

    # Primary key
    id = Column(Integer, primary_key=True, autoincrement=True)

    # Sender (admin)
    sender_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Target
    target_type = Column(String(50), nullable=False)  # all, specific, group
    target_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    target_group = Column(String(100))  # e.g., verified_users, creators

    # Content
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    image_url = Column(String(500))
    action_url = Column(String(500))

    # Status
    status = Column(
        String(50), default="pending"
    )  # pending, sent, scheduled, failed, cancelled

    # Delivery tracking
    sent_count = Column(Integer, default=0)
    opened_count = Column(Integer, default=0)
    failed_count = Column(Integer, default=0)

    # Schedule
    scheduled_at = Column(DateTime)
    sent_at = Column(DateTime)

    # Metadata
    priority = Column(String(20), default="normal")  # low, normal, high, urgent
    notification_type = Column(
        String(50), default="broadcast"
    )  # broadcast, alert, reminder

    # Timestamps
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(
        DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow
    )

    # Relationships
    sender = relationship("User", foreign_keys=[sender_id])
    target_user = relationship("User", foreign_keys=[target_user_id])

    def to_dict(self, include_stats=True):
        """Convert to dictionary"""
        data = {
            "id": self.id,
            "sender_id": self.sender_id,
            "target_type": self.target_type,
            "target_user_id": self.target_user_id,
            "target_group": self.target_group,
            "title": self.title,
            "message": self.message,
            "image_url": self.image_url,
            "status": self.status,
            "priority": self.priority,
            "notification_type": self.notification_type,
            "scheduled_at": self.scheduled_at.isoformat()
            if self.scheduled_at
            else None,
            "sent_at": self.sent_at.isoformat() if self.sent_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

        if include_stats:
            data.update(
                {
                    "sent_count": self.sent_count,
                    "opened_count": self.opened_count,
                    "failed_count": self.failed_count,
                    "open_rate": round((self.opened_count / self.sent_count * 100), 2)
                    if self.sent_count > 0
                    else 0,
                }
            )

        return data

    def calculate_open_rate(self):
        """Calculate open rate percentage"""
        if self.sent_count > 0:
            return round((self.opened_count / self.sent_count * 100), 2)
        return 0

    def __repr__(self):
        return f"<Notification {self.id}: {self.title}>"


# User Notification - individual user notifications
class UserNotification(Base):
    """User-specific notification"""

    __tablename__ = "user_notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    notification_id = Column(Integer, ForeignKey("notifications.id"), nullable=False)

    is_read = Column(Boolean, default=False)
    read_at = Column(DateTime)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "notification_id": self.notification_id,
            "is_read": self.is_read,
            "read_at": self.read_at.isoformat() if self.read_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


# Import related models
from models.user import User
