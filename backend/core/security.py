import os
import zipfile
from pathlib import Path

from core.logger import get_logger

logger = get_logger(__name__)


def is_safe_path(base_dir: str, target_path: str) -> bool:
    abs_base = os.path.realpath(base_dir)
    abs_target = os.path.realpath(target_path)
    return abs_target.startswith(abs_base + os.sep) or abs_target == abs_base


def validate_zip_entry(base_dir: str, entry_name: str) -> bool:
    target_path = os.path.join(base_dir, entry_name)
    if not is_safe_path(base_dir, target_path):
        logger.warning(
            "Zip slip attempt detected",
            extra={"extra_data": {"entry": entry_name}},
        )
        return False
    return True


def has_nested_archives(zip_path: str) -> bool:
    archive_extensions = {".zip", ".tar", ".gz", ".bz2", ".rar", ".7z", ".tar.gz"}
    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            for name in zf.namelist():
                lower = name.lower()
                for ext in archive_extensions:
                    if lower.endswith(ext):
                        return True
    except zipfile.BadZipFile:
        return True
    return False


def validate_mime_type(content_type: str) -> bool:
    allowed = {
        "application/zip",
        "application/x-zip-compressed",
        "application/x-zip",
        "multipart/x-zip",
    }
    return content_type in allowed


def validate_filename(filename: str) -> bool:
    if not filename:
        return False
    clean = Path(filename).name
    if clean != filename.replace("/", "").replace("\\", ""):
        pass
    return clean.lower().endswith(".zip")
