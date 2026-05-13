"""
ARS Nepal Admin Panel - Supabase Database Configuration
"""

import os
from supabase import create_client, Client
from datetime import datetime

# SQLAlchemy Base (for models that still use SQLAlchemy)
from sqlalchemy.orm import declarative_base

Base = declarative_base()


# Dummy db_session for models that expect it
class DummySession:
    pass


db_session = DummySession()


def get_required_env(var_name, default=None):
    """
    Get environment variable, raising an error if missing in production.
    In development, returns default if provided.
    """
    value = os.environ.get(var_name)
    
    if value is not None:
        return value
    
    # In production, require all sensitive variables
    if os.environ.get("FLASK_ENV") == "production" and default is None:
        raise ValueError(f"Required environment variable {var_name} is not set")
    
    return default


# Supabase Configuration - from environment variables
SUPABASE_URL = get_required_env("SUPABASE_URL")
SUPABASE_KEY = get_required_env("SUPABASE_KEY")
SUPABASE_SERVICE_KEY = get_required_env("SUPABASE_SERVICE_KEY")

# Initialize Supabase clients - use service key for admin operations
try:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    supabase_service: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)
    print(f"✓ Supabase connected successfully to {SUPABASE_URL}")
except Exception as e:
    print(f"⚠️  Supabase connection failed: {e}")
    # Create dummy clients for development if credentials are missing
    if os.environ.get("FLASK_ENV") == "development":
        supabase = None
        supabase_service = None
        print("⚠️  Using dummy Supabase clients for development")
    else:
        raise


def init_db(app=None):
    """Initialize database tables in Supabase"""
    if supabase is None:
        print("⚠️  Supabase not initialized - using dummy database")
        return None
    print("✓ Supabase connected successfully")
    return supabase


class User:
    """User model for Supabase"""

    def __init__(
        self,
        id=None,
        email=None,
        username=None,
        display_name=None,
        role="user",
        is_verified=False,
        is_banned=False,
        ban_reason=None,
        followers_count=0,
        videos_count=0,
        country=None,
        avatar_url=None,
        bio=None,
        created_at=None,
        last_login=None,
        login_count=0,
    ):
        self.id = id
        self.email = email
        self.username = username
        self.display_name = display_name
        self.role = role
        self.is_verified = is_verified
        self.is_banned = is_banned
        self.ban_reason = ban_reason
        self.followers_count = followers_count
        self.videos_count = videos_count
        self.country = country
        self.avatar_url = avatar_url
        self.bio = bio
        self.created_at = created_at
        self.last_login = last_login
        self.login_count = login_count

    @staticmethod
    def from_dict(data):
        """Create User from dictionary"""
        return User(
            id=data.get("id"),
            email=data.get("email"),
            username=data.get("username"),
            display_name=data.get("display_name"),
            role=data.get("role", "user"),
            is_verified=data.get("is_verified", False),
            is_banned=data.get("is_banned", False),
            ban_reason=data.get("ban_reason"),
            followers_count=data.get("followers_count", 0),
            videos_count=data.get("videos_count", 0),
            country=data.get("country"),
            avatar_url=data.get("avatar_url"),
            bio=data.get("bio"),
            created_at=data.get("created_at"),
            last_login=data.get("last_login"),
            login_count=data.get("login_count", 0),
        )

    def to_dict(self):
        """Convert User to dictionary"""
        return {
            "id": self.id,
            "email": self.email,
            "username": self.username,
            "display_name": self.display_name,
            "role": self.role,
            "is_verified": self.is_verified,
            "is_banned": self.is_banned,
            "ban_reason": self.ban_reason,
            "followers_count": self.followers_count,
            "videos_count": self.videos_count,
            "country": self.country,
            "avatar_url": self.avatar_url,
            "bio": self.bio,
            "created_at": self.created_at,
            "last_login": self.last_login,
            "login_count": self.login_count,
        }


class Video:
    """Video model for Supabase"""

    def __init__(
        self,
        id=None,
        user_id=None,
        video_url=None,
        thumbnail_url=None,
        duration=None,
        title=None,
        description=None,
        status="pending",
        views_count=0,
        likes_count=0,
        comments_count=0,
        shares_count=0,
        created_at=None,
        updated_at=None,
    ):
        self.id = id
        self.user_id = user_id
        self.video_url = video_url
        self.thumbnail_url = thumbnail_url
        self.duration = duration
        self.title = title
        self.description = description
        self.status = status
        self.views_count = views_count
        self.likes_count = likes_count
        self.comments_count = comments_count
        self.shares_count = shares_count
        self.created_at = created_at
        self.updated_at = updated_at

    @staticmethod
    def from_dict(data):
        """Create Video from dictionary"""
        return Video(
            id=data.get("id"),
            user_id=data.get("user_id"),
            video_url=data.get("video_url"),
            thumbnail_url=data.get("thumbnail_url"),
            duration=data.get("duration"),
            title=data.get("title"),
            description=data.get("description"),
            status=data.get("status", "pending"),
            views_count=data.get("views_count", 0),
            likes_count=data.get("likes_count", 0),
            comments_count=data.get("comments_count", 0),
            shares_count=data.get("shares_count", 0),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
        )

    def to_dict(self):
        """Convert Video to dictionary"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "video_url": self.video_url,
            "thumbnail_url": self.thumbnail_url,
            "duration": self.duration,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "views_count": self.views_count,
            "likes_count": self.likes_count,
            "comments_count": self.comments_count,
            "shares_count": self.shares_count,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


# Helper functions for database operations
def get_user_by_id(user_id):
    """Get user by ID from Supabase"""
    if supabase is None:
        return None
    try:
        response = supabase.table("users").select("*").eq("id", user_id).execute()
        if response.data and len(response.data) > 0:
            return User.from_dict(response.data[0])
        return None
    except Exception as e:
        print(f"Error getting user by ID: {e}")
        return None


def get_user_by_email(email):
    """Get user by email from Supabase"""
    if supabase is None:
        return None
    try:
        response = supabase.table("users").select("*").eq("email", email).execute()
        if response.data and len(response.data) > 0:
            return User.from_dict(response.data[0])
        return None
    except Exception as e:
        print(f"Error getting user by email: {e}")
        return None


def create_user(user_data):
    """Create new user in Supabase"""
    if supabase is None:
        return None
    try:
        response = supabase.table("users").insert(user_data).execute()
        if response.data and len(response.data) > 0:
            return User.from_dict(response.data[0])
        return None
    except Exception as e:
        print(f"Error creating user: {e}")
        return None


def update_user(user_id, updates):
    """Update user in Supabase"""
    if supabase is None:
        return None
    try:
        response = supabase.table("users").update(updates).eq("id", user_id).execute()
        if response.data and len(response.data) > 0:
            return User.from_dict(response.data[0])
        return None
    except Exception as e:
        print(f"Error updating user: {e}")
        return None
