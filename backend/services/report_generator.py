from typing import List, Dict, Any

from schemas.review_schema import ReviewReport, ReviewSummary, Issue, Severity, IssueCategory
from services.severity_ranker import rank_issues, compute_project_score
from core.logger import get_logger

logger = get_logger(__name__)


def _normalize_issue(raw: Dict[str, Any]) -> Dict[str, Any]:
    severity = raw.get("severity", "LOW").upper()
    if severity not in ("HIGH", "MEDIUM", "LOW"):
        severity = "LOW"

    category = raw.get("category", "Style")
    valid_categories = {"Security", "Performance", "Maintainability", "Style", "Architecture"}
    if category not in valid_categories:
        category = "Maintainability"

    confidence = raw.get("confidence", 0.5)
    if not isinstance(confidence, (int, float)):
        confidence = 0.5
    confidence = max(0.0, min(1.0, float(confidence)))

    line = raw.get("line", 0)
    if not isinstance(line, int):
        try:
            line = int(line)
        except (ValueError, TypeError):
            line = 0

    return {
        "severity": severity,
        "category": category,
        "line": max(0, line),
        "description": str(raw.get("description", "")),
        "suggested_fix": str(raw.get("suggested_fix", "")),
        "confidence": confidence,
        "source": raw.get("source", "unknown"),
    }


def generate_report(
    total_files: int,
    static_issues: List[Dict[str, Any]],
    ai_issues: List[Dict[str, Any]],
    analysis_time: float,
) -> Dict[str, Any]:
    ranked = rank_issues(static_issues, ai_issues)

    normalized = []
    for raw in ranked:
        try:
            norm = _normalize_issue(raw)
            normalized.append(norm)
        except Exception as e:
            logger.warning(
                "Failed to normalize issue",
                extra={"extra_data": {"error": str(e)}},
            )

    project_score = compute_project_score(total_files, normalized)

    report = {
        "summary": {
            "total_files_analyzed": total_files,
            "total_issues": len(normalized),
            "project_score": project_score,
        },
        "issues": normalized,
        "analysis_time_seconds": round(analysis_time, 2),
    }

    logger.info(
        "Report generated",
        extra={"extra_data": {
            "total_files": total_files,
            "total_issues": len(normalized),
            "project_score": project_score,
        }},
    )
    return report
