"""
Lead Service
Business logic layer between routes and agents/database.
"""
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update
from sqlalchemy.orm import selectinload

from models.lead import Lead, LeadScore, OutreachRecord
from schemas.lead import LeadCreate, LeadUpdate
from ai_agents import enrich_lead, score_lead, generate_outreach, recommend_action


def _lead_to_dict(lead: Lead) -> dict:
    return {
        "id": lead.id,
        "name": lead.name,
        "email": lead.email,
        "phone": lead.phone,
        "company": lead.company,
        "job_title": lead.job_title,
        "industry": lead.industry,
        "team_size": lead.team_size,
        "budget_range": lead.budget_range,
        "pain_points": lead.pain_points,
        "website": lead.website,
        "linkedin_url": lead.linkedin_url,
        "location": lead.location,
        "source": lead.source,
        "notes": lead.notes,
    }


async def create_lead(db: AsyncSession, data: LeadCreate) -> Lead:
    lead = Lead(**data.model_dump())
    db.add(lead)
    await db.commit()
    await db.refresh(lead)
    return lead


async def get_lead(db: AsyncSession, lead_id: str) -> Lead | None:
    result = await db.execute(
        select(Lead)
        .options(selectinload(Lead.score), selectinload(Lead.outreach_records))
        .where(Lead.id == lead_id)
    )
    return result.scalar_one_or_none()


async def get_leads(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 50,
    status_filter: str | None = None,
    source_filter: str | None = None,
) -> list[Lead]:
    q = select(Lead).options(selectinload(Lead.score), selectinload(Lead.outreach_records))
    if status_filter:
        q = q.join(LeadScore).where(LeadScore.status == status_filter.upper())
    if source_filter:
        q = q.where(Lead.source == source_filter.upper())
    q = q.order_by(Lead.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(q)
    return list(result.scalars().all())


async def update_lead(db: AsyncSession, lead_id: str, data: LeadUpdate) -> Lead | None:
    lead = await get_lead(db, lead_id)
    if not lead:
        return None
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(lead, field, value)
    lead.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(lead)
    return lead


async def delete_lead(db: AsyncSession, lead_id: str) -> bool:
    lead = await get_lead(db, lead_id)
    if not lead:
        return False
    await db.delete(lead)
    await db.commit()
    return True


# ─── AI Pipeline ──────────────────────────────────────────────────────────────

async def run_full_qualification(db: AsyncSession, lead_id: str) -> dict:
    """
    Full AI pipeline:
    1. Enrich lead
    2. Score lead
    3. Recommend action
    Returns complete qualification result.
    """
    lead = await get_lead(db, lead_id)
    if not lead:
        raise ValueError(f"Lead {lead_id} not found")

    lead_dict = _lead_to_dict(lead)

    # Step 1: Intelligence enrichment
    intelligence = await enrich_lead(lead_dict)

    # Step 2: Predictive scoring
    scores = await score_lead(lead_dict, intelligence)

    # Step 3: Save / update score
    if lead.score:
        for key, val in scores.items():
            if hasattr(lead.score, key):
                setattr(lead.score, key, val)
        lead.score.scored_at = datetime.utcnow()
    else:
        lead_score = LeadScore(lead_id=lead_id, **{
            k: v for k, v in scores.items() if k in [
                "intent_score", "fit_score", "budget_score", "behavior_score",
                "total_score", "conversion_probability", "estimated_deal_value",
                "churn_risk", "status", "recommended_action", "scoring_rationale",
            ]
        })
        db.add(lead_score)

    await db.commit()
    await db.refresh(lead)

    # Step 4: Action recommendation
    action = await recommend_action(lead_dict, scores, intelligence)

    return {
        "lead": lead_dict,
        "intelligence": intelligence,
        "scores": scores,
        "action_recommendation": action,
    }


async def generate_lead_outreach(
    db: AsyncSession,
    lead_id: str,
    message_type: str = "email",
    tone: str = "professional",
    custom_instructions: str | None = None,
) -> OutreachRecord:
    """Generate and store personalized outreach for a lead."""
    lead = await get_lead(db, lead_id)
    if not lead:
        raise ValueError(f"Lead {lead_id} not found")

    lead_dict = _lead_to_dict(lead)
    score_dict = {}
    if lead.score:
        score_dict = {
            "total_score": lead.score.total_score,
            "status": lead.score.status,
            "recommended_action": lead.score.recommended_action,
            "scoring_rationale": lead.score.scoring_rationale,
        }

    # Re-enrich for outreach context
    intelligence = await enrich_lead(lead_dict)
    outreach = await generate_outreach(
        lead_dict, score_dict, intelligence,
        message_type=message_type,
        tone=tone,
        custom_instructions=custom_instructions,
    )

    record = OutreachRecord(
        lead_id=lead_id,
        message_type=message_type,
        subject=outreach.get("subject"),
        generated_message=outreach.get("message", ""),
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)
    return record


async def get_analytics(db: AsyncSession) -> dict:
    """Return pipeline analytics."""
    total = (await db.execute(func.count(Lead.id))).scalar() or 0

    status_counts: dict[str, int] = {}
    for status in ["HOT", "WARM", "NURTURE", "COLD", "DISQUALIFIED", "PENDING"]:
        if status == "PENDING":
            cnt = (await db.execute(
                select(func.count(Lead.id)).where(
                    ~Lead.id.in_(select(LeadScore.lead_id))
                )
            )).scalar() or 0
        else:
            cnt = (await db.execute(
                select(func.count(LeadScore.id)).where(LeadScore.status == status)
            )).scalar() or 0
        status_counts[status.lower()] = cnt

    avg_score_row = (await db.execute(select(func.avg(LeadScore.total_score)))).scalar()
    avg_prob_row  = (await db.execute(select(func.avg(LeadScore.conversion_probability)))).scalar()

    # Top industries
    industry_q = await db.execute(
        select(Lead.industry, func.count(Lead.id).label("count"))
        .where(Lead.industry.isnot(None))
        .group_by(Lead.industry)
        .order_by(func.count(Lead.id).desc())
        .limit(5)
    )
    top_industries = [{"industry": r[0], "count": r[1]} for r in industry_q.all()]

    # Top sources
    source_q = await db.execute(
        select(Lead.source, func.count(Lead.id).label("count"))
        .group_by(Lead.source)
        .order_by(func.count(Lead.id).desc())
    )
    top_sources = [{"source": r[0], "count": r[1]} for r in source_q.all()]

    return {
        "total_leads": total,
        "hot_leads": status_counts.get("hot", 0),
        "warm_leads": status_counts.get("warm", 0),
        "nurture_leads": status_counts.get("nurture", 0),
        "cold_leads": status_counts.get("cold", 0),
        "disqualified": status_counts.get("disqualified", 0),
        "pending": status_counts.get("pending", 0),
        "avg_score": round(avg_score_row or 0.0, 2),
        "avg_conversion_probability": round(avg_prob_row or 0.0, 4),
        "top_industries": top_industries,
        "top_sources": top_sources,
    }
