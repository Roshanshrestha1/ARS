"""
Video Processor Service - Video transcoding and processing pipeline
Production-ready video processing for ARS Nepal TikTok clone app
"""

import os
import uuid
import subprocess
import tempfile
import logging
import shutil
from datetime import datetime

logger = logging.getLogger(__name__)

# Try to import ffmpeg
try:
    import ffmpeg

    FFMPEG_AVAILABLE = True
except ImportError:
    FFMPEG_AVAILABLE = False
    logger.warning("ffmpeg-python not installed. Video processing will be limited.")


class VideoProcessorService:
    """
    Video processing service with transcoding to multiple qualities
    Generates 360p, 720p, 1080p versions plus thumbnails
    """

    # Quality settings for transcoding
    QUALITY_SETTINGS = {
        "360p": {
            "resolution": "640x360",
            "bitrate": "1000k",
            "audio_bitrate": "96k",
            "crf": 28,
        },
        "720p": {
            "resolution": "1280x720",
            "bitrate": "2500k",
            "audio_bitrate": "128k",
            "crf": 23,
        },
        "1080p": {
            "resolution": "1920x1080",
            "bitrate": "5000k",
            "audio_bitrate": "192k",
            "crf": 20,
        },
    }

    # Thumbnail settings
    THUMBNAIL_SETTINGS = {
        "full": {"width": 720, "height": 1280},
        "small": {"width": 180, "height": 320},
    }

    def __init__(self, temp_dir=None):
        self.temp_dir = temp_dir or tempfile.gettempdir()
        self.ffmpeg_available = FFMPEG_AVAILABLE

    def _run_ffmpeg(self, input_path, output_path, options):
        """Run ffmpeg command with options"""
        try:
            cmd = ["ffmpeg", "-i", input_path, "-y"]
            cmd.extend(options)
            cmd.append(output_path)

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600,  # 10 minute timeout
            )

            if result.returncode != 0:
                logger.error(f"FFmpeg failed: {result.stderr}")
                return False

            return os.path.exists(output_path) and os.path.getsize(output_path) > 0

        except subprocess.TimeoutExpired:
            logger.error(f"FFmpeg timeout for {input_path}")
            return False
        except Exception as e:
            logger.error(f"FFmpeg error: {str(e)}")
            return False

    def get_video_info(self, video_path):
        """Get video metadata (duration, resolution, size)"""
        if not self.ffmpeg_available:
            return {"error": "ffmpeg not available"}

        try:
            probe = ffmpeg.probe(video_path)

            # Find video stream
            video_stream = None
            audio_stream = None
            for stream in probe["streams"]:
                if stream["codec_type"] == "video" and not video_stream:
                    video_stream = stream
                elif stream["codec_type"] == "audio" and not audio_stream:
                    audio_stream = stream

            if not video_stream:
                return {"error": "No video stream found"}

            return {
                "success": True,
                "duration": float(probe["format"].get("duration", 0)),
                "width": int(video_stream.get("width", 0)),
                "height": int(video_stream.get("height", 0)),
                "codec": video_stream.get("codec_name"),
                "fps": self._parse_fps(video_stream.get("r_frame_rate")),
                "bitrate": int(probe["format"].get("bit_rate", 0)),
                "size_bytes": int(probe["format"].get("size", 0)),
                "size_mb": round(
                    int(probe["format"].get("size", 0)) / (1024 * 1024), 2
                ),
                "format": probe["format"].get("format_name"),
                "has_audio": audio_stream is not None,
            }

        except Exception as e:
            logger.error(f"Video probe error: {str(e)}")
            return {"error": str(e)}

    def _parse_fps(self, fps_str):
        """Parse FPS from fraction string"""
        if not fps_str:
            return 0
        try:
            if "/" in fps_str:
                num, den = fps_str.split("/")
                return round(int(num) / int(den), 2)
            return float(fps_str)
        except:
            return 0

    def generate_thumbnail(self, video_path, output_path, timestamp=1):
        """Generate thumbnail at specified timestamp"""
        if not self.ffmpeg_available:
            return {"success": False, "error": "ffmpeg not available"}

        try:
            (
                ffmpeg.input(video_path, ss=timestamp)
                .output(
                    output_path,
                    vframes=1,
                    format="image2",
                    vcodec="mjpeg",
                    **{"q:v": 2},
                )
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True, quiet=True)
            )

            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                return {
                    "success": True,
                    "path": output_path,
                    "size": os.path.getsize(output_path),
                }
            return {"success": False, "error": "Thumbnail not created"}

        except Exception as e:
            logger.error(f"Thumbnail generation error: {str(e)}")
            return {"success": False, "error": str(e)}

    def generate_thumbnails(self, video_path, output_dir):
        """Generate both full and small thumbnails"""
        results = {}

        # Generate full thumbnail
        full_path = os.path.join(output_dir, "thumbnail.jpg")
        result = self.generate_thumbnail(video_path, full_path)
        results["full"] = result

        # Generate small thumbnail
        small_path = os.path.join(output_dir, "thumbnail_small.jpg")
        if result["success"]:
            result_small = self._resize_image(full_path, small_path, 180, 320)
            results["small"] = result_small
        else:
            results["small"] = {"success": False, "error": "Full thumbnail failed"}

        return results

    def _resize_image(self, input_path, output_path, width, height):
        """Resize image using ffmpeg"""
        try:
            (
                ffmpeg.input(input_path)
                .filter("scale", width, height)
                .output(output_path, vframes=1, format="image2", vcodec="mjpeg")
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True, quiet=True)
            )

            if os.path.exists(output_path):
                return {
                    "success": True,
                    "path": output_path,
                    "size": os.path.getsize(output_path),
                }
            return {"success": False, "error": "Resize failed"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def transcode_video(self, input_path, output_path, quality):
        """
        Transcode video to specified quality

        Args:
            input_path: Input video path
            output_path: Output video path
            quality: '360p', '720p', or '1080p'

        Returns:
            dict with 'success', 'path', 'size'
        """
        if quality not in self.QUALITY_SETTINGS:
            return {"success": False, "error": f"Invalid quality: {quality}"}

        settings = self.QUALITY_SETTINGS[quality]

        options = [
            "-vf",
            f"scale={settings['resolution']}",
            "-c:v",
            "libx264",
            "-crf",
            str(settings["crf"]),
            "-preset",
            "fast",
            "-c:a",
            "aac",
            "-b:a",
            settings["audio_bitrate"],
            "-movflags",
            "+faststart",
            "-threads",
            "4",
        ]

        success = self._run_ffmpeg(input_path, output_path, options)

        if success:
            return {
                "success": True,
                "path": output_path,
                "size": os.path.getsize(output_path),
                "size_mb": round(os.path.getsize(output_path) / (1024 * 1024), 2),
            }

        return {"success": False, "error": "Transcode failed"}

    def transcode_to_all_qualities(self, input_path, output_dir):
        """
        Transcode video to all quality versions

        Returns:
            dict with paths and sizes for each quality
        """
        results = {}

        for quality in ["360p", "720p", "1080p"]:
            output_path = os.path.join(output_dir, f"{quality}.mp4")
            result = self.transcode_video(input_path, output_path, quality)
            results[quality] = result

            if not result["success"]:
                logger.error(f"Failed to transcode to {quality}")

        return results

    def process_video(self, video_path, video_uuid, user_uuid):
        """
        Complete video processing pipeline

        1. Get video info
        2. Generate thumbnails
        3. Transcode to all qualities
        4. Return all paths and URLs

        Args:
            video_path: Path to uploaded video
            video_uuid: Video UUID
            user_uuid: User UUID

        Returns:
            dict with processing results
        """
        temp_dir = os.path.join(self.temp_dir, f"video_processing_{video_uuid}")
        os.makedirs(temp_dir, exist_ok=True)

        try:
            # Step 1: Get video info
            logger.info(f"Processing video: {video_uuid}")
            video_info = self.get_video_info(video_path)

            if "error" in video_info:
                return {
                    "success": False,
                    "error": video_info["error"],
                    "stage": "probe",
                }

            # Step 2: Generate thumbnails
            logger.info("Generating thumbnails...")
            thumbnail_results = self.generate_thumbnails(video_path, temp_dir)

            # Step 3: Transcode to all qualities
            logger.info("Transcoding video...")
            transcode_results = self.transcode_to_all_qualities(video_path, temp_dir)

            # Check if at least one quality succeeded
            success_count = sum(
                1 for r in transcode_results.values() if r.get("success")
            )

            if success_count == 0:
                return {
                    "success": False,
                    "error": "All transcoding attempts failed",
                    "stage": "transcode",
                }

            # Return processing results
            return {
                "success": True,
                "video_info": video_info,
                "thumbnails": thumbnail_results,
                "transcodes": transcode_results,
                "temp_dir": temp_dir,
                "processed_qualities": [
                    q for q, r in transcode_results.items() if r.get("success")
                ],
            }

        except Exception as e:
            logger.error(f"Video processing error: {str(e)}")
            return {"success": False, "error": str(e), "stage": "unknown"}

    def cleanup_temp_files(self, temp_dir):
        """Clean up temporary processing files"""
        try:
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
                logger.info(f"Cleaned up temp directory: {temp_dir}")
                return {"success": True}
            return {"success": True, "message": "Directory does not exist"}
        except Exception as e:
            logger.error(f"Cleanup error: {str(e)}")
            return {"success": False, "error": str(e)}

    def validate_video(self, video_path, max_size_mb=500):
        """Validate video file"""
        if not os.path.exists(video_path):
            return {"valid": False, "error": "Video file not found"}

        size_mb = os.path.getsize(video_path) / (1024 * 1024)
        if size_mb > max_size_mb:
            return {
                "valid": False,
                "error": f"Video too large: {size_mb:.2f}MB (max: {max_size_mb}MB)",
            }

        if self.ffmpeg_available:
            try:
                probe = ffmpeg.probe(video_path)
                has_video = any(s["codec_type"] == "video" for s in probe["streams"])
                if not has_video:
                    return {"valid": False, "error": "No video stream found"}
            except Exception as e:
                return {"valid": False, "error": f"Invalid video: {str(e)}"}

        return {"valid": True, "size_mb": size_mb}


# Singleton instance
video_processor = VideoProcessorService()
