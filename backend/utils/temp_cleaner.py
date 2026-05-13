"""
Temp Cleaner - Temporary file management utilities for ARS Nepal
Provides functions for saving and cleaning up temporary files during uploads
"""

import os
import uuid
import logging

logger = logging.getLogger(__name__)


def save_temp_file(file):
    """
    Save uploaded file to temporary location

    Args:
        file: File object from Flask request

    Returns:
        str: Path to temporary file
    """
    temp_dir = "/tmp"
    temp_filename = f"{uuid.uuid4()}_{file.filename}"
    temp_path = os.path.join(temp_dir, temp_filename)
    file.save(temp_path)
    logger.info(f"Saved temp file: {temp_path}")
    return temp_path


def delete_temp_file(path):
    """
    Delete a single temporary file

    Args:
        path: Path to file to delete
    """
    if path and os.path.exists(path):
        try:
            os.remove(path)
            logger.info(f"Deleted temp file: {path}")
        except Exception as e:
            logger.error(f"Failed to delete temp file {path}: {str(e)}")


def cleanup_temp_files(*paths):
    """
    Clean up multiple temporary files

    Args:
        *paths: Variable number of file paths to clean up
    """
    for path in paths:
        delete_temp_file(path)


def cleanup_temp_directory(dir_path):
    """
    Clean up an entire temporary directory

    Args:
        dir_path: Path to directory to clean up
    """
    if dir_path and os.path.exists(dir_path):
        try:
            import shutil

            shutil.rmtree(dir_path)
            logger.info(f"Deleted temp directory: {dir_path}")
        except Exception as e:
            logger.error(f"Failed to delete temp directory {dir_path}: {str(e)}")


def get_temp_dir():
    """
    Get the system's temporary directory

    Returns:
        str: Path to temp directory
    """
    return "/tmp"


def ensure_temp_dir():
    """
    Ensure temp directory exists

    Returns:
        str: Path to temp directory
    """
    temp_dir = get_temp_dir()
    if not os.path.exists(temp_dir):
        os.makedirs(temp_dir, exist_ok=True)
    return temp_dir
