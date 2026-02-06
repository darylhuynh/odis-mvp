"""Remediation Guides API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.models.base import get_db
from app.models.remediation_guide import RemediationGuideModel
from app.schemas.remediation_guide import RemediationGuide, RemediationGuideCreate
from app.core.config import settings

router = APIRouter()


@router.get("/", response_model=List[RemediationGuide])
async def list_remediation_guides(
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    signature_id: int = Query(None, description="Filter by signature ID"),
    db: AsyncSession = Depends(get_db)
):
    """List all remediation guides."""
    query = select(RemediationGuideModel).where(RemediationGuideModel.tenant_id == tenant_id)
    
    if signature_id:
        query = query.where(RemediationGuideModel.signature_id == signature_id)
    
    result = await db.execute(query)
    guides = result.scalars().all()
    
    return [RemediationGuide.model_validate(g) for g in guides]


@router.get("/{guide_id}", response_model=RemediationGuide)
async def get_remediation_guide(
    guide_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific remediation guide."""
    query = select(RemediationGuideModel).where(
        RemediationGuideModel.id == guide_id,
        RemediationGuideModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    guide = result.scalar_one_or_none()
    
    if not guide:
        raise HTTPException(status_code=404, detail="Remediation guide not found")
    
    return RemediationGuide.model_validate(guide)


@router.post("/", response_model=RemediationGuide, status_code=201)
async def create_remediation_guide(
    guide: RemediationGuideCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new remediation guide."""
    db_guide = RemediationGuideModel(
        signature_id=guide.signature_id,
        title=guide.title,
        fault_condition=guide.fault_condition,
        applicable_products=guide.applicable_products,
        triggering_event=guide.triggering_event,
        operational_impact=guide.operational_impact,
        related_defects=guide.related_defects,
        overview=guide.overview,
        steps=[step.model_dump() for step in guide.steps],
        escalation_condition=guide.escalation_condition,
        escalation_action=guide.escalation_action,
        markdown_content=guide.markdown_content,
        tenant_id=guide.tenant_id or settings.DEFAULT_TENANT
    )
    
    db.add(db_guide)
    await db.commit()
    await db.refresh(db_guide)
    
    return RemediationGuide.model_validate(db_guide)


@router.delete("/{guide_id}", status_code=204)
async def delete_remediation_guide(
    guide_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Delete a remediation guide."""
    query = select(RemediationGuideModel).where(
        RemediationGuideModel.id == guide_id,
        RemediationGuideModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    guide = result.scalar_one_or_none()
    
    if not guide:
        raise HTTPException(status_code=404, detail="Remediation guide not found")
    
    await db.delete(guide)
    await db.commit()
