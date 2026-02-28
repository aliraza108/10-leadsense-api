"""
Leads Router
All lead management and AI qualification endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from database import get_db
from schemas.lead import LeadCreate, LeadUpdate, LeadOut, OutreachRecordOut, OutreachRequest
from services import (
    create_lead, get_lead, get_leads, update_lead, delete_lead,
    run_full_qualification, generate_lead_outreach,
)

router = APIRouter(prefix="/leads", tags=["Leads"])


# ─── CRUD ─────────────────────────────────────────────────────────────────────

@router.post("/", response_model=LeadOut, status_code=201, summary="Create a new lead")
async def create_lead_endpoint(data: LeadCreate, db: AsyncSession = Depends(get_db)):
    lead = await create_lead(db, data)
    return lead


@router.get("/", response_model=List[LeadOut], summary="List all leads")
async def list_leads(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    status: Optional[str] = Query(None, description="Filter by status: HOT|WARM|NURTURE|COLD|DISQUALIFIED"),
    source: Optional[str] = Query(None, description="Filter by source: CRM|FORM|ADS|EMAIL_LIST|SOCIAL|MANUAL"),
    db: AsyncSession = Depends(get_db),
):
    leads = await get_leads(db, skip=skip, limit=limit, status_filter=status, source_filter=source)
    return leads


@router.get("/{lead_id}", response_model=LeadOut, summary="Get lead by ID")
async def get_lead_endpoint(lead_id: str, db: AsyncSession = Depends(get_db)):
    lead = await get_lead(db, lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead


@router.patch("/{lead_id}", response_model=LeadOut, summary="Update lead")
async def update_lead_endpoint(lead_id: str, data: LeadUpdate, db: AsyncSession = Depends(get_db)):
    lead = await update_lead(db, lead_id, data)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead


@router.delete("/{lead_id}", status_code=204, summary="Delete lead")
async def delete_lead_endpoint(lead_id: str, db: AsyncSession = Depends(get_db)):
    deleted = await delete_lead(db, lead_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Lead not found")


# ─── Bulk Import ──────────────────────────────────────────────────────────────

@router.post("/bulk/import", summary="Bulk import leads")
async def bulk_import(leads_data: List[LeadCreate], db: AsyncSession = Depends(get_db)):
    created = []
    for lead_data in leads_data:
        lead = await create_lead(db, lead_data)
        created.append({"id": lead.id, "name": lead.name})
    return {"imported": len(created), "leads": created}


# ─── AI Qualification Pipeline ────────────────────────────────────────────────

@router.post("/{lead_id}/qualify", summary="Run full AI qualification pipeline")
async def qualify_lead(lead_id: str, db: AsyncSession = Depends(get_db)):
    """
    Triggers the full LeadSense AI pipeline:
    1. Intelligence enrichment
    2. Predictive scoring
    3. Action recommendation
    """
    lead = await get_lead(db, lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    try:
        result = await run_full_qualification(db, lead_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI pipeline error: {str(e)}")

    return result


@router.post("/{lead_id}/qualify/async", status_code=202, summary="Queue AI qualification (background)")
async def qualify_lead_async(
    lead_id: str,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """Queue the AI qualification to run in background. Returns immediately."""
    lead = await get_lead(db, lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    async def _run():
        try:
            await run_full_qualification(db, lead_id)
        except Exception:
            pass

    background_tasks.add_task(_run)
    return {"message": "Qualification queued", "lead_id": lead_id}


# ─── Outreach Generation ──────────────────────────────────────────────────────

@router.post("/{lead_id}/outreach", response_model=OutreachRecordOut, summary="Generate personalized outreach")
async def create_outreach(
    lead_id: str,
    request: OutreachRequest,
    db: AsyncSession = Depends(get_db),
):
    """Generate a personalized outreach message for the lead."""
    lead = await get_lead(db, lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    try:
        record = await generate_lead_outreach(
            db, lead_id,
            message_type=request.message_type,
            tone=request.tone or "professional",
            custom_instructions=request.custom_instructions,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Outreach generation error: {str(e)}")

    return record


@router.get("/{lead_id}/outreach", response_model=List[OutreachRecordOut], summary="Get all outreach records")
async def list_outreach(lead_id: str, db: AsyncSession = Depends(get_db)):
    lead = await get_lead(db, lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead.outreach_records


# ─── Score Refresh ────────────────────────────────────────────────────────────

@router.post("/{lead_id}/rescore", summary="Re-run scoring only")
async def rescore_lead(lead_id: str, db: AsyncSession = Depends(get_db)):
    """Re-score an existing lead without re-running full pipeline."""
    lead = await get_lead(db, lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    result = await run_full_qualification(db, lead_id)
    return {
        "message": "Lead rescored successfully",
        "scores": result["scores"],
        "action_recommendation": result["action_recommendation"],
    }
