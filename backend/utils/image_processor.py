"""
Image Processor - Image processing utilities for ARS Nepal app
Handles resizing, compression, and format conversion
"""

import io
import logging
from PIL import Image, ImageOps

logger = logging.getLogger(__name__)

# Check Pillow availability
try:
    from PIL import Image

    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    logger.warning("Pillow not installed. Image processing will be limited.")


class ImageProcessor:
    """
    Image processing utilities using Pillow
    """

    # Quality settings
    HIGH_QUALITY = 95
    MEDIUM_QUALITY = 85
    LOW_QUALITY = 75

    # Standard sizes
    AVATAR_SIZE = (400, 400)
    COVER_SIZE = (1920, 1080)
    THUMBNAIL_SIZE = (720, 1280)

    @staticmethod
    def resize_and_compress(
        file_data, width, height, quality=85, keep_aspect_ratio=False
    ):
        """
        Resize and compress image to specified dimensions

        Args:
            file_data: Image data as bytes
            width: Target width
            height: Target height
            quality: JPEG quality (1-100)
            keep_aspect_ratio: If True, maintain aspect ratio with padding

        Returns:
            bytes: Processed image data, or None on error
        """
        if not PIL_AVAILABLE:
            logger.error("Pillow not available")
            return None

        try:
            img = Image.open(io.BytesIO(file_data))

            # Convert to RGB if necessary
            if img.mode in ("RGBA", "LA", "P"):
                # Create white background for transparency
                background = Image.new("RGB", img.size, (255, 255, 255))
                if img.mode == "P":
                    img = img.convert("RGBA")
                background.paste(
                    img, mask=img.split()[-1] if img.mode in ("RGBA", "LA") else None
                )
                img = background
            elif img.mode != "RGB":
                img = img.convert("RGB")

            # Resize
            if keep_aspect_ratio:
                # Use thumbnail to resize while maintaining aspect
                img.thumbnail((width, height), Image.LANCZOS)
            else:
                # Exact resize
                img = img.resize((width, height), Image.LANCZOS)

            # Compress
            output = io.BytesIO()
            img.save(output, format="JPEG", quality=quality, optimize=True)

            return output.getvalue()

        except Exception as e:
            logger.error(f"Image resize error: {str(e)}")
            return None

    @staticmethod
    def resize_avatar(file_data, quality=85):
        """
        Resize image to avatar size (400x400)

        Args:
            file_data: Image data as bytes
            quality: JPEG quality

        Returns:
            bytes: Processed image data
        """
        return ImageProcessor.resize_and_compress(
            file_data,
            ImageProcessor.AVATAR_SIZE[0],
            ImageProcessor.AVATAR_SIZE[1],
            quality=quality,
            keep_aspect_ratio=True,
        )

    @staticmethod
    def resize_cover(file_data, quality=85):
        """
        Resize image to cover size (1920x1080)

        Args:
            file_data: Image data as bytes
            quality: JPEG quality

        Returns:
            bytes: Processed image data
        """
        return ImageProcessor.resize_and_compress(
            file_data,
            ImageProcessor.COVER_SIZE[0],
            ImageProcessor.COVER_SIZE[1],
            quality=quality,
            keep_aspect_ratio=True,
        )

    @staticmethod
    def resize_thumbnail(file_data, quality=80):
        """
        Resize image to thumbnail size (720x1280)

        Args:
            file_data: Image data as bytes
            quality: JPEG quality

        Returns:
            bytes: Processed image data
        """
        return ImageProcessor.resize_and_compress(
            file_data,
            ImageProcessor.THUMBNAIL_SIZE[0],
            ImageProcessor.THUMBNAIL_SIZE[1],
            quality=quality,
            keep_aspect_ratio=True,
        )

    @staticmethod
    def compress_only(file_data, quality=80):
        """
        Compress image without resizing

        Args:
            file_data: Image data as bytes
            quality: JPEG quality

        Returns:
            bytes: Compressed image data
        """
        if not PIL_AVAILABLE:
            return file_data

        try:
            img = Image.open(io.BytesIO(file_data))

            # Convert to RGB if necessary
            if img.mode != "RGB":
                img = img.convert("RGB")

            # Compress
            output = io.BytesIO()
            img.save(output, format="JPEG", quality=quality, optimize=True)

            return output.getvalue()

        except Exception as e:
            logger.error(f"Image compression error: {str(e)}")
            return file_data

    @staticmethod
    def create_thumbnail_square(file_data, size=400, quality=80):
        """
        Create square thumbnail from image (center cropped)

        Args:
            file_data: Image data as bytes
            size: Square dimension
            quality: JPEG quality

        Returns:
            bytes: Square thumbnail
        """
        if not PIL_AVAILABLE:
            return file_data

        try:
            img = Image.open(io.BytesIO(file_data))

            # Convert to RGB if necessary
            if img.mode != "RGB":
                img = img.convert("RGB")

            # Create square thumbnail with center crop
            img = ImageOps.fit(img, (size, size), centering=(0.5, 0.5))

            # Compress
            output = io.BytesIO()
            img.save(output, format="JPEG", quality=quality, optimize=True)

            return output.getvalue()

        except Exception as e:
            logger.error(f"Square thumbnail error: {str(e)}")
            return file_data

    @staticmethod
    def get_image_info(file_data):
        """
        Get image information

        Args:
            file_data: Image data as bytes

        Returns:
            dict with image metadata
        """
        if not PIL_AVAILABLE:
            return {"error": "Pillow not available"}

        try:
            img = Image.open(io.BytesIO(file_data))

            return {
                "success": True,
                "width": img.width,
                "height": img.height,
                "format": img.format,
                "mode": img.mode,
                "size_bytes": len(file_data),
            }

        except Exception as e:
            logger.error(f"Image info error: {str(e)}")
            return {"success": False, "error": str(e)}

    @staticmethod
    def validate_image(file_data, max_size_mb=10):
        """
        Validate image file

        Args:
            file_data: Image data as bytes
            max_size_mb: Maximum allowed size in MB

        Returns:
            dict with 'valid', 'error'
        """
        if not PIL_AVAILABLE:
            return {"valid": False, "error": "Pillow not available"}

        # Check size
        size_mb = len(file_data) / (1024 * 1024)
        if size_mb > max_size_mb:
            return {
                "valid": False,
                "error": f"Image too large: {size_mb:.2f}MB (max: {max_size_mb}MB)",
            }

        # Check can open image
        try:
            img = Image.open(io.BytesIO(file_data))
            img.verify()
        except Exception as e:
            return {"valid": False, "error": f"Invalid image: {str(e)}"}

        return {"valid": True, "error": None}

    @staticmethod
    def convert_to_jpg(file_data, quality=85):
        """
        Convert image to JPEG format

        Args:
            file_data: Image data as bytes
            quality: JPEG quality

        Returns:
            bytes: JPEG image data
        """
        if not PIL_AVAILABLE:
            return file_data

        try:
            img = Image.open(io.BytesIO(file_data))

            # Convert to RGB if necessary (JPEG doesn't support transparency)
            if img.mode in ("RGBA", "LA", "P"):
                background = Image.new("RGB", img.size, (255, 255, 255))
                if img.mode == "P":
                    img = img.convert("RGBA")
                background.paste(
                    img, mask=img.split()[-1] if img.mode in ("RGBA", "LA") else None
                )
                img = background
            elif img.mode != "RGB":
                img = img.convert("RGB")

            # Convert to JPEG
            output = io.BytesIO()
            img.save(output, format="JPEG", quality=quality, optimize=True)

            return output.getvalue()

        except Exception as e:
            logger.error(f"JPG conversion error: {str(e)}")
            return file_data

    @staticmethod
    def resize_to_fit(file_data, max_width, max_height, quality=85):
        """
        Resize image to fit within max dimensions while maintaining aspect ratio

        Args:
            file_data: Image data as bytes
            max_width: Maximum width
            max_height: Maximum height
            quality: JPEG quality

        Returns:
            bytes: Resized image data
        """
        if not PIL_AVAILABLE:
            return file_data

        try:
            img = Image.open(io.BytesIO(file_data))

            # Convert to RGB if necessary
            if img.mode != "RGB":
                img = img.convert("RGB")

            # Calculate new size while maintaining aspect ratio
            img.thumbnail((max_width, max_height), Image.LANCZOS)

            # Compress
            output = io.BytesIO()
            img.save(output, format="JPEG", quality=quality, optimize=True)

            return output.getvalue()

        except Exception as e:
            logger.error(f"Resize to fit error: {str(e)}")
            return file_data
