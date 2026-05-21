"""Data models for code review agent."""

from enum import Enum
from pydantic import BaseModel, Field


class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class ReviewCategory(str, Enum):
    SECURITY = "security"
    PERFORMANCE = "performance"
    QUALITY = "quality"


class Finding(BaseModel):
    file: str
    line: int = 0
    severity: Severity
    category: ReviewCategory
    description: str
    suggestion: str
    diff_fix: str = ""


class ReviewReport(BaseModel):
    summary: str
    findings: list[Finding] = Field(default_factory=list)
    stats: dict = Field(default_factory=dict)


class ReviewRequest(BaseModel):
    code: str
    filename: str = "untitled"
    language: str = ""


class ReviewResponse(BaseModel):
    report: ReviewReport
    tokens_used: int = 0
    model: str = ""
