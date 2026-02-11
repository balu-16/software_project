import os
from typing import List, Dict

from utils.file_filters import filter_files
from core.logger import get_logger

logger = get_logger(__name__)


def scan_files(extracted_dir: str) -> List[Dict[str, str]]:
    file_paths = filter_files(extracted_dir)
    scanned = []

    for filepath in file_paths:
        rel_path = os.path.relpath(filepath, extracted_dir)
        try:
            with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
            scanned.append({
                "absolute_path": filepath,
                "relative_path": rel_path,
                "content": content,
                "extension": os.path.splitext(filepath)[1].lower(),
                "size": os.path.getsize(filepath),
            })
        except Exception as e:
            logger.warning(
                "Failed to read file",
                extra={"extra_data": {"file": rel_path, "error": str(e)}},
            )

    logger.info(
        "File scanning complete",
        extra={"extra_data": {"files_scanned": len(scanned)}},
    )
    return scanned
