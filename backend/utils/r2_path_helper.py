"""
R2 Path Helper - Path generation utilities for R2 storage
Handles UUID sharding and path construction for ARS Nepal app
"""

import os


class R2PathHelper:
    """
    Helper class for generating R2 storage paths
    Uses UUID sharding: users/XX/XX/user_uuid/
    """

    @staticmethod
    def shard_user_uuid(user_uuid):
        """
        Split UUID into shards for efficient storage

        Args:
            user_uuid: User UUID string (e.g., '235f8a9b-1234-5678-9abc-def012345678')

        Returns:
            tuple: (shard1, shard2) - e.g., ('23', '5f')
        """
        # Remove dashes from UUID
        clean = user_uuid.replace("-", "")
        # First 2 chars -> shard1
        shard1 = clean[0:2]
        # Next 2 chars -> shard2
        shard2 = clean[2:4]
        return shard1, shard2

    @staticmethod
    def user_base_path(user_uuid):
        """
        Get base path for user files

        Args:
            user_uuid: User UUID string

        Returns:
            str: Base path (e.g., 'users/23/5f/235f8a9b-1234-5678-9abc-def012345678')
        """
        s1, s2 = R2PathHelper.shard_user_uuid(user_uuid)
        return f"users/{s1}/{s2}/{user_uuid}"

    @staticmethod
    def avatar_path(user_uuid):
        """
        Get user avatar path

        Args:
            user_uuid: User UUID string

        Returns:
            str: Avatar path (e.g., 'users/23/5f/uuid/profile/avatar.jpg')
        """
        return f"{R2PathHelper.user_base_path(user_uuid)}/profile/avatar.jpg"

    @staticmethod
    def cover_path(user_uuid):
        """
        Get user cover photo path

        Args:
            user_uuid: User UUID string

        Returns:
            str: Cover path (e.g., 'users/23/5f/uuid/profile/cover.jpg')
        """
        return f"{R2PathHelper.user_base_path(user_uuid)}/profile/cover.jpg"

    @staticmethod
    def video_path(user_uuid, video_uuid):
        """
        Get video file path

        Args:
            user_uuid: User UUID string
            video_uuid: Video UUID string

        Returns:
            str: Video path (e.g., 'users/23/5f/uuid/videos/video_uuid/video.mp4')
        """
        return f"{R2PathHelper.user_base_path(user_uuid)}/videos/{video_uuid}/video.mp4"

    @staticmethod
    def video_thumbnail_path(user_uuid, video_uuid):
        """
        Get video thumbnail path

        Args:
            user_uuid: User UUID string
            video_uuid: Video UUID string

        Returns:
            str: Thumbnail path (e.g., 'users/23/5f/uuid/videos/video_uuid/thumbnail.jpg')
        """
        return f"{R2PathHelper.user_base_path(user_uuid)}/videos/{video_uuid}/thumbnail.jpg"

    @staticmethod
    def video_folder_path(user_uuid, video_uuid):
        """
        Get video folder path (for deletion)

        Args:
            user_uuid: User UUID string
            video_uuid: Video UUID string

        Returns:
            str: Folder path with trailing slash (e.g., 'users/23/5f/uuid/videos/video_uuid/')
        """
        return f"{R2PathHelper.user_base_path(user_uuid)}/videos/{video_uuid}/"

    @staticmethod
    def sound_audio_path(sound_uuid):
        """
        Get sound audio file path

        Args:
            sound_uuid: Sound UUID string

        Returns:
            str: Audio path (e.g., 'shared/sounds/sound_uuid/audio.mp3')
        """
        return f"shared/sounds/{sound_uuid}/audio.mp3"

    @staticmethod
    def sound_cover_path(sound_uuid):
        """
        Get sound cover image path

        Args:
            sound_uuid: Sound UUID string

        Returns:
            str: Cover path (e.g., 'shared/sounds/sound_uuid/cover.jpg')
        """
        return f"shared/sounds/{sound_uuid}/cover.jpg"

    @staticmethod
    def gift_animation_path(gift_uuid):
        """
        Get gift animation JSON path

        Args:
            gift_uuid: Gift UUID string

        Returns:
            str: Animation path (e.g., 'shared/gifts/gift_uuid/animation.json')
        """
        return f"shared/gifts/{gift_uuid}/animation.json"

    @staticmethod
    def gift_thumbnail_path(gift_uuid):
        """
        Get gift thumbnail path

        Args:
            gift_uuid: Gift UUID string

        Returns:
            str: Thumbnail path (e.g., 'shared/gifts/gift_uuid/thumbnail.png')
        """
        return f"shared/gifts/{gift_uuid}/thumbnail.png"

    @staticmethod
    def default_avatar_path():
        """
        Get default avatar path

        Returns:
            str: Default avatar path
        """
        return "shared/avatars/default-avatar.png"

    @staticmethod
    def app_asset_path(filename):
        """
        Get app asset path

        Args:
            filename: Asset filename

        Returns:
            str: Asset path (e.g., 'shared/app/logo.png')
        """
        return f"shared/app/{filename}"

    @staticmethod
    def thumbnail_path(thumbnail_uuid):
        """
        Get generic thumbnail path

        Args:
            thumbnail_uuid: Thumbnail UUID string

        Returns:
            str: Thumbnail path (e.g., 'shared/thumbnails/thumbnail_uuid.jpg')
        """
        return f"shared/thumbnails/{thumbnail_uuid}.jpg"

    @staticmethod
    def profile_folder_path(user_uuid):
        """
        Get user profile folder path

        Args:
            user_uuid: User UUID string

        Returns:
            str: Profile folder path (e.g., 'users/23/5f/uuid/profile/')
        """
        return f"{R2PathHelper.user_base_path(user_uuid)}/profile/"

    @staticmethod
    def videos_folder_path(user_uuid):
        """
        Get user videos folder path

        Args:
            user_uuid: User UUID string

        Returns:
            str: Videos folder path (e.g., 'users/23/5f/uuid/videos/')
        """
        return f"{R2PathHelper.user_base_path(user_uuid)}/videos/"


# Convenience functions for quick access
def get_avatar_path(user_uuid):
    """Get user avatar path"""
    return R2PathHelper.avatar_path(user_uuid)


def get_cover_path(user_uuid):
    """Get user cover path"""
    return R2PathHelper.cover_path(user_uuid)


def get_video_path(user_uuid, video_uuid):
    """Get video path"""
    return R2PathHelper.video_path(user_uuid, video_uuid)


def get_video_thumbnail_path(user_uuid, video_uuid):
    """Get video thumbnail path"""
    return R2PathHelper.video_thumbnail_path(user_uuid, video_uuid)


def get_sound_path(sound_uuid):
    """Get sound audio path"""
    return R2PathHelper.sound_audio_path(sound_uuid)


def get_sound_cover_path(sound_uuid):
    """Get sound cover path"""
    return R2PathHelper.sound_cover_path(sound_uuid)


def get_gift_animation_path(gift_uuid):
    """Get gift animation path"""
    return R2PathHelper.gift_animation_path(gift_uuid)


def get_gift_thumbnail_path(gift_uuid):
    """Get gift thumbnail path"""
    return R2PathHelper.gift_thumbnail_path(gift_uuid)


def get_default_avatar_path():
    """Get default avatar path"""
    return R2PathHelper.default_avatar_path()
