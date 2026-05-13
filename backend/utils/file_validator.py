"""
File Validator - File validation utilities for ARS Nepal app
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
    File validation utilities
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
    MAX_VIDEO_MB = 500
    MAX_IMAGE_MB = 10
    MAX_AUDIO_MB = 50
    MAX_JSON_MB = 1

    # Dangerous MIME types (executables, scripts, etc.)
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
        "application/x-executable",
        "application/x-ruby",
        "application/x-php",
    ]

    # File extension mappings for fallback
    VIDEO_EXTENSIONS = [".mp4", ".mov", ".avi", ".webm", ".mkv"]
    IMAGE_EXTENSIONS = [".jpg", ".jpeg", ".png", ".webp", ".gif"]
    AUDIO_EXTENSIONS = [".mp3", ".wav", ".aac", ".m4a", ".webm", ".ogg"]
    JSON_EXTENSIONS = [".json"]

    @staticmethod
    def get_mime_type(file_data):
        """
        Get MIME type of file data using python-magic

        Args:
            file_data: File data as bytes

        Returns:
            str: MIME type string
        """
        if MAGIC_AVAILABLE:
            try:
                mime = magic.from_buffer(file_data, mime=True)
                return mime
            except Exception as e:
                logger.error(f"MIME detection error: {str(e)}")
                return "application/octet-stream"
        else:
            # Fallback - return unknown
            return "application/octet-stream"

    @staticmethod
    def get_extension_from_filename(filename):
        """
        Get file extension from filename

        Args:
            filename: Original filename

        Returns:
            str: Extension with dot (e.g., '.jpg')
        """
        return os.path.splitext(filename)[1].lower()

    @staticmethod
    def is_safe_file(file_data):
        """
        Check if file is not dangerous (not executable, not script)

        Args:
            file_data: File data as bytes

        Returns:
            bool: True if safe, False if dangerous
        """
        mime = FileValidator.get_mime_type(file_data)

        # Check against dangerous types
        if mime in FileValidator.DANGEROUS_MIME_TYPES:
            logger.warning(f" Dangerous file type detected: {mime}")
            return False

        # Check for executable signatures
        # Common executable magic bytes
        executable_signatures = [
            b"\x7fELF",  # Linux executable
            b"MZ",  # Windows executable
            b"\xca\xfe\xba\xbe",  # Java/Mach-O
            b"\xfe\xed\xfa\xce",  # Mach-O
            b"\xfe\xed\xfa\xcf",  # Mach-O
        ]

        for sig in executable_signatures:
            if file_data.startswith(sig):
                logger.warning("Executable file signature detected")
                return False

        return True

    @staticmethod
    def validate_video(file_data, filename=None):
        """
        Validate video file

        Args:
            file_data: Video file data as bytes
            filename: Original filename (optional)

        Returns:
            dict with 'valid', 'error', 'mime_type', 'size_mb'
        """
        size_mb = len(file_data) / (1024 * 1024)

        # Check size
        if size_mb > FileValidator.MAX_VIDEO_MB:
            return {
                "valid": False,
                "error": f"Video file too large: {size_mb:.2f}MB (max: {FileValidator.MAX_VIDEO_MB}MB)",
                "mime_type": None,
                "size_mb": size_mb,
            }

        # Check MIME type
        mime = FileValidator.get_mime_type(file_data)

        if mime not in FileValidator.ALLOWED_VIDEO_TYPES:
            # Check extension as fallback
            if filename:
                ext = FileValidator.get_extension_from_filename(filename)
                if ext not in FileValidator.VIDEO_EXTENSIONS:
                    return {
                        "valid": False,
                        "error": f"Invalid video type: {mime} (allowed: mp4, mov, avi, webm)",
                        "mime_type": mime,
                        "size_mb": size_mb,
                    }

        # Check safety
        if not FileValidator.is_safe_file(file_data):
            return {
                "valid": False,
                "error": "File appears to be executable or dangerous",
                "mime_type": mime,
                "size_mb": size_mb,
            }

        return {"valid": True, "error": None, "mime_type": mime, "size_mb": size_mb}

    @staticmethod
    def validate_image(file_data, filename=None):
        """
        Validate image file

        Args:
            file_data: Image file data as bytes
            filename: Original filename (optional)

        Returns:
            dict with 'valid', 'error', 'mime_type', 'size_mb'
        """
        size_mb = len(file_data) / (1024 * 1024)

        # Check size
        if size_mb > FileValidator.MAX_IMAGE_MB:
            return {
                "valid": False,
                "error": f"Image file too large: {size_mb:.2f}MB (max: {FileValidator.MAX_IMAGE_MB}MB)",
                "mime_type": None,
                "size_mb": size_mb,
            }

        # Check MIME type
        mime = FileValidator.get_mime_type(file_data)

        if mime not in FileValidator.ALLOWED_IMAGE_TYPES:
            # Check extension as fallback
            if filename:
                ext = FileValidator.get_extension_from_filename(filename)
                if ext not in FileValidator.IMAGE_EXTENSIONS:
                    return {
                        "valid": False,
                        "error": f"Invalid image type: {mime} (allowed: jpg, png, webp)",
                        "mime_type": mime,
                        "size_mb": size_mb,
                    }

        # Check safety
        if not FileValidator.is_safe_file(file_data):
            return {
                "valid": False,
                "error": "File appears to be executable or dangerous",
                "mime_type": mime,
                "size_mb": size_mb,
            }

        return {"valid": True, "error": None, "mime_type": mime, "size_mb": size_mb}

    @staticmethod
    def validate_audio(file_data, filename=None):
        """
        Validate audio file

        Args:
            file_data: Audio file data as bytes
            filename: Original filename (optional)

        Returns:
            dict with 'valid', 'error', 'mime_type', 'size_mb'
        """
        size_mb = len(file_data) / (1024 * 1024)

        # Check size
        if size_mb > FileValidator.MAX_AUDIO_MB:
            return {
                "valid": False,
                "error": f"Audio file too large: {size_mb:.2f}MB (max: {FileValidator.MAX_AUDIO_MB}MB)",
                "mime_type": None,
                "size_mb": size_mb,
            }

        # Check MIME type
        mime = FileValidator.get_mime_type(file_data)

        if mime not in FileValidator.ALLOWED_AUDIO_TYPES:
            # Check extension as fallback
            if filename:
                ext = FileValidator.get_extension_from_filename(filename)
                if ext not in FileValidator.AUDIO_EXTENSIONS:
                    return {
                        "valid": False,
                        "error": f"Invalid audio type: {mime} (allowed: mp3, wav, aac)",
                        "mime_type": mime,
                        "size_mb": size_mb,
                    }

        # Check safety
        if not FileValidator.is_safe_file(file_data):
            return {
                "valid": False,
                "error": "File appears to be executable or dangerous",
                "mime_type": mime,
                "size_mb": size_mb,
            }

        return {"valid": True, "error": None, "mime_type": mime, "size_mb": size_mb}

    @staticmethod
    def validate_json(file_data, filename=None):
        """
        Validate JSON file

        Args:
            file_data: JSON file data as bytes
            filename: Original filename (optional)

        Returns:
            dict with 'valid', 'error', 'mime_type', 'size_mb'
        """
        size_mb = len(file_data) / (1024 * 1024)

        # Check size
        if size_mb > FileValidator.MAX_JSON_MB:
            return {
                "valid": False,
                "error": f"JSON file too large: {size_mb:.2f}MB (max: {FileValidator.MAX_JSON_MB}MB)",
                "mime_type": None,
                "size_mb": size_mb,
            }

        # Check MIME type
        mime = FileValidator.get_mime_type(file_data)

        if mime not in FileValidator.ALLOWED_JSON_TYPES:
            # Check extension as fallback
            if filename:
                ext = FileValidator.get_extension_from_filename(filename)
                if ext not in FileValidator.JSON_EXTENSIONS:
                    return {
                        "valid": False,
                        "error": f"Invalid JSON type: {mime}",
                        "mime_type": mime,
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
                "mime_type": mime,
                "size_mb": size_mb,
            }

        return {"valid": True, "error": None, "mime_type": mime, "size_mb": size_mb}

    @staticmethod
    def validate_file_type(file_data, allowed_types, filename=None):
        """
        Generic file type validation

        Args:
            file_data: File data as bytes
            allowed_types: List of allowed MIME types
            filename: Original filename (optional)

        Returns:
            dict with 'valid', 'error', 'mime_type'
        """
        mime = FileValidator.get_mime_type(file_data)

        if mime not in allowed_types:
            # Check extension as fallback
            if filename:
                ext = FileValidator.get_extension_from_filename(filename)
                extension_map = {
                    ".mp4": "video/mp4",
                    ".mov": "video/quicktime",
                    ".avi": "video/x-msvideo",
                    ".webm": "video/webm",
                    ".jpg": "image/jpeg",
                    ".jpeg": "image/jpeg",
                    ".png": "image/png",
                    ".webp": "image/webp",
                    ".gif": "image/gif",
                    ".mp3": "audio/mpeg",
                    ".wav": "audio/wav",
                    ".aac": "audio/aac",
                    ".json": "application/json",
                }

                if ext in extension_map:
                    mime = extension_map[ext]

        return {
            "valid": mime in allowed_types,
            "mime_type": mime,
            "error": None if mime in allowed_types else f"Invalid file type: {mime}",
        }

    @staticmethod
    def get_content_type_from_extension(filename):
        """
        Get content type from file extension

        Args:
            filename: Original filename

        Returns:
            str: MIME type
        """
        ext = FileValidator.get_extension_from_filename(filename)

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
