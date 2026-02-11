from core.config import settings
from core.logger import get_logger

logger = get_logger(__name__)


def truncate_content(content: str, max_chars: int = None) -> str:
    if max_chars is None:
        max_chars = settings.MAX_CONTEXT_CHARS

    if len(content) <= max_chars:
        return content

    head_ratio = 0.7
    tail_ratio = 0.3
    head_size = int(max_chars * head_ratio)
    tail_size = int(max_chars * tail_ratio)

    truncation_notice = "\n\n... [TRUNCATED - FILE TOO LARGE FOR FULL REVIEW] ...\n\n"
    available = max_chars - len(truncation_notice)
    head_size = int(available * head_ratio)
    tail_size = available - head_size

    head = content[:head_size]
    tail = content[-tail_size:] if tail_size > 0 else ""

    truncated = head + truncation_notice + tail

    logger.info(
        "File content truncated for AI review",
        extra={"extra_data": {
            "original_length": len(content),
            "truncated_length": len(truncated),
        }},
    )
    return truncated
