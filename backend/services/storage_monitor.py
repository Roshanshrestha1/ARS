"""
Storage Monitor - Storage monitoring and alerting
Production-ready monitoring for ARS Nepal TikTok clone app
"""

import os
import logging
from datetime import datetime
from collections import defaultdict

logger = logging.getLogger(__name__)


class StorageMonitor:
    """
    Storage monitoring service
    Tracks storage usage, bandwidth, and alerts on anomalies
    """

    # Thresholds
    MAX_STORAGE_PER_USER_GB = float(os.getenv("MAX_STORAGE_PER_USER_GB", 10))
    STORAGE_ALERT_THRESHOLD_GB = 8  # Alert at 80% of max

    def __init__(self):
        self.upload_count = 0
        self.delete_count = 0
        self.failed_uploads = 0
        self.total_bytes_uploaded = 0
        self.total_bytes_deleted = 0
        self.user_storage = defaultdict(lambda: {"bytes": 0, "files": 0})

    def record_upload(self, user_uuid, file_size, file_type):
        """Record an upload operation"""
        self.upload_count += 1
        self.total_bytes_uploaded += file_size
        self.user_storage[user_uuid]["bytes"] += file_size
        self.user_storage[user_uuid]["files"] += 1

        logger.info(
            f"Upload recorded: user={user_uuid}, size={file_size}, type={file_type}"
        )

        # Check for storage threshold
        user_gb = self.user_storage[user_uuid]["bytes"] / (1024**3)
        if user_gb >= self.STORAGE_ALERT_THRESHOLD_GB:
            self._alert_user_storage_limit(user_uuid, user_gb)

    def record_delete(self, user_uuid, file_size):
        """Record a delete operation"""
        self.delete_count += 1
        self.total_bytes_deleted += file_size

        if user_uuid in self.user_storage:
            self.user_storage[user_uuid]["bytes"] = max(
                0, self.user_storage[user_uuid]["bytes"] - file_size
            )
            self.user_storage[user_uuid]["files"] = max(
                0, self.user_storage[user_uuid]["files"] - 1
            )

        logger.info(f"Delete recorded: user={user_uuid}, size={file_size}")

    def record_failed_upload(self, user_uuid, reason):
        """Record a failed upload"""
        self.failed_uploads += 1
        logger.warning(f"Failed upload: user={user_uuid}, reason={reason}")

    def _alert_user_storage_limit(self, user_uuid, current_gb):
        """Alert when user approaches storage limit"""
        logger.warning(
            f"USER STORAGE ALERT: user={user_uuid} "
            f"using {current_gb:.2f}GB "
            f"(threshold: {self.STORAGE_ALERT_THRESHOLD_GB}GB)"
        )
        # In production, this would send notification to admin

    def get_user_storage(self, user_uuid):
        """Get storage usage for a user"""
        if user_uuid not in self.user_storage:
            return {"bytes": 0, "files": 0, "gb": 0, "percent_of_limit": 0}

        user_data = self.user_storage[user_uuid]
        gb = user_data["bytes"] / (1024**3)

        return {
            "bytes": user_data["bytes"],
            "files": user_data["files"],
            "gb": round(gb, 2),
            "percent_of_limit": round((gb / self.MAX_STORAGE_PER_USER_GB) * 100, 1),
        }

    def get_total_storage(self):
        """Get total storage usage"""
        total_bytes = sum(u["bytes"] for u in self.user_storage.values())
        total_files = sum(u["files"] for u in self.user_storage.values())

        return {
            "bytes": total_bytes,
            "gb": round(total_bytes / (1024**3), 2),
            "files": total_files,
        }

    def get_stats(self):
        """Get monitoring statistics"""
        return {
            "total_uploads": self.upload_count,
            "total_deletes": self.delete_count,
            "failed_uploads": self.failed_uploads,
            "total_bytes_uploaded": self.total_bytes_uploaded,
            "total_bytes_uploaded_gb": round(self.total_bytes_uploaded / (1024**3), 2),
            "total_bytes_deleted": self.total_bytes_deleted,
            "total_bytes_deleted_gb": round(self.total_bytes_deleted / (1024**3), 2),
            "unique_users": len(self.user_storage),
            "top_users": self._get_top_users(5),
        }

    def _get_top_users(self, limit=5):
        """Get top users by storage usage"""
        sorted_users = sorted(
            self.user_storage.items(), key=lambda x: x[1]["bytes"], reverse=True
        )

        return [
            {
                "user_uuid": user_uuid,
                "gb": round(data["bytes"] / (1024**3), 2),
                "files": data["files"],
            }
            for user_uuid, data in sorted_users[:limit]
        ]

    def check_user_storage_limit(self, user_uuid, additional_bytes=0):
        """Check if user is within storage limit"""
        current = (
            self.user_storage[user_uuid]["bytes"]
            if user_uuid in self.user_storage
            else 0
        )
        projected = (current + additional_bytes) / (1024**3)

        return {
            "within_limit": projected < self.MAX_STORAGE_PER_USER_GB,
            "current_gb": round(current / (1024**3), 2),
            "limit_gb": self.MAX_STORAGE_PER_USER_GB,
            "available_gb": round(self.MAX_STORAGE_PER_USER_GB - projected, 2),
            "percent_used": round((projected / self.MAX_STORAGE_PER_USER_GB) * 100, 1),
        }

    def reset_stats(self):
        """Reset monitoring statistics"""
        self.upload_count = 0
        self.delete_count = 0
        self.failed_uploads = 0
        self.total_bytes_uploaded = 0
        self.total_bytes_deleted = 0
        logger.info("Storage monitor stats reset")

    def get_health_status(self):
        """Get storage system health status"""
        return {
            "status": "healthy"
            if self.failed_uploads < self.upload_count * 0.1
            else "warning",
            "upload_success_rate": round(
                ((self.upload_count - self.failed_uploads) / max(self.upload_count, 1))
                * 100,
                1,
            ),
            "total_storage_gb": round(
                sum(u["bytes"] for u in self.user_storage.values()) / (1024**3), 2
            ),
            "users_over_limit": sum(
                1
                for u in self.user_storage.values()
                if u["bytes"] / (1024**3) >= self.MAX_STORAGE_PER_USER_GB
            ),
        }


# Singleton instance
storage_monitor = StorageMonitor()
