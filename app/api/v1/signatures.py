"""Fault Signatures API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
from app.models.base import get_db
from app.models.fault_signature import FaultSignatureModel
from app.schemas.fault_signature import (
    FaultSignature, 
    FaultSignatureCreate, 
    FaultSignatureUpdate,
    FaultSignatureList
)
from app.core.config import settings

router = APIRouter()


@router.get("/", response_model=FaultSignatureList)
async def list_signatures(
    tenant_id: str = Query(default=settings.DEFAULT_TENANT, description="Tenant ID"),
    severity: Optional[str] = Query(None, description="Filter by severity"),
    component: Optional[str] = Query(None, description="Filter by component"),
    product_id: Optional[str] = Query(None, description="Filter by product ID"),
    tag: Optional[str] = Query(None, description="Filter by tag"),
    search: Optional[str] = Query(None, description="Search in name/description"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db)
):
    """List all fault signatures with filtering and pagination."""
    query = select(FaultSignatureModel).where(FaultSignatureModel.tenant_id == tenant_id)
    
    if severity:
        query = query.where(FaultSignatureModel.severity == severity)
    if component:
        query = query.where(FaultSignatureModel.component == component)
    if search:
        query = query.where(
            FaultSignatureModel.name.ilike(f"%{search}%") | 
            FaultSignatureModel.description.ilike(f"%{search}%")
        )
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Paginate
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    
    result = await db.execute(query)
    signatures = result.scalars().all()
    
    return FaultSignatureList(
        items=[FaultSignature.model_validate(s) for s in signatures],
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{signature_id}", response_model=FaultSignature)
async def get_signature(
    signature_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific fault signature by ID."""
    query = select(FaultSignatureModel).where(
        FaultSignatureModel.id == signature_id,
        FaultSignatureModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    signature = result.scalar_one_or_none()
    
    if not signature:
        raise HTTPException(status_code=404, detail="Signature not found")
    
    return FaultSignature.model_validate(signature)


@router.post("/", response_model=FaultSignature, status_code=201)
async def create_signature(
    signature: FaultSignatureCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new fault signature (IETF/NMOP aligned)."""
    # Convert conditions to dict for JSON storage
    conditions_dict = signature.conditions.model_dump() if signature.conditions else {}
    
    db_signature = FaultSignatureModel(
        name=signature.name,
        severity=signature.severity.value,
        priority=signature.priority,
        symptom=signature.symptom,
        description=signature.description,
        product_ids=signature.product_ids,
        os_versions=signature.os_versions,
        component=signature.component.value,
        tags=signature.tags,
        conditions=conditions_dict,
        tenant_id=signature.tenant_id or settings.DEFAULT_TENANT,
        remediation_ref=signature.remediation_ref,
        workflow_ref=signature.workflow_ref
    )
    
    db.add(db_signature)
    await db.commit()
    await db.refresh(db_signature)
    
    return FaultSignature.model_validate(db_signature)


@router.put("/{signature_id}", response_model=FaultSignature)
async def update_signature(
    signature_id: int,
    signature: FaultSignatureUpdate,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Update an existing fault signature."""
    query = select(FaultSignatureModel).where(
        FaultSignatureModel.id == signature_id,
        FaultSignatureModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    db_signature = result.scalar_one_or_none()
    
    if not db_signature:
        raise HTTPException(status_code=404, detail="Signature not found")
    
    update_data = signature.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if hasattr(value, 'value'):  # Handle enums
            value = value.value
        setattr(db_signature, field, value)
    
    await db.commit()
    await db.refresh(db_signature)
    
    return FaultSignature.model_validate(db_signature)


@router.delete("/{signature_id}", status_code=204)
async def delete_signature(
    signature_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Delete a fault signature."""
    query = select(FaultSignatureModel).where(
        FaultSignatureModel.id == signature_id,
        FaultSignatureModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    db_signature = result.scalar_one_or_none()
    
    if not db_signature:
        raise HTTPException(status_code=404, detail="Signature not found")
    
    await db.delete(db_signature)
    await db.commit()


@router.post("/{signature_id}/publish", response_model=FaultSignature)
async def publish_signature(
    signature_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Publish a fault signature."""
    query = select(FaultSignatureModel).where(
        FaultSignatureModel.id == signature_id,
        FaultSignatureModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    db_signature = result.scalar_one_or_none()
    
    if not db_signature:
        raise HTTPException(status_code=404, detail="Signature not found")
    
    db_signature.is_published = True
    await db.commit()
    await db.refresh(db_signature)
    
    return FaultSignature.model_validate(db_signature)
