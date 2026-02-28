import uuid
from datetime import datetime
from sqlalchemy import String, Float, Integer, Boolean, DateTime, Text, ForeignKey, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base
import enum


class LeadStatus(str, enum.Enum):
    HOT        = "HOT"
    WARM       = "WARM"
    NURTURE    = "NURTURE"
    COLD       = "COLD"
    DISQUALIFIED = "DISQUALIFIED"
    PENDING    = "PENDING"


class LeadSource(str, enum.Enum):
    CRM         = "CRM"
    FORM        = "FORM"
    ADS         = "ADS"
    EMAIL_LIST  = "EMAIL_LIST"
    SOCIAL      = "SOCIAL"
    MANUAL      = "MANUAL"


class ActionType(str, enum.Enum):
    CALL_NOW       = "CALL_NOW"
    SEND_DEMO      = "SEND_DEMO"
    NURTURE_CAMPAIGN = "NURTURE_CAMPAIGN"
    IGNORE         = "IGNORE"
    FOLLOW_UP      = "FOLLOW_UP"


class Lead(Base):
    __tablename__ = "leads"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(255))
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    company: Mapped[str | None] = mapped_column(String(255), nullable=True)
    job_title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    industry: Mapped[str | None] = mapped_column(String(255), nullable=True)
    team_size: Mapped[int | None] = mapped_column(Integer, nullable=True)
    budget_range: Mapped[str | None] = mapped_column(String(100), nullable=True)
    pain_points: Mapped[str | None] = mapped_column(Text, nullable=True)
    website: Mapped[str | None] = mapped_column(String(500), nullable=True)
    linkedin_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    source: Mapped[str] = mapped_column(String(50), default=LeadSource.MANUAL)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    score: Mapped["LeadScore | None"] = relationship("LeadScore", back_populates="lead", uselist=False)
    outreach_records: Mapped[list["OutreachRecord"]] = relationship("OutreachRecord", back_populates="lead")


class LeadScore(Base):
    __tablename__ = "lead_scores"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    lead_id: Mapped[str] = mapped_column(ForeignKey("leads.id"), unique=True)

    intent_score: Mapped[float] = mapped_column(Float, default=0.0)          # 0–100
    fit_score: Mapped[float] = mapped_column(Float, default=0.0)             # 0–100
    budget_score: Mapped[float] = mapped_column(Float, default=0.0)          # 0–100
    behavior_score: Mapped[float] = mapped_column(Float, default=0.0)        # 0–100
    total_score: Mapped[float] = mapped_column(Float, default=0.0)           # 0–100
    conversion_probability: Mapped[float] = mapped_column(Float, default=0.0) # 0.0–1.0
    estimated_deal_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    churn_risk: Mapped[float] = mapped_column(Float, default=0.0)            # 0.0–1.0
    status: Mapped[str] = mapped_column(String(20), default=LeadStatus.PENDING)
    recommended_action: Mapped[str] = mapped_column(String(50), default=ActionType.FOLLOW_UP)
    scoring_rationale: Mapped[str | None] = mapped_column(Text, nullable=True)
    scored_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    lead: Mapped["Lead"] = relationship("Lead", back_populates="score")


class OutreachRecord(Base):
    __tablename__ = "outreach_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    lead_id: Mapped[str] = mapped_column(ForeignKey("leads.id"))
    message_type: Mapped[str] = mapped_column(String(50))   # email / linkedin / sms / call_script
    subject: Mapped[str | None] = mapped_column(String(500), nullable=True)
    generated_message: Mapped[str] = mapped_column(Text)
    sent_status: Mapped[bool] = mapped_column(Boolean, default=False)
    response_received: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    lead: Mapped["Lead"] = relationship("Lead", back_populates="outreach_records")
