from typing import List, Dict, Any

from core.logger import get_logger

logger = get_logger(__name__)

SEVERITY_WEIGHTS = {
    "HIGH": 10,
    "MEDIUM": 5,
    "LOW": 2,
}

CATEGORY_WEIGHTS = {
    "Security": 1.5,
    "Performance": 1.2,
    "Architecture": 1.1,
    "Maintainability": 1.0,
    "Style": 0.7,
}


def compute_issue_score(issue: Dict[str, Any]) -> float:
    severity = issue.get("severity", "LOW")
    category = issue.get("category", "Style")
    confidence = issue.get("confidence", 0.5)

    sev_weight = SEVERITY_WEIGHTS.get(severity, 2)
    cat_weight = CATEGORY_WEIGHTS.get(category, 1.0)

    return sev_weight * cat_weight * confidence


def rank_issues(
    static_issues: List[Dict[str, Any]],
    ai_issues: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    all_issues = []

    for issue in static_issues:
        issue.setdefault("source", "static")
        issue["_score"] = compute_issue_score(issue)
        all_issues.append(issue)

    for issue in ai_issues:
        issue.setdefault("source", "ai")
        issue["_score"] = compute_issue_score(issue)
        all_issues.append(issue)

    all_issues.sort(key=lambda x: x["_score"], reverse=True)

    for issue in all_issues:
        issue.pop("_score", None)

    logger.info(
        "Issues ranked",
        extra={"extra_data": {"total_issues": len(all_issues)}},
    )
    return all_issues


def compute_project_score(
    total_files: int,
    issues: List[Dict[str, Any]],
) -> float:
    if total_files == 0:
        return 100.0

    total_penalty = 0.0
    for issue in issues:
        severity = issue.get("severity", "LOW")
        confidence = issue.get("confidence", 0.5)
        sev_weight = SEVERITY_WEIGHTS.get(severity, 2)
        total_penalty += sev_weight * confidence

    max_penalty_per_file = 15.0
    max_total_penalty = total_files * max_penalty_per_file

    if max_total_penalty == 0:
        return 100.0

    normalized_penalty = min(total_penalty / max_total_penalty, 1.0)
    score = round((1.0 - normalized_penalty) * 100.0, 1)
    return max(0.0, min(100.0, score))
