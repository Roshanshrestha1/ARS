"""
Job Queue - Background job processing for ARS Nepal app
Handles video transcoding, notifications, and cleanup jobs
"""

import os
import uuid
import logging
import threading
import queue
import tempfile
from datetime import datetime
from functools import wraps

logger = logging.getLogger(__name__)


class JobQueue:
    """
    Background job queue using threading
    Handles video processing, notifications, and cleanup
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
        self.job_queue = queue.Queue()
        self.worker_thread = None
        self.running = False
        self.max_workers = int(os.getenv("MAX_JOB_WORKERS", 2))

        # Start worker thread
        self._start_worker()

        logger.info(f"Job queue initialized with {self.max_workers} workers")

    def _start_worker(self):
        """Start background worker thread"""
        if self.running:
            return

        self.running = True
        self.worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
        self.worker_thread.start()

    def _worker_loop(self):
        """Main worker loop"""
        while self.running:
            try:
                job = self.job_queue.get(timeout=1)
                self._process_job(job)
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Worker loop error: {str(e)}")

    def _process_job(self, job):
        """Process a single job"""
        job_type = job.get("type")
        job_id = job.get("id")

        logger.info(f"Processing job: {job_type} ({job_id})")

        try:
            if job_type == "video_transcode":
                self._process_video_transcode(job)
            elif job_type == "thumbnail_generate":
                self._process_thumbnail(job)
            elif job_type == "notification":
                self._process_notification(job)
            elif job_type == "cleanup":
                self._process_cleanup(job)
            elif job_type == "analytics":
                self._process_analytics(job)
            else:
                logger.warning(f"Unknown job type: {job_type}")

        except Exception as e:
            logger.error(f"Job processing error: {str(e)}")
            self._handle_job_failure(job, str(e))

    def _process_video_transcode(self, job):
        """Process video transcoding job"""
        from services.r2_service import r2_service
        from services.video_processor_service import video_processor

        video_path = job.get("video_path")
        video_uuid = job.get("video_uuid")
        user_uuid = job.get("user_uuid")
        callback_url = job.get("callback_url")

        # Process video
        result = video_processor.process_video(video_path, video_uuid, user_uuid)

        if result["success"]:
            # Upload transcoded versions to R2
            temp_dir = result["temp_dir"]

            # Upload thumbnails
            for thumb_type, thumb_data in result["thumbnails"].items():
                if thumb_data.get("success"):
                    r2_path = r2_service.get_video_paths(user_uuid, video_uuid)[
                        thumb_type
                    ]
                    r2_service.upload_file_from_path(thumb_data["path"], r2_path)

            # Upload transcoded videos
            for quality, trans_data in result["transcodes"].items():
                if trans_data.get("success"):
                    r2_path = r2_service.get_video_paths(user_uuid, video_uuid)[quality]
                    r2_service.upload_file_from_path(trans_data["path"], r2_path)

            # Update database with URLs
            # This would call database update function

            # Clean up temp files
            video_processor.cleanup_temp_files(temp_dir)

            logger.info(f"Video transcode completed: {video_uuid}")
        else:
            logger.error(f"Video transcode failed: {result.get('error')}")

    def _process_thumbnail(self, job):
        """Process thumbnail generation job"""
        from services.r2_service import r2_service
        from services.video_processor_service import video_processor

        video_path = job.get("video_path")
        user_uuid = job.get("user_uuid")
        video_uuid = job.get("video_uuid")

        result = video_processor.generate_thumbnails(video_path, tempfile.gettempdir())

        # Upload thumbnails to R2
        if result["full"].get("success"):
            r2_path = r2_service.get_video_paths(user_uuid, video_uuid)["thumbnail"]
            r2_service.upload_file_from_path(result["full"]["path"], r2_path)

        if result["small"].get("success"):
            r2_path = r2_service.get_video_paths(user_uuid, video_uuid)[
                "thumbnail_small"
            ]
            r2_service.upload_file_from_path(result["small"]["path"], r2_path)

    def _process_notification(self, job):
        """Process notification job"""
        # This would send push notifications
        logger.info(f"Notification job: {job.get('user_id')} - {job.get('message')}")

    def _process_cleanup(self, job):
        """Process cleanup job"""
        from services.cleanup_service import cleanup_service
        from services.r2_service import r2_service

        cleanup_type = job.get("cleanup_type")

        if cleanup_type == "temp_files":
            cleanup_service.cleanup_temp_files()
        elif cleanup_type == "failed_uploads":
            cleanup_service.cleanup_failed_uploads(r2_service)

    def _process_analytics(self, job):
        """Process analytics update job"""
        # This would update analytics counts
        logger.info(f"Analytics job: {job.get('video_id')}")

    def _handle_job_failure(self, job, error):
        """Handle job failure"""
        job_type = job.get("type")
        job_id = job.get("id")

        logger.error(f"Job failed: {job_type} ({job_id}) - {error}")

        # Could implement retry logic here

    # ==================== PUBLIC METHODS ====================

    def enqueue(self, job_type, job_data):
        """Add job to queue"""
        job = {
            "id": str(uuid.uuid4()),
            "type": job_type,
            "data": job_data,
            "created_at": datetime.now().isoformat(),
            "status": "queued",
        }

        self.job_queue.put(job)
        logger.info(f"Job enqueued: {job_type} ({job['id']})")

        return job["id"]

    def enqueue_video_transcode(
        self, video_path, video_uuid, user_uuid, callback_url=None
    ):
        """Enqueue video transcoding job"""
        return self.enqueue(
            "video_transcode",
            {
                "video_path": video_path,
                "video_uuid": video_uuid,
                "user_uuid": user_uuid,
                "callback_url": callback_url,
            },
        )

    def enqueue_thumbnail(self, video_path, user_uuid, video_uuid):
        """Enqueue thumbnail generation job"""
        return self.enqueue(
            "thumbnail_generate",
            {
                "video_path": video_path,
                "user_uuid": user_uuid,
                "video_uuid": video_uuid,
            },
        )

    def enqueue_notification(self, user_id, message, notification_type="system"):
        """Enqueue notification job"""
        return self.enqueue(
            "notification",
            {"user_id": user_id, "message": message, "type": notification_type},
        )

    def enqueue_cleanup(self, cleanup_type="temp_files"):
        """Enqueue cleanup job"""
        return self.enqueue("cleanup", {"cleanup_type": cleanup_type})

    def enqueue_analytics_update(self, video_id, action):
        """Enqueue analytics update job"""
        return self.enqueue("analytics", {"video_id": video_id, "action": action})

    def get_queue_size(self):
        """Get current queue size"""
        return self.job_queue.qsize()

    def stop(self):
        """Stop job queue"""
        self.running = False
        if self.worker_thread:
            self.worker_thread.join(timeout=5)
        logger.info("Job queue stopped")


# Singleton instance
job_queue = JobQueue()


# ==================== DECORATOR FOR BACKGROUND JOBS ====================


def run_in_background(queue_instance=None):
    """Decorator to run function as background job"""

    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            q = queue_instance or job_queue
            job_id = q.enqueue(f.__name__, {"args": args, "kwargs": kwargs})
            return {"job_id": job_id, "status": "queued"}

        return wrapper

    return decorator
