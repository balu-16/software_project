import os
from pathlib import Path
from typing import List

from core.config import settings
from core.logger import get_logger

logger = get_logger(__name__)


def is_allowed_extension(filepath: str) -> bool:
    ext = Path(filepath).suffix.lower()
    return ext in settings.ALLOWED_EXTENSIONS


def is_ignored_directory(dirpath: str) -> bool:
    parts = Path(dirpath).parts
    for part in parts:
        if part in settings.IGNORED_DIRS:
            return True
    return False


def is_within_size_limit(filepath: str) -> bool:
    try:
        size = os.path.getsize(filepath)
        return size <= settings.MAX_FILE_SIZE_BYTES
    except OSError:
        return False


def is_binary_file(filepath: str) -> bool:
    try:
        with open(filepath, "rb") as f:
            chunk = f.read(1024)
            if b"\x00" in chunk:
                return True
    except (OSError, IOError):
        return True
    return False


def filter_files(base_dir: str) -> List[str]:
    filtered = []
    for root, dirs, files in os.walk(base_dir):
        dirs[:] = [d for d in dirs if d not in settings.IGNORED_DIRS]

        rel_root = os.path.relpath(root, base_dir)
        if is_ignored_directory(rel_root):
            continue

        for filename in files:
            filepath = os.path.join(root, filename)
            rel_path = os.path.relpath(filepath, base_dir)

            if not is_allowed_extension(filename):
                continue
            if not is_within_size_limit(filepath):
                logger.info(
                    "Skipping oversized file",
                    extra={"extra_data": {"file": rel_path}},
                )
                continue
            if is_binary_file(filepath):
                continue

            filtered.append(filepath)

    logger.info(
        "File filtering complete",
        extra={"extra_data": {"total_files": len(filtered)}},
    )
    return filtered
