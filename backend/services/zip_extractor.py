import os
import tempfile
import shutil
import zipfile

from core.security import validate_zip_entry, has_nested_archives
from core.logger import get_logger

logger = get_logger(__name__)


class ZipExtractionError(Exception):
    pass


def extract_zip(zip_path: str) -> str:
    if not zipfile.is_zipfile(zip_path):
        raise ZipExtractionError("Uploaded file is not a valid ZIP archive")

    if has_nested_archives(zip_path):
        raise ZipExtractionError("Nested archives are not allowed")

    temp_dir = tempfile.mkdtemp(prefix="codereview_")
    logger.info(
        "Extracting ZIP to temporary directory",
        extra={"extra_data": {"temp_dir": temp_dir}},
    )

    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            for member in zf.infolist():
                if not validate_zip_entry(temp_dir, member.filename):
                    cleanup_temp_dir(temp_dir)
                    raise ZipExtractionError(
                        f"Unsafe path detected in archive: {member.filename}"
                    )

                if member.is_dir():
                    dir_path = os.path.join(temp_dir, member.filename)
                    os.makedirs(dir_path, exist_ok=True)
                else:
                    target_path = os.path.join(temp_dir, member.filename)
                    os.makedirs(os.path.dirname(target_path), exist_ok=True)
                    with zf.open(member) as source, open(target_path, "wb") as target:
                        shutil.copyfileobj(source, target)

        logger.info(
            "ZIP extraction complete",
            extra={"extra_data": {"temp_dir": temp_dir}},
        )
        return temp_dir

    except zipfile.BadZipFile as e:
        cleanup_temp_dir(temp_dir)
        raise ZipExtractionError(f"Corrupt ZIP file: {str(e)}")
    except ZipExtractionError:
        raise
    except Exception as e:
        cleanup_temp_dir(temp_dir)
        raise ZipExtractionError(f"Extraction failed: {str(e)}")


def cleanup_temp_dir(temp_dir: str) -> None:
    try:
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
            logger.info(
                "Cleaned up temporary directory",
                extra={"extra_data": {"temp_dir": temp_dir}},
            )
    except Exception as e:
        logger.error(
            "Failed to clean up temporary directory",
            extra={"extra_data": {"temp_dir": temp_dir, "error": str(e)}},
        )
