import asyncio
from typing import Callable, Any, Optional
from functools import wraps

from core.logger import get_logger

logger = get_logger(__name__)


def async_retry(max_retries: int = 2, retry_on: Optional[tuple] = None):
    if retry_on is None:
        retry_on = (Exception,)

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            last_exception = None
            for attempt in range(1, max_retries + 1):
                try:
                    result = await func(*args, **kwargs)
                    return result
                except retry_on as e:
                    last_exception = e
                    logger.warning(
                        f"Retry attempt {attempt}/{max_retries} for {func.__name__}",
                        extra={"extra_data": {"error": str(e), "attempt": attempt}},
                    )
                    if attempt < max_retries:
                        delay = (2 ** attempt) + 1
                        logger.info(
                            f"Waiting {delay}s before retry",
                            extra={"extra_data": {"func": func.__name__, "delay": delay}},
                        )
                        await asyncio.sleep(delay)
            logger.error(
                f"All {max_retries} retries exhausted for {func.__name__}",
                extra={"extra_data": {"error": str(last_exception)}},
            )
            raise last_exception

        return wrapper
    return decorator
