from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


class RiskItem(BaseModel):
    clause: str
    risk: str  # The identified risk
    severity: Literal["high", "medium", "low"]  # Changed from risk_level for consistency


class ClauseBreakdown(BaseModel):
    title: str
    summary: str  # Changed from content for consistency
    page: Optional[int] = None  # Changed from page_reference and made int


class LeDocReport(BaseModel):
    document_id: str
    document_type: str
    executive_summary: str
    plain_english_explanation: str
    risk_score: int = Field(ge=0, le=100)
    risk_label: str  # NEW: "Safe to sign | Review needed | High risk | Do not sign"
    risk_analysis: list[RiskItem]  # Changed from risk_items for consistency
    clause_breakdown: list[ClauseBreakdown]  # Changed from sections for consistency
    missing_provisions: list[str]
    recommendations: list[str]
    suggested_questions: list[str]  # Changed from questions_to_ask for consistency
    generated_at: datetime = Field(default_factory=datetime.utcnow)


class DocumentListItem(BaseModel):
    id: str
    filename: str
    document_type: Optional[str]
    status: str
    created_at: str
    risk_score: Optional[int] = None
    report_id: Optional[str] = None


class AskRequest(BaseModel):
    report_id: str
    question: str
    conversation_history: list[dict[str, str]] = Field(default_factory=list)


class AskResponse(BaseModel):
    answer: str
    citations: list[str]
