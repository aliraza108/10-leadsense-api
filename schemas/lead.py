from __future__ import annotations
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from models.lead import LeadStatus, LeadSource, ActionType


# ─── Lead Schemas ─────────────────────────────────────────────────────────────

class LeadCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    job_title: Optional[str] = None
    industry: Optional[str] = None
    team_size: Optional[int] = Field(None, ge=1)
    budget_range: Optional[str] = None   # e.g. "10k-50k", "high", "low"
    pain_points: Optional[str] = None
    website: Optional[str] = None
    linkedin_url: Optional[str] = None
    location: Optional[str] = None
    source: LeadSource = LeadSource.MANUAL
    notes: Optional[str] = None


class LeadUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    job_title: Optional[str] = None
    industry: Optional[str] = None
    team_size: Optional[int] = None
    budget_range: Optional[str] = None
    pain_points: Optional[str] = None
    website: Optional[str] = None
    linkedin_url: Optional[str] = None
    location: Optional[str] = None
    source: Optional[LeadSource] = None
    notes: Optional[str] = None


class LeadScoreOut(BaseModel):
    id: str
    lead_id: str
    intent_score: float
    fit_score: float
    budget_score: float
    behavior_score: float
    total_score: float
    conversion_probability: float
    estimated_deal_value: Optional[float]
    churn_risk: float
    status: str
    recommended_action: str
    scoring_rationale: Optional[str]
    scored_at: datetime

    model_config = {"from_attributes": True}


class OutreachRecordOut(BaseModel):
    id: str
    lead_id: str
    message_type: str
    subject: Optional[str]
    generated_message: str
    sent_status: bool
    response_received: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class LeadOut(BaseModel):
    id: str
    name: str
    email: Optional[str]
    phone: Optional[str]
    company: Optional[str]
    job_title: Optional[str]
    industry: Optional[str]
    team_size: Optional[int]
    budget_range: Optional[str]
    pain_points: Optional[str]
    website: Optional[str]
    linkedin_url: Optional[str]
    location: Optional[str]
    source: str
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime
    score: Optional[LeadScoreOut] = None
    outreach_records: List[OutreachRecordOut] = []

    model_config = {"from_attributes": True}


# ─── Request Schemas ──────────────────────────────────────────────────────────

class OutreachRequest(BaseModel):
    message_type: str = Field("email", description="email | linkedin | sms | call_script")
    tone: Optional[str] = Field("professional", description="professional | casual | friendly | urgent")
    custom_instructions: Optional[str] = None


class BulkImportRequest(BaseModel):
    leads: List[LeadCreate]


class AnalyticsOut(BaseModel):
    total_leads: int
    hot_leads: int
    warm_leads: int
    nurture_leads: int
    cold_leads: int
    disqualified: int
    pending: int
    avg_score: float
    avg_conversion_probability: float
    top_industries: List[dict]
    top_sources: List[dict]
