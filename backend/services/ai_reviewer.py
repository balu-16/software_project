import asyncio
from typing import Dict, Any, Optional, List

import httpx

from core.config import settings
from core.logger import get_logger
from utils.token_limiter import truncate_content
from utils.json_validator import validate_ai_response
from utils.retry_handler import async_retry

logger = get_logger(__name__)

SYSTEM_PROMPT = """You are a strict code review assistant. You MUST respond with ONLY valid JSON. No markdown, no explanations, no text outside JSON.

You MUST return exactly this JSON structure:
{
  "file": "string",
  "issues": [
    {
      "severity": "HIGH | MEDIUM | LOW",
      "category": "Security | Performance | Maintainability | Style | Architecture",
      "line": integer,
      "description": "string",
      "suggested_fix": "string",
      "confidence": float between 0 and 1
    }
  ]
}

Rules:
- severity MUST be one of: HIGH, MEDIUM, LOW
- category MUST be one of: Security, Performance, Maintainability, Style, Architecture
- line MUST be a positive integer
- confidence MUST be a float between 0.0 and 1.0
- If no issues found, return: {"file": "filename", "issues": []}
- Output ONLY the JSON object. Nothing else."""


class AIReviewError(Exception):
    pass


_semaphore: Optional[asyncio.Semaphore] = None


def _get_semaphore() -> asyncio.Semaphore:
    global _semaphore
    if _semaphore is None:
        _semaphore = asyncio.Semaphore(settings.CONCURRENCY_LIMIT)
    return _semaphore


@async_retry(max_retries=3, retry_on=(AIReviewError,))
async def _call_openrouter(file_path: str, content: str) -> Dict[str, Any]:
    truncated = truncate_content(content)

    user_prompt = f"""Review the following code file and return issues as JSON only.

File: {file_path}

```
{truncated}
```

Return ONLY a valid JSON object with "file" and "issues" fields. No other text."""

    payload = {
        "model": settings.AI_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": settings.AI_TEMPERATURE,
        "top_p": settings.AI_TOP_P,
        "max_tokens": settings.AI_MAX_TOKENS,
    }

    headers = {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://code-review-app.local",
        "X-Title": "AI Code Review",
    }

    async with httpx.AsyncClient(timeout=60) as client:
        try:
            response = await client.post(
                settings.OPENROUTER_BASE_URL,
                json=payload,
                headers=headers,
            )
            response.raise_for_status()
        except httpx.TimeoutException:
            logger.error(
                "AI request timed out",
                extra={"extra_data": {"file": file_path}},
            )
            raise AIReviewError(f"AI request timed out for {file_path}")
        except httpx.HTTPStatusError as e:
            logger.error(
                "AI API HTTP error",
                extra={"extra_data": {"file": file_path, "status": e.response.status_code}},
            )
            raise AIReviewError(f"AI API error {e.response.status_code} for {file_path}")

    data = response.json()
    raw_text = ""
    try:
        raw_text = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError):
        logger.error(
            "Unexpected AI response structure",
            extra={"extra_data": {"file": file_path, "response_keys": list(data.keys())}},
        )
        raise AIReviewError(f"Unexpected AI response structure for {file_path}")

    validated = validate_ai_response(raw_text)
    if validated is None:
        raise AIReviewError(f"Invalid JSON from AI for {file_path}")

    validated["file"] = file_path
    return validated


async def review_file(file_info: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    rel_path = file_info["relative_path"]
    content = file_info["content"]

    sem = _get_semaphore()
    async with sem:
        logger.info(
            "Starting AI review",
            extra={"extra_data": {"file": rel_path}},
        )
        try:
            result = await _call_openrouter(rel_path, content)
            logger.info(
                "AI review complete",
                extra={"extra_data": {
                    "file": rel_path,
                    "issues_found": len(result.get("issues", [])),
                }},
            )
            return result
        except AIReviewError as e:
            logger.error(
                "AI review failed after retries",
                extra={"extra_data": {"file": rel_path, "error": str(e)}},
            )
            return None
        except Exception as e:
            logger.error(
                "Unexpected error in AI review",
                extra={"extra_data": {"file": rel_path, "error": str(e)}},
            )
            return None


async def review_files(files: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if not settings.OPENROUTER_API_KEY:
        logger.warning("OPENROUTER_API_KEY not set, skipping AI review")
        return []

    ai_issues = []
    for idx, f in enumerate(files):
        if idx > 0:
            await asyncio.sleep(2)

        try:
            result = await review_file(f)
        except Exception as e:
            logger.error(f"AI review task exception: {str(e)}")
            continue

        if result and "issues" in result:
            for issue in result["issues"]:
                issue["file"] = result.get("file", "unknown")
                issue["source"] = "ai"
                ai_issues.append(issue)

    logger.info(
        "All AI reviews complete",
        extra={"extra_data": {"total_ai_issues": len(ai_issues)}},
    )
    return ai_issues
