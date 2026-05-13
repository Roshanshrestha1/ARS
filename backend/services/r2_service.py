"""
R2 Service - Optimized Cloudflare R2 Storage Service with CDN
Production-ready S3-compatible storage for ARS Nepal TikTok clone app
"""

import boto3
import os
import uuid
import logging
from botocore.config import Config
from botocore.exceptions import ClientError, NoCredentialsError
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class R2Service:
    """
    Cloudflare R2 S3-compatible storage service with CDN optimization
    Supports multiple video qualities, image sizes, and caching
    """

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self._initialized = True
        self._init_client()

    def _init_client(self):
        """Initialize S3 client with R2 credentials and CDN"""
        account_id = os.getenv("R2_ACCOUNT_ID", "231065f9fef2b0ae081a7e5694d2a9ca")
        access_key = os.getenv("R2_ACCESS_KEY", "7db8de0036b62ffbf0202ca363fa628c")
        secret_key = os.getenv(
            "R2_SECRET_KEY",
            "937c62d8378a9e8d8d37b205a003c41866d891c188ffa49c1aa5249ea9e85ba2",
        )

        self.client = boto3.client(
            "s3",
            endpoint_url=f"https://{account_id}.r2.cloudflarestorage.com",
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            config=Config(signature_version="s3v4", retries={"max_attempts": 3}),
            region_name="auto",
        )

        self.bucket = os.getenv("R2_BUCKET_NAME", "ars")

        # Use R2.dev URL - works with Cloudflare proxy
        self.cdn_url = os.getenv(
            "R2_CDN_URL", "https://pub-231065f9fef2b0ae081a7e5694d2a9ca.r2.dev"
        )

        # Cache settings for different file types
        self.cache_settings = {
            "video": {"max_age": 86400},  # 24 hours for videos
            "image": {"max_age": 604800},  # 7 days for images
            "audio": {"max_age": 86400},  # 24 hours for audio
            "default": {"max_age": 3600},  # 1 hour for others
        }

    def _get_cache_control(self, file_type):
        """Get cache control header based on file type"""
        settings = self.cache_settings.get(file_type, {"max_age": 3600})
        return f"public, max-age={settings['max_age']}, immutable"

    def _get_content_type(self, file_path):
        """Get content type based on file extension"""
        ext = os.path.splitext(file_path)[1].lower()
        content_types = {
            ".mp4": "video/mp4",
            ".webm": "video/webm",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".gif": "image/gif",
            ".webp": "image/webp",
            ".mp3": "audio/mpeg",
            ".wav": "audio/wav",
            ".aac": "audio/aac",
            ".json": "application/json",
        }
        return content_types.get(ext, "application/octet-stream")

    def _get_file_type(self, file_path):
        """Determine file type for cache settings"""
        ext = os.path.splitext(file_path)[1].lower()
        if ext in [".mp4", ".webm"]:
            return "video"
        elif ext in [".jpg", ".jpeg", ".png", ".gif", ".webp"]:
            if "thumbnail" in file_path.lower():
                return "thumbnail"
            return "image"
        elif ext in [".mp3", ".wav", ".aac"]:
            return "audio"
        elif ext == ".json":
            return "json"
        return "image"

    # ==================== PATH HELPERS ====================

    def get_user_path(self, user_uuid):
        """Get sharded user path - 235f8a9b-xxxx -> users/23/5f/235f8a9b-xxxx/"""
        clean = user_uuid.replace("-", "")
        return f"users/{clean[0:2]}/{clean[2:4]}/{user_uuid}"

    def get_avatar_paths(self, user_uuid):
        """Get all avatar size paths"""
        base = f"{self.get_user_path(user_uuid)}/profile"
        return {
            "small": f"{base}/avatar_small.jpg",
            "medium": f"{base}/avatar_medium.jpg",
            "large": f"{base}/avatar_large.jpg",
        }

    def get_cover_path(self, user_uuid):
        """Get user cover photo path"""
        return f"{self.get_user_path(user_uuid)}/profile/cover.jpg"

    def get_video_paths(self, user_uuid, video_uuid):
        """Get all video quality paths"""
        base = f"{self.get_user_path(user_uuid)}/videos/{video_uuid}"
        return {
            "original": f"{base}/original.mp4",
            "360p": f"{base}/360p.mp4",
            "720p": f"{base}/720p.mp4",
            "1080p": f"{base}/1080p.mp4",
            "thumbnail": f"{base}/thumbnail.jpg",
            "thumbnail_small": f"{base}/thumbnail_small.jpg",
        }

    def get_video_folder_path(self, user_uuid, video_uuid):
        """Get video folder path for deletion"""
        return f"{self.get_user_path(user_uuid)}/videos/{video_uuid}/"

    def get_sound_paths(self, sound_uuid):
        """Get sound file paths"""
        return {
            "audio": f"shared/sounds/{sound_uuid}/audio.mp3",
            "cover": f"shared/sounds/{sound_uuid}/cover.jpg",
        }

    def get_gift_paths(self, gift_uuid):
        """Get gift file paths"""
        return {
            "animation": f"shared/gifts/{gift_uuid}/animation.json",
            "thumbnail": f"shared/gifts/{gift_uuid}/thumbnail.png",
        }

    def get_default_avatar_path(self):
        """Get default avatar path"""
        return "shared/avatars/default-avatar.png"

    # ==================== CONVENIENCE UPLOAD METHODS ====================

    def upload_video(self, local_path, user_uuid, video_uuid=None):
        """
        Convenience method to upload original video for a user
        Returns the public CDN URL
        """
        if not video_uuid:
            video_uuid = str(uuid.uuid4())
        r2_path = f"{self.get_user_path(user_uuid)}/videos/{video_uuid}/original.mp4"
        result = self.upload_file_from_path(local_path, r2_path)
        if result["success"]:
            return result["url"]
        raise Exception(result["error"] or "Failed to upload video")

    def upload_thumbnail(self, local_path, user_uuid, video_uuid=None):
        """
        Convenience method to upload a video thumbnail
        Returns the public CDN URL
        """
        if not video_uuid:
            video_uuid = str(uuid.uuid4())
        r2_path = f"{self.get_user_path(user_uuid)}/videos/{video_uuid}/thumbnail.jpg"
        result = self.upload_file_from_path(local_path, r2_path)
        if result["success"]:
            return result["url"]
        raise Exception(result["error"] or "Failed to upload thumbnail")

    # ==================== CDN URL HELPERS ====================

    def get_cdn_url(self, r2_path):
        """Get CDN URL for R2 path"""
        r2_path = r2_path.lstrip("/")
        return f"{self.cdn_url}/{r2_path}"

    def get_video_cdn_urls(self, user_uuid, video_uuid):
        """Get all video CDN URLs with quality variants"""
        paths = self.get_video_paths(user_uuid, video_uuid)
        return {
            "original": self.get_cdn_url(paths["original"]),
            "360p": self.get_cdn_url(paths["360p"]),
            "720p": self.get_cdn_url(paths["720p"]),
            "1080p": self.get_cdn_url(paths["1080p"]),
            "thumbnail": self.get_cdn_url(paths["thumbnail"]),
            "thumbnail_small": self.get_cdn_url(paths["thumbnail_small"]),
        }

    def get_avatar_cdn_urls(self, user_uuid):
        """Get all avatar CDN URLs with sizes"""
        paths = self.get_avatar_paths(user_uuid)
        return {
            "small": self.get_cdn_url(paths["small"]),
            "medium": self.get_cdn_url(paths["medium"]),
            "large": self.get_cdn_url(paths["large"]),
        }

    # ==================== UPLOAD OPERATIONS ====================

    def upload_file(
        self, file_data, r2_path, content_type=None, add_cache_headers=True
    ):
        """
        Upload file to R2 with optional cache headers

        Args:
            file_data: bytes or file-like object
            r2_path: R2 object path
            content_type: MIME type (auto-detected if None)
            add_cache_headers: Add cache control headers

        Returns:
            dict with 'success', 'url', 'path', 'error'
        """
        try:
            if content_type is None:
                content_type = self._get_content_type(r2_path)

            extra_args = {"ContentType": content_type}

            if add_cache_headers:
                file_type = self._get_file_type(r2_path)
                extra_args["CacheControl"] = self._get_cache_control(file_type)

            # Handle different input types
            if hasattr(file_data, "read"):
                self.client.upload_fileobj(
                    file_data, self.bucket, r2_path, ExtraArgs=extra_args
                )
            else:
                self.client.put_object(
                    Body=file_data, Bucket=self.bucket, Key=r2_path, **extra_args
                )

            public_url = self.get_cdn_url(r2_path)

            logger.info(f"Uploaded file: {r2_path}")

            return {
                "success": True,
                "url": public_url,
                "path": r2_path,
                "content_type": content_type,
                "error": None,
            }

        except ClientError as e:
            error_msg = f"R2 upload failed: {e.response['Error']['Message']}"
            logger.error(error_msg)
            return {"success": False, "url": None, "path": r2_path, "error": error_msg}
        except Exception as e:
            error_msg = f"R2 upload error: {str(e)}"
            logger.error(error_msg)
            return {"success": False, "url": None, "path": r2_path, "error": error_msg}

    def upload_file_from_path(self, local_path, r2_path, add_cache_headers=True):
        """Upload file from local filesystem to R2"""
        try:
            content_type = self._get_content_type(r2_path)

            extra_args = {"ContentType": content_type}

            if add_cache_headers:
                file_type = self._get_file_type(r2_path)
                extra_args["CacheControl"] = self._get_cache_control(file_type)

            with open(local_path, "rb") as f:
                self.client.upload_fileobj(
                    f, self.bucket, r2_path, ExtraArgs=extra_args
                )

            public_url = self.get_cdn_url(r2_path)

            logger.info(f"Uploaded file from path: {local_path} -> {r2_path}")

            return {"success": True, "url": public_url, "path": r2_path, "error": None}

        except FileNotFoundError:
            error_msg = f"Local file not found: {local_path}"
            logger.error(error_msg)
            return {"success": False, "url": None, "path": r2_path, "error": error_msg}
        except Exception as e:
            error_msg = f"R2 upload error: {str(e)}"
            logger.error(error_msg)
            return {"success": False, "url": None, "path": r2_path, "error": error_msg}

    def upload_multiple_files(self, files_dict):
        """
        Upload multiple files at once

        Args:
            files_dict: dict of {r2_path: file_data}

        Returns:
            dict with results for each file
        """
        results = {}
        for r2_path, file_data in files_dict.items():
            result = self.upload_file(file_data, r2_path)
            results[r2_path] = result

        return results

    # ==================== DELETE OPERATIONS ====================

    def delete_file(self, r2_path):
        """Delete single file from R2"""
        try:
            self.client.delete_object(Bucket=self.bucket, Key=r2_path)

            logger.info(f"Deleted file: {r2_path}")

            return {"success": True, "error": None}

        except ClientError as e:
            error_msg = f"R2 delete failed: {e.response['Error']['Message']}"
            logger.error(error_msg)
            return {"success": False, "error": error_msg}
        except Exception as e:
            error_msg = f"R2 delete error: {str(e)}"
            logger.error(error_msg)
            return {"success": False, "error": error_msg}

    def delete_folder(self, folder_path):
        """Delete all files in a folder (prefix)"""
        try:
            response = self.client.list_objects_v2(
                Bucket=self.bucket, Prefix=folder_path
            )

            if "Contents" not in response or not response["Contents"]:
                logger.info(f"No files to delete in: {folder_path}")
                return {"success": True, "deleted_count": 0, "error": None}

            objects_to_delete = [{"Key": obj["Key"]} for obj in response["Contents"]]

            if objects_to_delete:
                self.client.delete_objects(
                    Bucket=self.bucket,
                    Delete={"Objects": objects_to_delete, "Quiet": True},
                )

                deleted_count = len(objects_to_delete)
                logger.info(f"Deleted {deleted_count} files from: {folder_path}")

                return {"success": True, "deleted_count": deleted_count, "error": None}

            return {"success": True, "deleted_count": 0, "error": None}

        except ClientError as e:
            error_msg = f"R2 folder delete failed: {e.response['Error']['Message']}"
            logger.error(error_msg)
            return {"success": False, "deleted_count": 0, "error": error_msg}
        except Exception as e:
            error_msg = f"R2 folder delete error: {str(e)}"
            logger.error(error_msg)
            return {"success": False, "deleted_count": 0, "error": error_msg}

    def delete_user_files(self, user_uuid, keep_cover=False):
        """
        Delete all files for a user

        Args:
            user_uuid: User UUID
            keep_cover: Whether to keep cover photo

        Returns:
            dict with 'success', 'deleted_count', 'error'
        """
        user_path = self.get_user_path(user_uuid)
        return self.delete_folder(user_path)

    # ==================== FILE OPERATIONS ====================

    def file_exists(self, r2_path):
        """Check if file exists in R2"""
        try:
            self.client.head_object(Bucket=self.bucket, Key=r2_path)
            return True
        except ClientError as e:
            if e.response["Error"]["Code"] == "404":
                return False
            logger.error(f"R2 file_exists check error: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"R2 file_exists error: {str(e)}")
            return False

    def generate_presigned_url(self, r2_path, expiry_seconds=3600):
        """Generate presigned URL for private file access"""
        try:
            url = self.client.generate_presigned_url(
                "get_object",
                Params={"Bucket": self.bucket, "Key": r2_path},
                ExpiresIn=expiry_seconds,
            )

            logger.info(f"Generated presigned URL for: {r2_path}")

            return {"success": True, "url": url, "error": None}

        except ClientError as e:
            error_msg = f"R2 presigned URL failed: {e.response['Error']['Message']}"
            logger.error(error_msg)
            return {"success": False, "url": None, "error": error_msg}
        except Exception as e:
            error_msg = f"R2 presigned URL error: {str(e)}"
            logger.error(error_msg)
            return {"success": False, "url": None, "error": error_msg}

    def list_files(self, prefix=""):
        """List files in R2 with optional prefix"""
        try:
            response = self.client.list_objects_v2(Bucket=self.bucket, Prefix=prefix)

            files = []
            if "Contents" in response:
                for obj in response["Contents"]:
                    files.append(
                        {
                            "key": obj["Key"],
                            "size": obj["Size"],
                            "last_modified": obj["LastModified"].isoformat(),
                        }
                    )

            return {"success": True, "files": files, "error": None}

        except ClientError as e:
            error_msg = f"R2 list files failed: {e.response['Error']['Message']}"
            logger.error(error_msg)
            return {"success": False, "files": [], "error": error_msg}
        except Exception as e:
            error_msg = f"R2 list files error: {str(e)}"
            logger.error(error_msg)
            return {"success": False, "files": [], "error": error_msg}

    def get_file_metadata(self, r2_path):
        """Get file metadata from R2"""
        try:
            response = self.client.head_object(Bucket=self.bucket, Key=r2_path)

            return {
                "success": True,
                "metadata": {
                    "content_type": response.get("ContentType"),
                    "content_length": response.get("ContentLength"),
                    "last_modified": response.get("LastModified").isoformat()
                    if response.get("LastModified")
                    else None,
                    "etag": response.get("ETag"),
                },
                "error": None,
            }

        except ClientError as e:
            if e.response["Error"]["Code"] == "404":
                return {"success": False, "metadata": None, "error": "File not found"}
            error_msg = f"R2 metadata failed: {e.response['Error']['Message']}"
            logger.error(error_msg)
            return {"success": False, "metadata": None, "error": error_msg}
        except Exception as e:
            error_msg = f"R2 metadata error: {str(e)}"
            logger.error(error_msg)
            return {"success": False, "metadata": None, "error": error_msg}

    def get_storage_usage(self, user_uuid=None):
        """Get storage usage for user or total"""
        try:
            if user_uuid:
                prefix = self.get_user_path(user_uuid)
            else:
                prefix = ""

            response = self.client.list_objects_v2(Bucket=self.bucket, Prefix=prefix)

            total_size = 0
            file_count = 0

            if "Contents" in response:
                for obj in response["Contents"]:
                    total_size += obj["Size"]
                    file_count += 1

            return {
                "success": True,
                "total_bytes": total_size,
                "total_mb": round(total_size / (1024 * 1024), 2),
                "total_gb": round(total_size / (1024 * 1024 * 1024), 2),
                "file_count": file_count,
                "error": None,
            }

        except Exception as e:
            return {
                "success": False,
                "total_bytes": 0,
                "total_mb": 0,
                "total_gb": 0,
                "file_count": 0,
                "error": str(e),
            }

    def copy_file(self, source_path, dest_path):
        """Copy file within R2"""
        try:
            self.client.copy_object(
                Bucket=self.bucket,
                CopySource={"Bucket": self.bucket, "Key": source_path},
                Key=dest_path,
            )

            logger.info(f"Copied file: {source_path} -> {dest_path}")

            return {"success": True, "error": None}

        except ClientError as e:
            error_msg = f"R2 copy failed: {e.response['Error']['Message']}"
            logger.error(error_msg)
            return {"success": False, "error": error_msg}

    def move_file(self, source_path, dest_path):
        """Move file within R2 (copy then delete)"""
        copy_result = self.copy_file(source_path, dest_path)
        if copy_result["success"]:
            return self.delete_file(source_path)
        return copy_result


# Singleton instance
r2_service = R2Service()
