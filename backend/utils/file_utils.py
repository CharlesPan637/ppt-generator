"""
File utility functions for document handling.
"""

import uuid
import shutil
from pathlib import Path
from typing import Optional
from datetime import datetime
import logging

from config import settings

logger = logging.getLogger(__name__)


def generate_file_id() -> str:
    """Generate a unique file ID."""
    return str(uuid.uuid4())


def get_file_extension(filename: str) -> str:
    """
    Get file extension from filename.

    Args:
        filename: Name of the file

    Returns:
        Extension including the dot (e.g., '.docx')
    """
    return Path(filename).suffix.lower()


def validate_file_type(filename: str) -> bool:
    """
    Check if file type is supported.

    Args:
        filename: Name of the file

    Returns:
        True if file type is supported, False otherwise
    """
    extension = get_file_extension(filename)
    return extension in settings.SUPPORTED_FILE_TYPES


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent path traversal attacks.

    Args:
        filename: Original filename

    Returns:
        Sanitized filename
    """
    # Remove any path separators
    filename = Path(filename).name
    # Remove any potentially dangerous characters
    dangerous_chars = ['..', '/', '\\', '\x00']
    for char in dangerous_chars:
        filename = filename.replace(char, '')
    return filename


def save_uploaded_file(file_content: bytes, original_filename: str, file_id: str) -> Path:
    """
    Save uploaded file to disk.

    Args:
        file_content: File content as bytes
        original_filename: Original name of uploaded file
        file_id: Unique identifier for this file

    Returns:
        Path to saved file
    """
    # Sanitize filename
    safe_filename = sanitize_filename(original_filename)
    extension = get_file_extension(safe_filename)

    # Create filename with UUID
    filename = f"{file_id}{extension}"
    file_path = settings.UPLOAD_DIR / filename

    # Save file
    with open(file_path, 'wb') as f:
        f.write(file_content)

    logger.info(f"Saved uploaded file: {filename} ({len(file_content) / 1024 / 1024:.2f} MB)")
    return file_path


def get_file_size_mb(file_path: Path) -> float:
    """
    Get file size in megabytes.

    Args:
        file_path: Path to file

    Returns:
        Size in MB
    """
    size_bytes = file_path.stat().st_size
    return size_bytes / (1024 * 1024)


def delete_file(file_path: Path) -> bool:
    """
    Delete a file safely.

    Args:
        file_path: Path to file to delete

    Returns:
        True if deleted successfully, False otherwise
    """
    try:
        if file_path.exists():
            file_path.unlink()
            logger.info(f"Deleted file: {file_path}")
            return True
        return False
    except Exception as e:
        logger.error(f"Error deleting file {file_path}: {e}")
        return False


def cleanup_old_files(directory: Path, max_age_days: int = 7) -> int:
    """
    Delete files older than specified days.

    Args:
        directory: Directory to clean
        max_age_days: Maximum age of files to keep

    Returns:
        Number of files deleted
    """
    count = 0
    now = datetime.now().timestamp()
    max_age_seconds = max_age_days * 24 * 60 * 60

    try:
        for file_path in directory.iterdir():
            if file_path.is_file():
                age = now - file_path.stat().st_mtime
                if age > max_age_seconds:
                    delete_file(file_path)
                    count += 1
        logger.info(f"Cleaned up {count} old files from {directory}")
        return count
    except Exception as e:
        logger.error(f"Error cleaning up directory {directory}: {e}")
        return count


def get_output_path(generation_id: str) -> Path:
    """
    Get output path for generated presentation.

    Args:
        generation_id: Unique generation identifier

    Returns:
        Path where presentation should be saved
    """
    filename = f"{generation_id}.pptx"
    return settings.OUTPUT_DIR / filename


def file_exists(file_path: Path) -> bool:
    """Check if file exists."""
    return file_path.exists() and file_path.is_file()
