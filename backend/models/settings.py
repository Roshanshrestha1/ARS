"""
ARS Nepal Admin Panel - Settings Model
Settings database model for platform configuration and feature toggles
"""

from sqlalchemy import Column, Integer, String, Boolean, Text, DateTime
from config.database import Base
import datetime


class Settings(Base):
    """Settings model for platform configuration"""

    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String(100), unique=True, nullable=False, index=True)
    value = Column(Text)
    value_type = Column(String(20), default="string")
    category = Column(String(50))
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(
        DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow
    )
    updated_by = Column(Integer)

    def to_dict(self):
        return {
            "id": self.id,
            "key": self.key,
            "value": self.value,
            "value_type": self.value_type,
            "category": self.category,
            "description": self.description,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def get_typed_value(self):
        if self.value_type == "boolean":
            return self.value.lower() in ("true", "1", "yes")
        elif self.value_type == "integer":
            return int(self.value)
        elif self.value_type == "float":
            return float(self.value)
        return self.value

    def __repr__(self):
        return f"<Settings {self.key}>"


# Banned Words model
class BannedWord(Base):
    """Banned words for content moderation"""

    __tablename__ = "banned_words"

    id = Column(Integer, primary_key=True, autoincrement=True)
    word = Column(String(255), unique=True, nullable=False, index=True)
    category = Column(String(50))
    severity = Column(String(20))
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    created_by = Column(Integer)

    def to_dict(self):
        return {
            "id": self.id,
            "word": self.word,
            "category": self.category,
            "severity": self.severity,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self):
        return f"<BannedWord {self.word}>"


# Default settings
DEFAULT_SETTINGS = {
    "registration_open": {
        "value": "true",
        "value_type": "boolean",
        "category": "features",
        "description": "Allow new user registration",
    },
    "video_upload": {
        "value": "true",
        "value_type": "boolean",
        "category": "features",
        "description": "Allow video uploads",
    },
    "comments_enabled": {
        "value": "true",
        "value_type": "boolean",
        "category": "features",
        "description": "Enable comments on videos",
    },
    "live_stream_enabled": {
        "value": "false",
        "value_type": "boolean",
        "category": "features",
        "description": "Enable live streaming",
    },
    "auto_approval": {
        "value": "false",
        "value_type": "boolean",
        "category": "features",
        "description": "Auto-approve videos",
    },
    "email_verification": {
        "value": "true",
        "value_type": "boolean",
        "category": "features",
        "description": "Require email verification",
    },
    "maintenance_mode": {
        "value": "false",
        "value_type": "boolean",
        "category": "features",
        "description": "Enable maintenance mode",
    },
    "max_video_length": {
        "value": "180",
        "value_type": "integer",
        "category": "video",
        "description": "Maximum video length in seconds",
    },
    "max_file_size": {
        "value": "100",
        "value_type": "integer",
        "category": "video",
        "description": "Maximum file size in MB",
    },
    "min_user_age": {
        "value": "13",
        "value_type": "integer",
        "category": "video",
        "description": "Minimum user age",
    },
    "site_name": {
        "value": "ARS Nepal",
        "value_type": "string",
        "category": "general",
        "description": "Site name",
    },
    "support_email": {
        "value": "support@arsnepal.com",
        "value_type": "string",
        "category": "general",
        "description": "Support email",
    },
}
