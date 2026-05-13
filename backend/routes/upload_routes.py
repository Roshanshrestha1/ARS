"""
Upload Routes - Optimized File upload endpoints for ARS Nepal app
Handles avatar, cover, video, sound, and gift uploads to R2 storage
With multi-quality video transcoding and multi-size image processing

FIXED: Now uses get_jwt_identity() to get user ID from JWT 'sub' claim
"""

import os
import uuid
import tempfile
import logging
from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from functools import wraps

# Import optimized services
from services.r2_service import r2_service
from services.image_processor_service import image_processor
from services.video_processor_service import video_processor
from services.file_validator import file_validator

# Import utilities
from utils.temp_cleaner import save_temp_file, delete_temp_file, cleanup_temp_files

logger = logging.getLogger(__name__)

# Create Blueprint
upload_bp = Blueprint("upload", __name__)


# ============================================================================
# Avatar Upload - FIXED with proper JWT
# ============================================================================


@upload_bp.route("/avatar", methods=["POST"])
@jwt_required()
def upload_avatar():
    """
    Upload user avatar with multiple sizes
    POST /api/upload/avatar
    Auth required (JWT)
    Accept: jpg, png, webp
    Max: 10MB
    Generates: small (50x50), medium (150x150), large (400x400)
    """
    temp_files = []

    try:
        # Get user_id from JWT using get_jwt_identity() - this gets 'sub' claim
        user_id = get_jwt_identity()

        if not user_id:
            return jsonify(
                {"success": False, "message": "Invalid token - user not found"}
            ), 401

        # Check if file is present
        if "file" not in request.files:
            return jsonify({"success": False, "message": "No file provided"}), 400

        file = request.files["file"]

        if file.filename == "":
            return jsonify({"success": False, "message": "No file selected"}), 400

        # Validate file type
        allowed_extensions = {"jpg", "jpeg", "png", "webp"}
        file_ext = (
            file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
        )

        if file_ext not in allowed_extensions:
            return jsonify(
                {
                    "success": False,
                    "message": "Invalid file type. Allowed: jpg, png, webp",
                }
            ), 400

        # Read file data
        file_data = file.read()

        # Check file size (max 10MB)
        file_size_mb = len(file_data) / (1024 * 1024)
        if file_size_mb > 10:
            return jsonify(
                {
                    "success": False,
                    "message": f"File too large: {file_size_mb:.2f}MB (max: 10MB)",
                }
            ), 400

        # Validate image
        validation = file_validator.validate_image(file_data, file.filename)
        if not validation.get("valid", False):
            return jsonify(
                {"success": False, "message": validation.get("error", "Invalid image")}
            ), 400

        # Process image to all 3 sizes
        processed_images = image_processor.process_avatar(file_data)

        if "error" in processed_images:
            return jsonify(
                {"success": False, "message": processed_images["error"]}
            ), 500

        # Get R2 paths for all sizes using user_id
        avatar_paths = r2_service.get_avatar_paths(user_id)

        # Delete old avatars if they exist
        for size, path in avatar_paths.items():
            if r2_service.file_exists(path):
                r2_service.delete_file(path)
                logger.info(f"Deleted old avatar: {path}")

        # Upload all sizes to R2
        uploaded_urls = {}
        for size, image_data in processed_images.items():
            path = avatar_paths[size]
            result = r2_service.upload_file(image_data, path, content_type="image/jpeg")
            if result.get("success"):
                uploaded_urls[size] = result.get("url")

        if not uploaded_urls:
            return jsonify(
                {"success": False, "message": "Failed to upload avatars"}
            ), 500

        # Update user avatar URLs in database
        from config.database import supabase

        supabase.table("users").update(
            {
                "avatar_small_url": uploaded_urls.get("small"),
                "avatar_medium_url": uploaded_urls.get("medium"),
                "avatar_large_url": uploaded_urls.get("large"),
                "profile_pic": uploaded_urls.get("medium"),
                "updated_at": datetime.utcnow().isoformat(),
            }
        ).eq("id", user_id).execute()

        logger.info(
            f"Avatar uploaded: user={user_id}, sizes={list(uploaded_urls.keys())}"
        )

        return jsonify(
            {
                "success": True,
                "message": "Avatar uploaded successfully",
                "data": {
                    "avatar_small_url": uploaded_urls.get("small"),
                    "avatar_medium_url": uploaded_urls.get("medium"),
                    "avatar_large_url": uploaded_urls.get("large"),
                    "user_id": user_id,
                },
            }
        ), 200

    except Exception as e:
        logger.error(f"Avatar upload error: {str(e)}")
        return jsonify({"success": False, "message": f"Upload failed: {str(e)}"}), 500
    finally:
        # Clean up temp files
        cleanup_temp_files(*temp_files)


# ============================================================================
# Cover Photo Upload - FIXED with proper JWT
# ============================================================================


@upload_bp.route("/cover", methods=["POST"])
@jwt_required()
def upload_cover():
    """
    Upload user cover photo
    POST /api/upload/cover
    Auth required (JWT)
    Accept: jpg, png, webp
    Max: 10MB
    Resize: 1920x1080
    """
    temp_files = []

    try:
        # Get user_id from JWT
        user_id = get_jwt_identity()

        if not user_id:
            return jsonify(
                {"success": False, "message": "Invalid token - user not found"}
            ), 401

        # Check if file is present
        if "file" not in request.files:
            return jsonify({"success": False, "message": "No file provided"}), 400

        file = request.files["file"]

        if file.filename == "":
            return jsonify({"success": False, "message": "No file selected"}), 400

        # Validate file type
        allowed_extensions = {"jpg", "jpeg", "png", "webp"}
        file_ext = (
            file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
        )

        if file_ext not in allowed_extensions:
            return jsonify(
                {
                    "success": False,
                    "message": "Invalid file type. Allowed: jpg, png, webp",
                }
            ), 400

        # Read file data
        file_data = file.read()

        # Check file size
        file_size_mb = len(file_data) / (1024 * 1024)
        if file_size_mb > 10:
            return jsonify(
                {
                    "success": False,
                    "message": f"File too large: {file_size_mb:.2f}MB (max: 10MB)",
                }
            ), 400

        # Process image - resize to cover size
        processed_data = image_processor.process_cover(file_data)

        if not processed_data:
            return jsonify(
                {"success": False, "message": "Image processing failed"}
            ), 500

        # Get R2 path
        r2_path = r2_service.get_cover_path(user_id)

        # Delete old cover if exists
        if r2_service.file_exists(r2_path):
            r2_service.delete_file(r2_path)
            logger.info(f"Deleted old cover: {r2_path}")

        # Upload to R2
        result = r2_service.upload_file(
            processed_data, r2_path, content_type="image/jpeg"
        )

        if not result.get("success"):
            return jsonify(
                {"success": False, "message": result.get("error", "Upload failed")}
            ), 500

        # Update user cover in database
        from config.database import supabase

        supabase.table("users").update(
            {
                "cover_photo": result.get("url"),
                "updated_at": datetime.utcnow().isoformat(),
            }
        ).eq("id", user_id).execute()

        logger.info(f"Cover uploaded: user={user_id}, url={result.get('url')}")

        return jsonify(
            {
                "success": True,
                "message": "Cover photo uploaded successfully",
                "data": {"cover_url": result.get("url"), "user_id": user_id},
            }
        ), 200

    except Exception as e:
        logger.error(f"Cover upload error: {str(e)}")
        return jsonify({"success": False, "message": f"Upload failed: {str(e)}"}), 500
    finally:
        cleanup_temp_files(*temp_files)


# ============================================================================
# Video Upload - FIXED with proper JWT
# ============================================================================


@upload_bp.route("/video", methods=["POST"])
@jwt_required()
def upload_video():
    """
    Upload user video with thumbnail generation
    POST /api/upload/video
    Auth required (JWT)
    Accept: mp4, mov, avi
    Max: 500MB
    Generates: thumbnail at 1 second mark
    """
    temp_files = []
    temp_video_path = None

    try:
        # Get user_id from JWT
        user_id = get_jwt_identity()

        if not user_id:
            return jsonify(
                {"success": False, "message": "Invalid token - user not found"}
            ), 401

        # Check if file is present
        if "file" not in request.files:
            return jsonify({"success": False, "message": "No video file provided"}), 400

        file = request.files["file"]

        if file.filename == "":
            return jsonify({"success": False, "message": "No file selected"}), 400

        # Validate file type
        allowed_extensions = {"mp4", "mov", "avi"}
        file_ext = (
            file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
        )

        if file_ext not in allowed_extensions:
            return jsonify(
                {
                    "success": False,
                    "message": "Invalid file type. Allowed: mp4, mov, avi",
                }
            ), 400

        # Save to temp file
        temp_video_path = save_temp_file(file)
        temp_files.append(temp_video_path)

        # Check file size
        file_size = os.path.getsize(temp_video_path)
        file_size_mb = file_size / (1024 * 1024)

        if file_size_mb > 500:
            return jsonify(
                {
                    "success": False,
                    "message": f"Video too large: {file_size_mb:.2f}MB (max: 500MB)",
                }
            ), 400

        # Get video info
        video_info = video_processor.get_video_info(temp_video_path)

        if "error" in video_info:
            return jsonify(
                {"success": False, "message": f"Invalid video: {video_info['error']}"}
            ), 400

        # Generate video UUID
        video_uuid = str(uuid.uuid4())

        # Get video paths
        video_paths = r2_service.get_video_paths(user_id, video_uuid)

        # Upload original video to R2
        original_result = r2_service.upload_file_from_path(
            temp_video_path, video_paths["original"]
        )

        if not original_result.get("success"):
            return jsonify(
                {
                    "success": False,
                    "message": f"Video upload failed: {original_result.get('error')}",
                }
            ), 500

        # Generate thumbnails
        thumbnail_dir = os.path.dirname(temp_video_path)
        thumbnail_results = video_processor.generate_thumbnails(
            temp_video_path, thumbnail_dir
        )

        # Upload thumbnails
        thumbnail_url = None
        thumbnail_small_url = None

        if thumbnail_results.get("full", {}).get("success"):
            thumb_path = video_paths["thumbnail"]
            thumb_result = r2_service.upload_file_from_path(
                thumbnail_results["full"]["path"], thumb_path
            )
            if thumb_result.get("success"):
                thumbnail_url = thumb_result.get("url")
                temp_files.append(thumbnail_results["full"]["path"])

        if thumbnail_results.get("small", {}).get("success"):
            thumb_small_path = video_paths["thumbnail_small"]
            thumb_small_result = r2_service.upload_file_from_path(
                thumbnail_results["small"]["path"], thumb_small_path
            )
            if thumb_small_result.get("success"):
                thumbnail_small_url = thumb_small_result.get("url")
                temp_files.append(thumbnail_results["small"]["path"])

        # Insert video record into database
        from config.database import supabase

        video_data = {
            "id": video_uuid,
            "user_id": user_id,
            "title": f"Video {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}",  # Default title
            "description": "",  # Empty description
            "video_url": original_result.get("url"),
            "thumbnail_url": thumbnail_url,
            "duration": video_info.get("duration", 0),
            "width": video_info.get("width", 0),
            "height": video_info.get("height", 0),
            "file_size": file_size,
            "status": "approved",
            "privacy": "public",
            "allow_comments": True,
            "allow_duet": True,
            "allow_stitch": True,
            "allow_download": True,
            "is_deleted": False,
            "language": "ne",
            "created_at": datetime.utcnow().isoformat(),
        }

        supabase.table("videos").insert(video_data).execute()

        logger.info(f"Video uploaded: video={video_uuid}, user={user_id}")

        return jsonify(
            {
                "success": True,
                "message": "Video uploaded successfully",
                "data": {
                    "video_id": video_uuid,
                    "video_url": original_result.get("url"),
                    "thumbnail_url": thumbnail_url,
                    "thumbnail_small_url": thumbnail_small_url,
                    "duration": video_info.get("duration", 0),
                    "width": video_info.get("width", 0),
                    "height": video_info.get("height", 0),
                },
            }
        ), 201

    except Exception as e:
        logger.error(f"Video upload error: {str(e)}")
        return jsonify({"success": False, "message": f"Upload failed: {str(e)}"}), 500
    finally:
        # Clean up temp files
        cleanup_temp_files(*temp_files)


# ============================================================================
# Delete Video
# ============================================================================


@upload_bp.route("/video/<video_uuid>", methods=["DELETE"])
@jwt_required()
def delete_video(video_uuid):
    """Delete user video"""
    try:
        user_id = get_jwt_identity()

        # Get video to check ownership
        from config.database import supabase

        video = supabase.table("videos").select("*").eq("id", video_uuid).execute()

        if not video.data:
            return jsonify({"success": False, "message": "Video not found"}), 404

        if video.data[0].get("user_id") != user_id:
            return jsonify(
                {"success": False, "message": "Not authorized to delete this video"}
            ), 403

        # Get video folder path
        folder_path = r2_service.get_video_folder_path(user_id, video_uuid)

        # Delete folder from R2
        result = r2_service.delete_folder(folder_path)

        if not result.get("success"):
            return jsonify(
                {"success": False, "message": result.get("error", "Delete failed")}
            ), 500

        # Delete from database
        supabase.table("videos").delete().eq("id", video_uuid).execute()

        logger.info(f"Video deleted: video={video_uuid}, user={user_id}")

        return jsonify(
            {
                "success": True,
                "message": "Video deleted successfully",
                "deleted_files": result.get("deleted_count", 0),
            }
        ), 200

    except Exception as e:
        logger.error(f"Video delete error: {str(e)}")
        return jsonify({"success": False, "message": f"Delete failed: {str(e)}"}), 500


# ============================================================================
# Health Check
# ============================================================================


@upload_bp.route("/health", methods=["GET"])
def upload_health():
    """Health check endpoint"""
    return jsonify(
        {
            "success": True,
            "data": {
                "status": "ok",
                "service": "upload",
                "r2_bucket": r2_service.bucket,
            },
        }
    ), 200


# ============================================================================
# Register Blueprint
# ============================================================================


def register_upload_routes(app):
    """Register upload routes with Flask app"""
    app.register_blueprint(upload_bp, url_prefix="/api/upload")
    logger.info("Upload routes registered")
