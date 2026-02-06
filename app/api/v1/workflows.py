"""Repair Workflows API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.models.base import get_db
from app.models.repair_workflow import RepairWorkflowModel
from app.schemas.repair_workflow import RepairWorkflow, RepairWorkflowCreate
from app.core.config import settings

router = APIRouter()


@router.get("/", response_model=List[RepairWorkflow])
async def list_workflows(
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    signature_id: int = Query(None, description="Filter by signature ID"),
    db: AsyncSession = Depends(get_db)
):
    """List all repair workflows."""
    query = select(RepairWorkflowModel).where(RepairWorkflowModel.tenant_id == tenant_id)
    
    if signature_id:
        query = query.where(RepairWorkflowModel.signature_id == signature_id)
    
    result = await db.execute(query)
    workflows = result.scalars().all()
    
    return [RepairWorkflow.model_validate(w) for w in workflows]


@router.get("/{workflow_id}", response_model=RepairWorkflow)
async def get_workflow(
    workflow_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific repair workflow."""
    query = select(RepairWorkflowModel).where(
        RepairWorkflowModel.id == workflow_id,
        RepairWorkflowModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    workflow = result.scalar_one_or_none()
    
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    return RepairWorkflow.model_validate(workflow)


@router.post("/", response_model=RepairWorkflow, status_code=201)
async def create_workflow(
    workflow: RepairWorkflowCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new repair workflow (IETF/NMOP aligned)."""
    db_workflow = RepairWorkflowModel(
        signature_id=workflow.signature_id,
        workflow_metadata=workflow.metadata.model_dump(),
        inputs=[i.model_dump() for i in workflow.inputs],
        action_groups=[ag.model_dump() for ag in workflow.action_groups],
        steps=[s.model_dump() for s in workflow.steps],
        tenant_id=workflow.tenant_id or settings.DEFAULT_TENANT
    )
    
    db.add(db_workflow)
    await db.commit()
    await db.refresh(db_workflow)
    
    return RepairWorkflow.model_validate(db_workflow)


@router.delete("/{workflow_id}", status_code=204)
async def delete_workflow(
    workflow_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Delete a repair workflow."""
    query = select(RepairWorkflowModel).where(
        RepairWorkflowModel.id == workflow_id,
        RepairWorkflowModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    workflow = result.scalar_one_or_none()
    
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    await db.delete(workflow)
    await db.commit()
