"""Tenants API endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import uuid
from app.models.base import get_db
from app.models.tenant import TenantModel
from app.schemas.tenant import Tenant, TenantCreate

router = APIRouter()


@router.get("/", response_model=List[Tenant])
async def list_tenants(db: AsyncSession = Depends(get_db)):
    """List all tenants."""
    query = select(TenantModel)
    result = await db.execute(query)
    tenants = result.scalars().all()
    return [Tenant.model_validate(t) for t in tenants]


@router.get("/{tenant_id}", response_model=Tenant)
async def get_tenant(tenant_id: str, db: AsyncSession = Depends(get_db)):
    """Get a specific tenant."""
    query = select(TenantModel).where(TenantModel.id == tenant_id)
    result = await db.execute(query)
    tenant = result.scalar_one_or_none()
    
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    
    return Tenant.model_validate(tenant)


@router.post("/", response_model=Tenant, status_code=201)
async def create_tenant(tenant: TenantCreate, db: AsyncSession = Depends(get_db)):
    """Create a new tenant."""
    tenant_id = str(uuid.uuid4())[:8]
    
    db_tenant = TenantModel(
        id=tenant_id,
        name=tenant.name,
        description=tenant.description,
        is_active=tenant.is_active
    )
    
    db.add(db_tenant)
    await db.commit()
    await db.refresh(db_tenant)
    
    return Tenant.model_validate(db_tenant)


@router.delete("/{tenant_id}", status_code=204)
async def delete_tenant(tenant_id: str, db: AsyncSession = Depends(get_db)):
    """Delete a tenant."""
    query = select(TenantModel).where(TenantModel.id == tenant_id)
    result = await db.execute(query)
    tenant = result.scalar_one_or_none()
    
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    
    await db.delete(tenant)
    await db.commit()
