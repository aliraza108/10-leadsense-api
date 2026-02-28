"""
Analytics Router
Pipeline metrics, segment breakdowns, revenue forecasting.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from database import get_db
from models.lead import Lead, LeadScore
from services import get_analytics

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview", summary="Full pipeline analytics overview")
async def analytics_overview(db: AsyncSession = Depends(get_db)):
    return await get_analytics(db)


@router.get("/segments", summary="Lead segment distribution")
async def segment_distribution(db: AsyncSession = Depends(get_db)):
    """Returns lead counts per segment with average scores."""
    rows = await db.execute(
        select(
            LeadScore.status,
            func.count(LeadScore.id).label("count"),
            func.avg(LeadScore.total_score).label("avg_score"),
            func.avg(LeadScore.conversion_probability).label("avg_conversion"),
            func.sum(LeadScore.estimated_deal_value).label("total_pipeline_value"),
        )
        .group_by(LeadScore.status)
        .order_by(func.avg(LeadScore.total_score).desc())
    )
    segments = []
    for r in rows.all():
        segments.append({
            "status": r[0],
            "count": r[1],
            "avg_score": round(r[2] or 0, 2),
            "avg_conversion_probability": round(r[3] or 0, 4),
            "total_pipeline_value": round(r[4] or 0, 2),
        })
    return {"segments": segments}


@router.get("/revenue-forecast", summary="Revenue forecast from lead pipeline")
async def revenue_forecast(db: AsyncSession = Depends(get_db)):
    """Estimates expected revenue from the current pipeline."""
    rows = await db.execute(
        select(
            LeadScore.status,
            func.sum(LeadScore.estimated_deal_value).label("total_value"),
            func.avg(LeadScore.conversion_probability).label("avg_prob"),
        )
        .where(LeadScore.estimated_deal_value.isnot(None))
        .group_by(LeadScore.status)
    )
    forecast = []
    total_expected = 0.0
    for r in rows.all():
        total_val = r[1] or 0
        avg_prob  = r[2] or 0
        expected  = total_val * avg_prob
        total_expected += expected
        forecast.append({
            "status": r[0],
            "total_pipeline_value": round(total_val, 2),
            "avg_conversion_probability": round(avg_prob, 4),
            "expected_revenue": round(expected, 2),
        })

    return {
        "pipeline_by_segment": forecast,
        "total_expected_revenue": round(total_expected, 2),
    }


@router.get("/top-leads", summary="Top 10 highest-scoring leads")
async def top_leads(db: AsyncSession = Depends(get_db)):
    rows = await db.execute(
        select(Lead, LeadScore)
        .join(LeadScore, Lead.id == LeadScore.lead_id)
        .order_by(LeadScore.total_score.desc())
        .limit(10)
    )
    result = []
    for lead, score in rows.all():
        result.append({
            "id": lead.id,
            "name": lead.name,
            "company": lead.company,
            "total_score": score.total_score,
            "status": score.status,
            "conversion_probability": score.conversion_probability,
            "recommended_action": score.recommended_action,
            "estimated_deal_value": score.estimated_deal_value,
        })
    return {"top_leads": result}
