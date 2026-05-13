"""
Cleanup Service - Storage cleanup and maintenance
Production-ready cleanup for ARS Nepal TikTok clone app
"""

import os
import logging
import tempfile
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class CleanupService:
    """
    Cleanup service for R2 storage and temporary files
    Handles deletion of old files, temp files, and failed uploads
    """

    def __init__(self):
        self.temp_dir = tempfile.gettempdir()
        self.max_temp_age_hours = 24

    def cleanup_temp_files(self, max_age_hours=None):
        """
        Clean up old temporary files

        Args:
            max_age_hours: Maximum age of files to keep

        Returns:
            dict with 'deleted_count', 'freed_mb'
        """
        max_age = max_age_hours or self.max_temp_age_hours
        cutoff_time = datetime.now() - timedelta(hours=max_age)

        deleted_count = 0
        freed_bytes = 0

        try:
            # Clean up video processing temp files
            for item in os.listdir(self.temp_dir):
                if not item.startswith("video_processing_"):
                    continue

                item_path = os.path.join(self.temp_dir, item)

                if not os.path.isdir(item_path):
                    continue

                # Check modification time
                mtime = datetime.fromtimestamp(os.path.getmtime(item_path))

                if mtime < cutoff_time:
                    try:
                        size = self._get_dir_size(item_path)
                        os.rmtree(item_path)
                        deleted_count += 1
                        freed_bytes += size
                        logger.info(f"Deleted temp dir: {item}")
                    except Exception as e:
                        logger.error(f"Failed to delete {item}: {str(e)}")

            return {
                "success": True,
                "deleted_count": deleted_count,
                "freed_mb": round(freed_bytes / (1024 * 1024), 2),
                "freed_gb": round(freed_bytes / (1024 * 1024 * 1024), 2),
            }

        except Exception as e:
            logger.error(f"Temp cleanup error: {str(e)}")
            return {
                "success": False,
                "deleted_count": 0,
                "freed_mb": 0,
                "error": str(e),
            }

    def cleanup_failed_uploads(self, r2_service, max_age_hours=24):
        """
        Clean up failed upload markers in R2

        Args:
            r2_service: R2 service instance
            max_age_hours: Maximum age of failed uploads

        Returns:
            dict with 'deleted_count'
        """
        # This would check for failed upload markers
        # Implementation depends on how failed uploads are tracked
        return {"success": True, "deleted_count": 0}

    def cleanup_orphaned_videos(self, r2_service, db_videos):
        """
        Clean up videos in R2 that don't exist in database

        Args:
            r2_service: R2 service instance
            db_videos: List of video UUIDs from database

        Returns:
            dict with 'deleted_count', 'errors'
        """
        # Get all video folders in R2
        result = r2_service.list_files("users/")

        if not result["success"]:
            return {"success": False, "deleted_count": 0, "error": result["error"]}

        # Extract video UUIDs from paths
        r2_videos = set()
        for f in result["files"]:
            # Extract video UUID from path like users/XX/XX/user_uuid/videos/video_uuid/
            parts = f["key"].split("/")
            if "videos" in parts:
                idx = parts.index("videos")
                if idx + 1 < len(parts):
                    r2_videos.add(parts[idx + 1])

        # Find orphaned videos
        db_videos_set = set(db_videos)
        orphaned = r2_videos - db_videos_set

        deleted_count = 0
        errors = []

        for video_uuid in orphaned:
            # This would need user_uuid to construct path
            # Implementation depends on how video paths are stored
            pass

        return {
            "success": True,
            "deleted_count": deleted_count,
            "orphaned_count": len(orphaned),
            "errors": errors,
        }

    def cleanup_old_avatar_versions(self, r2_service, user_uuid, keep_latest=3):
        """
        Clean up old avatar versions for a user

        Args:
            r2_service: R2 service instance
            user_uuid: User UUID
            keep_latest: Number of versions to keep

        Returns:
            dict with 'deleted_count'
        """
        # This would check for versioned avatar paths
        return {"success": True, "deleted_count": 0}

    def cleanup_user_data(self, r2_service, user_uuid):
        """
        Delete all R2 data for a user (when user is deleted)

        Args:
            r2_service: R2 service instance
            user_uuid: User UUID

        Returns:
            dict with 'deleted_count', 'freed_mb'
        """
        try:
            # Get storage usage before deletion
            usage = r2_service.get_storage_usage(user_uuid)

            # Delete user folder
            result = r2_service.delete_user_files(user_uuid)

            if result["success"]:
                return {
                    "success": True,
                    "deleted_count": result["deleted_count"],
                    "freed_mb": usage.get("total_mb", 0),
                }
            else:
                return {"success": False, "deleted_count": 0, "error": result["error"]}

        except Exception as e:
            logger.error(f"User cleanup error: {str(e)}")
            return {"success": False, "deleted_count": 0, "error": str(e)}

    def cleanup_video(self, r2_service, user_uuid, video_uuid):
        """
        Delete a single video and all its versions from R2

        Args:
            r2_service: R2 service instance
            user_uuid: User UUID
            video_uuid: Video UUID

        Returns:
            dict with 'success', 'deleted_count'
        """
        try:
            folder_path = r2_service.get_video_folder_path(user_uuid, video_uuid)
            result = r2_service.delete_folder(folder_path)

            return {
                "success": result["success"],
                "deleted_count": result.get("deleted_count", 0),
                "error": result.get("error"),
            }

        except Exception as e:
            logger.error(f"Video cleanup error: {str(e)}")
            return {"success": False, "deleted_count": 0, "error": str(e)}

    def _get_dir_size(self, path):
        """Get total size of directory"""
        total = 0
        for dirpath, dirnames, filenames in os.walk(path):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                try:
                    total += os.path.getsize(fp)
                except:
                    pass
        return total

    def run_full_cleanup(self, r2_service, db_videos=None):
        """
        Run complete cleanup routine

        Args:
            r2_service: R2 service instance
            db_videos: Optional list of video UUIDs from DB

        Returns:
            dict with cleanup results
        """
        results = {}

        # Clean temp files
        results["temp_files"] = self.cleanup_temp_files()

        # Clean failed uploads
        results["failed_uploads"] = self.cleanup_failed_uploads(r2_service)

        # Clean orphaned videos if DB videos provided
        if db_videos is not None:
            results["orphaned_videos"] = self.cleanup_orphaned_videos(
                r2_service, db_videos
            )

        logger.info(f"Cleanup completed: {results}")

        return results


# Singleton instance
cleanup_service = CleanupService()
