from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from enum import Enum


class Severity(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class IssueCategory(str, Enum):
    SECURITY = "Security"
    PERFORMANCE = "Performance"
    MAINTAINABILITY = "Maintainability"
    STYLE = "Style"
    ARCHITECTURE = "Architecture"


class Issue(BaseModel):
    severity: Severity
    category: IssueCategory
    line: int = Field(ge=0)
    description: str
    suggested_fix: str
    confidence: float = Field(ge=0.0, le=1.0)
    source: Optional[str] = "ai"

    @field_validator("severity", mode="before")
    @classmethod
    def normalize_severity(cls, v):
        if isinstance(v, str):
            return v.upper()
        return v

    @field_validator("category", mode="before")
    @classmethod
    def normalize_category(cls, v):
        if isinstance(v, str):
            mapping = {
                "security": "Security",
                "performance": "Performance",
                "maintainability": "Maintainability",
                "style": "Style",
                "architecture": "Architecture",
            }
            return mapping.get(v.lower(), v)
        return v


class FileReview(BaseModel):
    file: str
    issues: List[Issue]


class ReviewSummary(BaseModel):
    total_files_analyzed: int
    total_issues: int
    project_score: float = Field(ge=0.0, le=100.0)


class ReviewReport(BaseModel):
    summary: ReviewSummary
    issues: List[Issue]
    analysis_time_seconds: float
