"""
R2 Service - Cloudflare R2 Storage Service
S3-compatible storage for ARS Nepal TikTok clone app
"""

import boto3
import os
import uuid
import logging
from botocore.config import Config
from botocore.exceptions import ClientError, NoCredentialsError

logger = logging.getLogger(__name__)


class R2Service:
    """Cloudflare R2 S3-compatible storage service"""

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
        """Initialize S3 client with R2 credentials"""
        account_id = os.getenv("R2_ACCOUNT_ID", "231065f9fef2b0ae081a7e5694d2a9ca")
        access_key = os.getenv("R2_ACCESS_KEY", "8af1dcd07e3cc933c4d1fc84eb2ba103")
        secret_key = os.getenv(
            "R2_SECRET_KEY",
            "da0870f120c71dbd37c66eca8955e35d7bded501a7ca5709f129dcca2d738446",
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
        # Use R2.dev public URL for direct public access
        self.public_url = os.getenv(
            "R2_PUBLIC_URL",
            "https://pub-231065f9fef2b0ae081a7e5694d2a9ca.r2.dev",
        )

        logger.info(f"R2 Service initialized with bucket: {self.bucket}")

    def get_user_path(self, user_uuid):
        """
        Get sharded user path
        Example: 235f8a9b-xxxx-xxxx-xxxx-xxxxxxxxxxxx -> users/23/5f/235f8a9b-xxxx/
        """
        clean = user_uuid.replace("-", "")
        return f"users/{clean[0:2]}/{clean[2:4]}/{user_uuid}"

    def get_user_avatar_path(self, user_uuid):
        """Get user avatar path"""
        return f"{self.get_user_path(user_uuid)}/profile/avatar.jpg"

    def get_user_cover_path(self, user_uuid):
        """Get user cover photo path"""
        return f"{self.get_user_path(user_uuid)}/profile/cover.jpg"

    def get_video_path(self, user_uuid, video_uuid):
        """Get video file path"""
        return f"{self.get_user_path(user_uuid)}/videos/{video_uuid}/video.mp4"

    def get_video_thumbnail_path(self, user_uuid, video_uuid):
        """Get video thumbnail path"""
        return f"{self.get_user_path(user_uuid)}/videos/{video_uuid}/thumbnail.jpg"

    def get_sound_path(self, sound_uuid):
        """Get sound audio file path"""
        return f"shared/sounds/{sound_uuid}/audio.mp3"

    def get_sound_cover_path(self, sound_uuid):
        """Get sound cover image path"""
        return f"shared/sounds/{sound_uuid}/cover.jpg"

    def get_gift_animation_path(self, gift_uuid):
        """Get gift animation JSON path"""
        return f"shared/gifts/{gift_uuid}/animation.json"

    def get_gift_thumbnail_path(self, gift_uuid):
        """Get gift thumbnail path"""
        return f"shared/gifts/{gift_uuid}/thumbnail.png"

    def upload_file(self, file_data, r2_path, content_type="application/octet-stream"):
        """
        Upload file to R2 storage

        Args:
            file_data: bytes or file-like object
            r2_path: R2 object path (e.g., 'users/23/5f/uuid/profile/avatar.jpg')
            content_type: MIME type

        Returns:
            dict with 'success', 'url', 'path', 'error'
        """
        try:
            # Handle different input types
            if hasattr(file_data, "read"):
                # File-like object
                self.client.upload_fileobj(
                    file_data,
                    self.bucket,
                    r2_path,
                    ExtraArgs={"ContentType": content_type},
                )
            else:
                # Bytes data
                self.client.put_object(
                    Body=file_data,
                    Bucket=self.bucket,
                    Key=r2_path,
                    ContentType=content_type,
                )

            public_url = self.get_public_url(r2_path)

            logger.info(f"Uploaded file: {r2_path}")

            return {"success": True, "url": public_url, "path": r2_path, "error": None}

        except ClientError as e:
            error_msg = f"R2 upload failed: {e.response['Error']['Message']}"
            logger.error(error_msg)
            return {"success": False, "url": None, "path": r2_path, "error": error_msg}
        except Exception as e:
            error_msg = f"R2 upload error: {str(e)}"
            logger.error(error_msg)
            return {"success": False, "url": None, "path": r2_path, "error": error_msg}

    def upload_file_from_path(
        self, local_path, r2_path, content_type="application/octet-stream"
    ):
        """
        Upload file from local filesystem to R2

        Args:
            local_path: Local file path
            r2_path: R2 object path
            content_type: MIME type

        Returns:
            dict with 'success', 'url', 'path', 'error'
        """
        try:
            with open(local_path, "rb") as f:
                self.client.upload_fileobj(
                    f, self.bucket, r2_path, ExtraArgs={"ContentType": content_type}
                )

            public_url = self.get_public_url(r2_path)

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

    def delete_file(self, r2_path):
        """
        Delete single file from R2

        Args:
            r2_path: R2 object path to delete

        Returns:
            dict with 'success', 'error'
        """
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
        """
        Delete all files in a folder (prefix)

        Args:
            folder_path: R2 folder prefix (e.g., 'users/23/5f/uuid/videos/video_uuid/')

        Returns:
            dict with 'success', 'deleted_count', 'error'
        """
        try:
            # List all objects with the prefix
            response = self.client.list_objects_v2(
                Bucket=self.bucket, Prefix=folder_path
            )

            if "Contents" not in response or not response["Contents"]:
                logger.info(f"No files to delete in: {folder_path}")
                return {"success": True, "deleted_count": 0, "error": None}

            # Delete all objects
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

    def get_public_url(self, r2_path):
        """
        Get public URL for R2 object

        Args:
            r2_path: R2 object path

        Returns:
            Public URL string
        """
        # Remove leading slash if present
        r2_path = r2_path.lstrip("/")
        return f"{self.public_url}/{r2_path}"

    def file_exists(self, r2_path):
        """
        Check if file exists in R2

        Args:
            r2_path: R2 object path

        Returns:
            bool: True if exists, False otherwise
        """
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
        """
        Generate presigned URL for private file access

        Args:
            r2_path: R2 object path
            expiry_seconds: URL expiry time in seconds (default 1 hour)

        Returns:
            dict with 'success', 'url', 'error'
        """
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
        """
        List files in R2 with optional prefix

        Args:
            prefix: R2 path prefix

        Returns:
            dict with 'success', 'files', 'error'
        """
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
        """
        Get file metadata from R2

        Args:
            r2_path: R2 object path

        Returns:
            dict with 'success', 'metadata', 'error'
        """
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


# Singleton instance
r2_service = R2Service()
