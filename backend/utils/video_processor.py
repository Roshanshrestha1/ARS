"""
Video Processor - Video processing utilities for ARS Nepal app
Handles thumbnail generation, duration detection, and resolution extraction
"""

import os
import uuid
import tempfile
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# Try to import ffmpeg, handle if not available
try:
    import ffmpeg

    FFMPEG_AVAILABLE = True
except ImportError:
    FFMPEG_AVAILABLE = False
    logger.warning("ffmpeg-python not installed. Video processing will be limited.")


class VideoProcessor:
    """
    Video processing utilities using ffmpeg
    """

    @staticmethod
    def generate_thumbnail(video_path, output_path=None, timestamp=1):
        """
        Generate thumbnail from video at specified timestamp

        Args:
            video_path: Path to video file (local path or temp file)
            output_path: Output thumbnail path (optional, auto-generated if None)
            timestamp: Timestamp in seconds to capture frame (default: 1 second)

        Returns:
            dict with 'success', 'thumbnail_path', 'error'
        """
        if not FFMPEG_AVAILABLE:
            return {
                "success": False,
                "thumbnail_path": None,
                "error": "ffmpeg-python not installed",
            }

        try:
            if output_path is None:
                # Generate temp thumbnail path
                output_path = f"/tmp/{uuid.uuid4()}.jpg"

            # Ensure output directory exists
            os.makedirs(os.path.dirname(output_path), exist_ok=True)

            # Extract frame at specified timestamp
            (
                ffmpeg.input(video_path, ss=timestamp)
                .output(
                    output_path,
                    vframes=1,
                    format="image2",
                    vcodec="mjpeg",
                    **{"q:v": 2},  # High quality JPEG
                )
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True, quiet=True)
            )

            # Verify thumbnail was created
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                logger.info(f"Generated thumbnail: {output_path}")
                return {"success": True, "thumbnail_path": output_path, "error": None}
            else:
                return {
                    "success": False,
                    "thumbnail_path": None,
                    "error": "Thumbnail file not created",
                }

        except ffmpeg.Error as e:
            error_msg = f"ffmpeg error: {e.stderr.decode() if e.stderr else str(e)}"
            logger.error(f"Thumbnail generation failed: {error_msg}")
            return {"success": False, "thumbnail_path": None, "error": error_msg}
        except Exception as e:
            error_msg = f"Thumbnail generation error: {str(e)}"
            logger.error(error_msg)
            return {"success": False, "thumbnail_path": None, "error": error_msg}

    @staticmethod
    def generate_thumbnail_from_bytes(video_bytes, timestamp=1):
        """
        Generate thumbnail from video bytes

        Args:
            video_bytes: Video file as bytes
            timestamp: Timestamp in seconds to capture frame

        Returns:
            dict with 'success', 'thumbnail_bytes', 'error'
        """
        if not FFMPEG_AVAILABLE:
            return {
                "success": False,
                "thumbnail_bytes": None,
                "error": "ffmpeg-python not installed",
            }

        try:
            # Write video to temp file
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp_video:
                tmp_video.write(video_bytes)
                tmp_video_path = tmp_video.name

            # Generate thumbnail
            result = VideoProcessor.generate_thumbnail(
                tmp_video_path, timestamp=timestamp
            )

            # Read thumbnail if successful
            if result["success"]:
                with open(result["thumbnail_path"], "rb") as f:
                    thumbnail_bytes = f.read()

                # Clean up temp files
                os.unlink(tmp_video_path)
                os.unlink(result["thumbnail_path"])

                return {
                    "success": True,
                    "thumbnail_bytes": thumbnail_bytes,
                    "error": None,
                }
            else:
                # Clean up
                if os.path.exists(tmp_video_path):
                    os.unlink(tmp_video_path)
                return {
                    "success": False,
                    "thumbnail_bytes": None,
                    "error": result["error"],
                }

        except Exception as e:
            error_msg = f"Thumbnail generation from bytes error: {str(e)}"
            logger.error(error_msg)
            return {"success": False, "thumbnail_bytes": None, "error": error_msg}

    @staticmethod
    def get_duration(video_path):
        """
        Get video duration in seconds

        Args:
            video_path: Path to video file

        Returns:
            dict with 'success', 'duration', 'error'
        """
        if not FFMPEG_AVAILABLE:
            return {
                "success": False,
                "duration": None,
                "error": "ffmpeg-python not installed",
            }

        try:
            probe = ffmpeg.probe(video_path)
            duration = float(probe["format"]["duration"])

            logger.info(f"Video duration: {duration} seconds")

            return {"success": True, "duration": duration, "error": None}

        except ffmpeg.Error as e:
            error_msg = (
                f"ffmpeg probe error: {e.stderr.decode() if e.stderr else str(e)}"
            )
            logger.error(f"Duration detection failed: {error_msg}")
            return {"success": False, "duration": None, "error": error_msg}
        except Exception as e:
            error_msg = f"Duration detection error: {str(e)}"
            logger.error(error_msg)
            return {"success": False, "duration": None, "error": error_msg}

    @staticmethod
    def get_resolution(video_path):
        """
        Get video resolution (width, height)

        Args:
            video_path: Path to video file

        Returns:
            dict with 'success', 'width', 'height', 'error'
        """
        if not FFMPEG_AVAILABLE:
            return {
                "success": False,
                "width": None,
                "height": None,
                "error": "ffmpeg-python not installed",
            }

        try:
            probe = ffmpeg.probe(video_path)

            # Find video stream
            video_stream = None
            for stream in probe["streams"]:
                if stream["codec_type"] == "video":
                    video_stream = stream
                    break

            if not video_stream:
                return {
                    "success": False,
                    "width": None,
                    "height": None,
                    "error": "No video stream found",
                }

            width = int(video_stream["width"])
            height = int(video_stream["height"])

            logger.info(f"Video resolution: {width}x{height}")

            return {"success": True, "width": width, "height": height, "error": None}

        except ffmpeg.Error as e:
            error_msg = (
                f"ffmpeg probe error: {e.stderr.decode() if e.stderr else str(e)}"
            )
            logger.error(f"Resolution detection failed: {error_msg}")
            return {"success": False, "width": None, "height": None, "error": error_msg}
        except Exception as e:
            error_msg = f"Resolution detection error: {str(e)}"
            logger.error(error_msg)
            return {"success": False, "width": None, "height": None, "error": error_msg}

    @staticmethod
    def get_file_size_mb(file_path):
        """
        Get file size in megabytes

        Args:
            file_path: Path to file

        Returns:
            float: File size in MB
        """
        try:
            size_bytes = os.path.getsize(file_path)
            size_mb = size_bytes / (1024 * 1024)
            return size_mb
        except Exception as e:
            logger.error(f"File size error: {str(e)}")
            return 0

    @staticmethod
    def get_video_info(video_path):
        """
        Get comprehensive video information

        Args:
            video_path: Path to video file

        Returns:
            dict with video metadata
        """
        result = {
            "duration": None,
            "width": None,
            "height": None,
            "size_mb": None,
            "format": None,
            "codec": None,
        }

        if not FFMPEG_AVAILABLE:
            result["error"] = "ffmpeg-python not installed"
            return result

        try:
            # Get duration
            duration_result = VideoProcessor.get_duration(video_path)
            if duration_result["success"]:
                result["duration"] = duration_result["duration"]

            # Get resolution
            resolution_result = VideoProcessor.get_resolution(video_path)
            if resolution_result["success"]:
                result["width"] = resolution_result["width"]
                result["height"] = resolution_result["height"]

            # Get file size
            result["size_mb"] = VideoProcessor.get_file_size_mb(video_path)

            # Get format info from probe
            probe = ffmpeg.probe(video_path)
            result["format"] = probe["format"].get("format_name")

            # Get codec
            for stream in probe["streams"]:
                if stream["codec_type"] == "video":
                    result["codec"] = stream.get("codec_name")
                    break

            result["success"] = True

        except Exception as e:
            result["error"] = str(e)

        return result

    @staticmethod
    def validate_video_file(video_path, max_size_mb=500):
        """
        Validate video file

        Args:
            video_path: Path to video file
            max_size_mb: Maximum allowed size in MB

        Returns:
            dict with 'valid', 'error'
        """
        # Check file exists
        if not os.path.exists(video_path):
            return {"valid": False, "error": "Video file not found"}

        # Check file size
        size_mb = VideoProcessor.get_file_size_mb(video_path)
        if size_mb > max_size_mb:
            return {
                "valid": False,
                "error": f"Video file too large: {size_mb:.2f}MB (max: {max_size_mb}MB)",
            }

        # Check can probe video
        if FFMPEG_AVAILABLE:
            try:
                probe = ffmpeg.probe(video_path)
                # Check has video stream
                has_video = any(s["codec_type"] == "video" for s in probe["streams"])
                if not has_video:
                    return {"valid": False, "error": "No video stream found in file"}
            except Exception as e:
                return {"valid": False, "error": f"Invalid video file: {str(e)}"}

        return {"valid": True, "error": None}
