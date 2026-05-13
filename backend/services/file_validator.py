"""
File Validator - File validation service for ARS Nepal app
Validates file types, sizes, and checks for malicious content
"""

import os
import logging

logger = logging.getLogger(__name__)

# Try to import python-magic for MIME type detection
try:
    import magic

    MAGIC_AVAILABLE = True
except ImportError:
    MAGIC_AVAILABLE = False
    logger.warning("python-magic not installed. Using extension-based validation.")


class FileValidator:
    """
    File validation service with security checks
    Validates MIME types, file sizes, and detects dangerous files
    """

    # Allowed MIME types
    ALLOWED_VIDEO_TYPES = [
        "video/mp4",
        "video/quicktime",
        "video/x-msvideo",
        "video/x-matroska",
        "video/webm",
    ]

    ALLOWED_IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp", "image/gif"]

    ALLOWED_AUDIO_TYPES = [
        "audio/mpeg",
        "audio/wav",
        "audio/aac",
        "audio/mp4",
        "audio/webm",
        "audio/ogg",
    ]

    ALLOWED_JSON_TYPES = ["application/json", "text/plain"]

    # Maximum file sizes (in MB)
    MAX_VIDEO_MB = int(os.getenv("MAX_VIDEO_SIZE_MB", 500))
    MAX_IMAGE_MB = int(os.getenv("MAX_IMAGE_SIZE_MB", 10))
    MAX_AUDIO_MB = int(os.getenv("MAX_AUDIO_SIZE_MB", 50))
    MAX_JSON_MB = 1

    # Dangerous MIME types
    DANGEROUS_MIME_TYPES = [
        "application/x-executable",
        "application/x-sh",
        "application/x-shellscript",
        "application/x-python",
        "application/x-msdownload",
        "application/x-msdos-program",
        "application/x-bytecode.python",
        "text/x-python",
        "text/x-shellscript",
        "application/elf",
        "application/x-ruby",
        "application/x-php",
    ]

    # File extension mappings
    VIDEO_EXTENSIONS = [".mp4", ".mov", ".avi", ".webm", ".mkv"]
    IMAGE_EXTENSIONS = [".jpg", ".jpeg", ".png", ".webp", ".gif"]
    AUDIO_EXTENSIONS = [".mp3", ".wav", ".aac", ".m4a", ".webm", ".ogg"]
    JSON_EXTENSIONS = [".json"]

    @staticmethod
    def get_mime_type(file_data):
        """Get MIME type of file data"""
        if MAGIC_AVAILABLE:
            try:
                return magic.from_buffer(file_data, mime=True)
            except Exception as e:
                logger.error(f"MIME detection error: {str(e)}")
                return "application/octet-stream"
        return "application/octet-stream"

    @staticmethod
    def get_extension(filename):
        """Get file extension"""
        return os.path.splitext(filename)[1].lower()

    @staticmethod
    def is_safe_file(file_data):
        """Check if file is not dangerous"""
        mime = FileValidator.get_mime_type(file_data)

        if mime in FileValidator.DANGEROUS_MIME_TYPES:
            logger.warning(f"Dangerous file type: {mime}")
            return False

        # Check executable signatures
        executable_signatures = [
            b"\x7fELF",
            b"MZ",
            b"\xca\xfe\xba\xbe",
            b"\xfe\xed\xfa\xce",
            b"\xfe\xed\xfa\xcf",
        ]

        for sig in executable_signatures:
            if file_data.startswith(sig):
                logger.warning("Executable signature detected")
                return False

        return True

    @staticmethod
    def validate_video(file_data, filename=None):
        """Validate video file"""
        size_mb = len(file_data) / (1024 * 1024)

        # Check size
        if size_mb > FileValidator.MAX_VIDEO_MB:
            return {
                "valid": False,
                "error": f"Video too large: {size_mb:.2f}MB (max: {FileValidator.MAX_VIDEO_MB}MB)",
                "size_mb": size_mb,
            }

        # Check MIME type
        mime = FileValidator.get_mime_type(file_data)

        if mime not in FileValidator.ALLOWED_VIDEO_TYPES:
            if filename:
                ext = FileValidator.get_extension(filename)
                if ext not in FileValidator.VIDEO_EXTENSIONS:
                    return {
                        "valid": False,
                        "error": f"Invalid video type: {mime}",
                        "size_mb": size_mb,
                    }

        # Check safety
        if not FileValidator.is_safe_file(file_data):
            return {
                "valid": False,
                "error": "File appears to be dangerous",
                "size_mb": size_mb,
            }

        return {"valid": True, "error": None, "mime_type": mime, "size_mb": size_mb}

    @staticmethod
    def validate_image(file_data, filename=None):
        """Validate image file"""
        size_mb = len(file_data) / (1024 * 1024)

        if size_mb > FileValidator.MAX_IMAGE_MB:
            return {
                "valid": False,
                "error": f"Image too large: {size_mb:.2f}MB (max: {FileValidator.MAX_IMAGE_MB}MB)",
                "size_mb": size_mb,
            }

        mime = FileValidator.get_mime_type(file_data)

        if mime not in FileValidator.ALLOWED_IMAGE_TYPES:
            if filename:
                ext = FileValidator.get_extension(filename)
                if ext not in FileValidator.IMAGE_EXTENSIONS:
                    return {
                        "valid": False,
                        "error": f"Invalid image type: {mime}",
                        "size_mb": size_mb,
                    }

        if not FileValidator.is_safe_file(file_data):
            return {
                "valid": False,
                "error": "File appears to be dangerous",
                "size_mb": size_mb,
            }

        return {"valid": True, "error": None, "mime_type": mime, "size_mb": size_mb}

    @staticmethod
    def validate_audio(file_data, filename=None):
        """Validate audio file"""
        size_mb = len(file_data) / (1024 * 1024)

        if size_mb > FileValidator.MAX_AUDIO_MB:
            return {
                "valid": False,
                "error": f"Audio too large: {size_mb:.2f}MB (max: {FileValidator.MAX_AUDIO_MB}MB)",
                "size_mb": size_mb,
            }

        mime = FileValidator.get_mime_type(file_data)

        if mime not in FileValidator.ALLOWED_AUDIO_TYPES:
            if filename:
                ext = FileValidator.get_extension(filename)
                if ext not in FileValidator.AUDIO_EXTENSIONS:
                    return {
                        "valid": False,
                        "error": f"Invalid audio type: {mime}",
                        "size_mb": size_mb,
                    }

        if not FileValidator.is_safe_file(file_data):
            return {
                "valid": False,
                "error": "File appears to be dangerous",
                "size_mb": size_mb,
            }

        return {"valid": True, "error": None, "mime_type": mime, "size_mb": size_mb}

    @staticmethod
    def validate_json(file_data, filename=None):
        """Validate JSON file"""
        size_mb = len(file_data) / (1024 * 1024)

        if size_mb > FileValidator.MAX_JSON_MB:
            return {
                "valid": False,
                "error": f"JSON too large: {size_mb:.2f}MB",
                "size_mb": size_mb,
            }

        mime = FileValidator.get_mime_type(file_data)

        if mime not in FileValidator.ALLOWED_JSON_TYPES:
            if filename:
                ext = FileValidator.get_extension(filename)
                if ext not in FileValidator.JSON_EXTENSIONS:
                    return {
                        "valid": False,
                        "error": f"Invalid JSON type: {mime}",
                        "size_mb": size_mb,
                    }

        # Try to parse JSON
        try:
            import json

            json.loads(file_data.decode("utf-8"))
        except Exception as e:
            return {
                "valid": False,
                "error": f"Invalid JSON: {str(e)}",
                "size_mb": size_mb,
            }

        return {"valid": True, "error": None, "mime_type": mime, "size_mb": size_mb}

    @staticmethod
    def get_content_type(filename):
        """Get content type from filename extension"""
        ext = FileValidator.get_extension(filename)

        content_type_map = {
            ".mp4": "video/mp4",
            ".mov": "video/quicktime",
            ".avi": "video/x-msvideo",
            ".webm": "video/webm",
            ".mkv": "video/x-matroska",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".webp": "image/webp",
            ".gif": "image/gif",
            ".mp3": "audio/mpeg",
            ".wav": "audio/wav",
            ".aac": "audio/aac",
            ".m4a": "audio/mp4",
            ".ogg": "audio/ogg",
            ".json": "application/json",
        }

        return content_type_map.get(ext, "application/octet-stream")


# Singleton instance
file_validator = FileValidator()
