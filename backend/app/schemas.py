from typing import Literal

from pydantic import BaseModel, Field


class Evidence(BaseModel):
    line_start: int = Field(ge=1)
    line_end: int = Field(ge=1)
    excerpt: str
    description: str


class Analysis(BaseModel):
    rule_id: str | None
    severity: Literal["high", "medium", "low"] | None
    confidence: Literal["high", "medium", "low"] | None
    issue_summary: str
    evidence: list[Evidence]
    root_cause: str
    technical_explanation: str
    recommendation: str


class AnalysisMetadata(BaseModel):
    filename: str
    lines_processed: int = Field(ge=0)
    sip_messages_detected: int = Field(ge=0)
    call_flows_detected: int = Field(ge=0)


class AnalysisResponse(BaseModel):
    status: Literal["finding", "no_supported_issue"]
    analysis: Analysis
    metadata: AnalysisMetadata


class ErrorDetail(BaseModel):
    code: str
    message: str
