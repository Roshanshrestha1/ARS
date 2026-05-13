"""
ARS Nepal Admin Panel - User Model
User database model with roles, authentication, and profile data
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
)
from sqlalchemy.orm import relationship
from config.database import Base
import bcrypt
import datetime


class User(Base):
    """User model for ARS Nepal platform"""

    __tablename__ = "users"

    # Primary key
    id = Column(Integer, primary_key=True, autoincrement=True)

    # Authentication fields
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    username = Column(String(100), unique=True, nullable=False, index=True)

    # Profile fields
    display_name = Column(String(255))
    bio = Column(Text)
    avatar_url = Column(String(500))
    cover_url = Column(String(500))
    phone = Column(String(20))
    date_of_birth = Column(DateTime)
    gender = Column(String(20))  # male, female, other

    # Role and status
    role = Column(String(50), default="user")  # user, creator, admin, super_admin
    is_verified = Column(Boolean, default=False)
    is_banned = Column(Boolean, default=False)
    ban_reason = Column(Text)
    banned_at = Column(DateTime)
    banned_by = Column(Integer)

    # Social stats
    followers_count = Column(BigInteger, default=0)
    following_count = Column(BigInteger, default=0)
    videos_count = Column(Integer, default=0)
    likes_count = Column(BigInteger, default=0)

    # Location
    country = Column(String(100))
    province = Column(String(100))
    city = Column(String(100))

    # Device info
    device_id = Column(String(255))
    device_type = Column(String(50))  # android, ios, web

    # Analytics
    last_login = Column(DateTime)
    login_count = Column(Integer, default=0)
    total_watch_time = Column(BigInteger, default=0)  # seconds

    # Verification
    is_email_verified = Column(Boolean, default=False)
    is_phone_verified = Column(Boolean, default=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(
        DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow
    )
    deleted_at = Column(DateTime, nullable=True)

    # Relationships
    videos = relationship("Video", back_populates="user", lazy="dynamic")
    reports = relationship(
        "Report",
        foreign_keys="Report.reported_user_id",
        back_populates="reported_user",
        lazy="dynamic",
    )
    notifications = relationship("Notification", back_populates="user", lazy="dynamic")

    def set_password(self, password):
        """Hash and set password"""
        salt = bcrypt.gensalt()
        self.password_hash = bcrypt.hashpw(password.encode("utf-8"), salt).decode(
            "utf-8"
        )

    def check_password(self, password):
        """Verify password"""
        return bcrypt.checkpw(
            password.encode("utf-8"), self.password_hash.encode("utf-8")
        )

    def is_admin(self):
        """Check if user is admin"""
        return self.role in ["admin", "super_admin"]

    def is_super_admin(self):
        """Check if user is super admin"""
        return self.role == "super_admin"

    def to_dict(self, include_stats=True):
        """Convert to dictionary"""
        data = {
            "id": self.id,
            "email": self.email,
            "username": self.username,
            "display_name": self.display_name,
            "bio": self.bio,
            "avatar_url": self.avatar_url,
            "cover_url": self.cover_url,
            "role": self.role,
            "is_verified": self.is_verified,
            "is_banned": self.is_banned,
            "country": self.country,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

        if include_stats:
            data.update(
                {
                    "followers_count": self.followers_count,
                    "following_count": self.following_count,
                    "videos_count": self.videos_count,
                    "likes_count": self.likes_count,
                    "last_login": self.last_login.isoformat()
                    if self.last_login
                    else None,
                    "login_count": self.login_count,
                }
            )

        return data

    def __repr__(self):
        return f"<User {self.username}>"


# Import relationships after定义
from models.video import Video
from models.report import Report
from models.notification import Notification
