"""
Auth Helper - JWT authentication utilities for ARS Nepal
Provides standardized functions for getting current user from JWT tokens
"""

from flask_jwt_extended import get_jwt_identity
from config.database import supabase


def get_current_user_id():
    """
    Get current user ID from JWT token

    Returns:
        str: User ID from JWT 'sub' claim
    """
    return get_jwt_identity()


def get_current_user():
    """
    Get current user data from database using JWT token

    Returns:
        dict: User data from Supabase or None if not found
    """
    user_id = get_jwt_identity()
    if not user_id:
        return None

    result = supabase.table("users").select("*").eq("id", user_id).single().execute()
    return result.data if result.data else None


def require_user_ownership(resource_user_id):
    """
    Check if current user owns the resource

    Args:
        resource_user_id: User ID of the resource owner

    Returns:
        bool: True if current user owns the resource
    """
    current_user_id = get_jwt_identity()
    if not current_user_id:
        return False
    return str(current_user_id) == str(resource_user_id)


def get_user_by_id(user_id):
    """
    Get user by ID from database

    Args:
        user_id: User ID to look up

    Returns:
        dict: User data or None
    """
    result = supabase.table("users").select("*").eq("id", user_id).single().execute()
    return result.data if result.data else None


def update_user_avatar_urls(
    user_id, avatar_small_url, avatar_medium_url, avatar_large_url
):
    """
    Update user avatar URLs in database

    Args:
        user_id: User ID
        avatar_small_url: Small avatar URL
        avatar_medium_url: Medium avatar URL
        avatar_large_url: Large avatar URL
    """
    update_data = {
        "avatar_small_url": avatar_small_url,
        "avatar_medium_url": avatar_medium_url,
        "avatar_large_url": avatar_large_url,
        "profile_pic": avatar_medium_url,
        "updated_at": datetime.utcnow().isoformat(),
    }
    supabase.table("users").update(update_data).eq("id", user_id).execute()


def update_user_cover_photo(user_id, cover_url):
    """
    Update user cover photo URL in database

    Args:
        user_id: User ID
        cover_url: Cover photo URL
    """
    update_data = {
        "cover_photo": cover_url,
        "updated_at": datetime.utcnow().isoformat(),
    }
    supabase.table("users").update(update_data).eq("id", user_id).execute()


# Import datetime for update functions
from datetime import datetime
