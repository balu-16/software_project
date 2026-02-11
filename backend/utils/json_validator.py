import json
import re
from typing import Optional, Dict, Any

from core.logger import get_logger

logger = get_logger(__name__)


def extract_json_from_text(text: str) -> Optional[str]:
    text = text.strip()

    if text.startswith("{"):
        return text

    patterns = [
        r"```json\s*(.*?)\s*```",
        r"```\s*(.*?)\s*```",
        r"(\{.*\})",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.DOTALL)
        if match:
            candidate = match.group(1).strip()
            try:
                json.loads(candidate)
                return candidate
            except json.JSONDecodeError:
                continue
    return None


def validate_ai_response(raw_text: str) -> Optional[Dict[str, Any]]:
    if not raw_text or not raw_text.strip():
        logger.warning("Empty AI response received")
        return None

    json_str = extract_json_from_text(raw_text)
    if not json_str:
        logger.warning(
            "Could not extract JSON from AI response",
            extra={"extra_data": {"raw_length": len(raw_text)}},
        )
        return None

    try:
        parsed = json.loads(json_str)
    except json.JSONDecodeError as e:
        logger.warning(
            "JSON parse error in AI response",
            extra={"extra_data": {"error": str(e)}},
        )
        return None

    if not isinstance(parsed, dict):
        logger.warning("AI response is not a JSON object")
        return None

    if "file" not in parsed or "issues" not in parsed:
        logger.warning("AI response missing required fields (file, issues)")
        return None

    if not isinstance(parsed["issues"], list):
        logger.warning("AI response 'issues' field is not a list")
        return None

    required_issue_fields = {"severity", "category", "line", "description", "suggested_fix", "confidence"}
    valid_issues = []
    for issue in parsed["issues"]:
        if not isinstance(issue, dict):
            continue
        if required_issue_fields.issubset(issue.keys()):
            valid_issues.append(issue)
        else:
            logger.warning(
                "Skipping issue with missing fields",
                extra={"extra_data": {"issue_keys": list(issue.keys())}},
            )

    parsed["issues"] = valid_issues
    return parsed
