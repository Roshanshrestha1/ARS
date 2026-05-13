"""
Image Processor Service - Image processing with multiple sizes
Production-ready image processing for ARS Nepal TikTok clone app
"""

import io
import os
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


class ImageProcessorService:
    """
    Image processing service with multiple size generation
    Generates small, medium, large versions for avatars and thumbnails
    """

    # Size configurations
    AVATAR_SIZES = {"small": (50, 50), "medium": (150, 150), "large": (400, 400)}

    THUMBNAIL_SIZES = {"full": (720, 1280), "small": (180, 320)}

    COVER_SIZE = (1920, 1080)

    # Quality settings
    HIGH_QUALITY = 95
    MEDIUM_QUALITY = 85
    LOW_QUALITY = 75

    def __init__(self):
        self.pil_available = PIL_AVAILABLE

    def _convert_to_rgb(self, img):
        """Convert image to RGB mode (required for JPEG)"""
        if img.mode in ("RGBA", "LA", "P"):
            background = Image.new("RGB", img.size, (255, 255, 255))
            if img.mode == "P":
                img = img.convert("RGBA")
            if img.mode in ("RGBA", "LA"):
                background.paste(img, mask=img.split()[-1])
            return background
        elif img.mode != "RGB":
            return img.convert("RGB")
        return img

    def _resize_image(self, img, width, height, keep_aspect=True):
        """Resize image to specified dimensions"""
        if keep_aspect:
            img.thumbnail((width, height), Image.LANCZOS)
            return img
        else:
            return img.resize((width, height), Image.LANCZOS)

    def _save_jpeg(self, img, quality=85):
        """Save image as JPEG bytes"""
        output = io.BytesIO()
        img.save(output, format="JPEG", quality=quality, optimize=True)
        return output.getvalue()

    def _save_png(self, img, quality=85):
        """Save image as PNG bytes"""
        output = io.BytesIO()
        img.save(output, format="PNG", optimize=True)
        return output.getvalue()

    def process_image_data(self, file_data, target_size, keep_aspect=True, quality=85):
        """
        Process image data to specified size

        Args:
            file_data: Image data as bytes
            target_size: (width, height) tuple
            keep_aspect: Keep aspect ratio
            quality: JPEG quality (1-100)

        Returns:
            bytes: Processed image data
        """
        if not self.pil_available:
            logger.error("Pillow not available")
            return None

        try:
            img = Image.open(io.BytesIO(file_data))
            img = self._convert_to_rgb(img)
            img = self._resize_image(img, target_size[0], target_size[1], keep_aspect)
            return self._save_jpeg(img, quality)

        except Exception as e:
            logger.error(f"Image processing error: {str(e)}")
            return None

    def process_avatar(self, file_data):
        """
        Process avatar image to all 3 sizes

        Args:
            file_data: Original image data

        Returns:
            dict with 'small', 'medium', 'large' image bytes
        """
        if not self.pil_available:
            return {"error": "Pillow not available"}

        results = {}

        try:
            # Open and validate image
            img = Image.open(io.BytesIO(file_data))
            img = self._convert_to_rgb(img)

            # Generate each size
            for size_name, size in self.AVATAR_SIZES.items():
                # Create copy for processing
                img_copy = img.copy()

                # Resize with aspect ratio
                img_copy.thumbnail(size, Image.LANCZOS)

                # Save as JPEG
                results[size_name] = self._save_jpeg(img_copy, self.MEDIUM_QUALITY)

            return results

        except Exception as e:
            logger.error(f"Avatar processing error: {str(e)}")
            return {"error": str(e)}

    def process_thumbnail(self, file_data):
        """
        Process video thumbnail to all sizes

        Args:
            file_data: Original thumbnail data

        Returns:
            dict with 'full' and 'small' image bytes
        """
        if not self.pil_available:
            return {"error": "Pillow not available"}

        results = {}

        try:
            img = Image.open(io.BytesIO(file_data))
            img = self._convert_to_rgb(img)

            for size_name, size in self.THUMBNAIL_SIZES.items():
                img_copy = img.copy()
                img_copy.thumbnail(size, Image.LANCZOS)
                results[size_name] = self._save_jpeg(img_copy, self.LOW_QUALITY)

            return results

        except Exception as e:
            logger.error(f"Thumbnail processing error: {str(e)}")
            return {"error": str(e)}

    def process_cover(self, file_data):
        """
        Process cover photo

        Args:
            file_data: Original cover image data

        Returns:
            bytes: Processed cover image
        """
        if not self.pil_available:
            return None

        try:
            img = Image.open(io.BytesIO(file_data))
            img = self._convert_to_rgb(img)
            img.thumbnail(self.COVER_SIZE, Image.LANCZOS)
            return self._save_jpeg(img, self.MEDIUM_QUALITY)

        except Exception as e:
            logger.error(f"Cover processing error: {str(e)}")
            return None

    def create_square_thumbnail(self, file_data, size=400):
        """Create square thumbnail (center cropped)"""
        if not self.pil_available:
            return None

        try:
            img = Image.open(io.BytesIO(file_data))
            img = self._convert_to_rgb(img)
            img = ImageOps.fit(img, (size, size), centering=(0.5, 0.5))
            return self._save_jpeg(img, self.MEDIUM_QUALITY)

        except Exception as e:
            logger.error(f"Square thumbnail error: {str(e)}")
            return None

    def get_image_info(self, file_data):
        """Get image metadata"""
        if not self.pil_available:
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
                "size_mb": round(len(file_data) / (1024 * 1024), 2),
            }

        except Exception as e:
            logger.error(f"Image info error: {str(e)}")
            return {"success": False, "error": str(e)}

    def validate_image(self, file_data, max_size_mb=10):
        """Validate image file"""
        if not self.pil_available:
            return {"valid": False, "error": "Pillow not available"}

        # Check size
        size_mb = len(file_data) / (1024 * 1024)
        if size_mb > max_size_mb:
            return {
                "valid": False,
                "error": f"Image too large: {size_mb:.2f}MB (max: {max_size_mb}MB)",
            }

        # Check can open
        try:
            img = Image.open(io.BytesIO(file_data))
            img.verify()
        except Exception as e:
            return {"valid": False, "error": f"Invalid image: {str(e)}"}

        return {"valid": True, "size_mb": size_mb}

    def compress_image(self, file_data, quality=80):
        """Compress image without resizing"""
        if not self.pil_available:
            return file_data

        try:
            img = Image.open(io.BytesIO(file_data))
            img = self._convert_to_rgb(img)
            return self._save_jpeg(img, quality)

        except Exception as e:
            logger.error(f"Compression error: {str(e)}")
            return file_data

    def convert_to_jpg(self, file_data, quality=85):
        """Convert any image to JPEG"""
        if not self.pil_available:
            return file_data

        try:
            img = Image.open(io.BytesIO(file_data))
            img = self._convert_to_rgb(img)
            return self._save_jpeg(img, quality)

        except Exception as e:
            logger.error(f"JPG conversion error: {str(e)}")
            return file_data


# Singleton instance
image_processor = ImageProcessorService()
