"""Operational Data API endpoints for browsing data from sources."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from app.models.base import get_db
from app.models.operational_data import OperationalDataModel
from app.schemas.operational_data import (
    OperationalData, 
    OperationalDataCreate, 
    OperationalDataList
)
from app.core.config import settings

router = APIRouter()


@router.get("/", response_model=OperationalDataList)
async def list_operational_data(
    tenant_id: str = Query(default=settings.DEFAULT_TENANT, description="Tenant ID"),
    data_source_id: Optional[int] = Query(None, description="Filter by data source"),
    data_type: Optional[str] = Query(None, description="Filter by data type"),
    severity: Optional[str] = Query(None, description="Filter by severity"),
    status: Optional[str] = Query(None, description="Filter by status"),
    category: Optional[str] = Query(None, description="Filter by category"),
    product_id: Optional[str] = Query(None, description="Filter by product ID"),
    search: Optional[str] = Query(None, description="Search in title/summary"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db)
):
    """List operational data records with filtering and pagination."""
    query = select(OperationalDataModel).where(OperationalDataModel.tenant_id == tenant_id)
    
    if data_source_id:
        query = query.where(OperationalDataModel.data_source_id == data_source_id)
    if data_type:
        query = query.where(OperationalDataModel.data_type == data_type)
    if severity:
        query = query.where(OperationalDataModel.severity == severity)
    if status:
        query = query.where(OperationalDataModel.status == status)
    if category:
        query = query.where(OperationalDataModel.category == category)
    if product_id:
        query = query.where(OperationalDataModel.product_id == product_id)
    if search:
        query = query.where(
            OperationalDataModel.title.ilike(f"%{search}%") | 
            OperationalDataModel.summary.ilike(f"%{search}%") |
            OperationalDataModel.record_id.ilike(f"%{search}%")
        )
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Order by external_created_at descending (newest first)
    query = query.order_by(OperationalDataModel.external_created_at.desc())
    
    # Paginate
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    
    result = await db.execute(query)
    records = result.scalars().all()
    
    return OperationalDataList(
        items=[OperationalData.model_validate(r) for r in records],
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/types")
async def get_data_types(
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Get distinct data types available."""
    query = select(OperationalDataModel.data_type).where(
        OperationalDataModel.tenant_id == tenant_id
    ).distinct()
    result = await db.execute(query)
    return [r[0] for r in result.all()]


@router.get("/sources")
async def get_data_sources(
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Get distinct data sources with data."""
    query = select(
        OperationalDataModel.data_source_id,
        OperationalDataModel.data_source_name
    ).where(
        OperationalDataModel.tenant_id == tenant_id
    ).distinct()
    result = await db.execute(query)
    return [{"id": r[0], "name": r[1]} for r in result.all()]


@router.get("/{record_id}", response_model=OperationalData)
async def get_operational_data(
    record_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific operational data record."""
    query = select(OperationalDataModel).where(
        OperationalDataModel.id == record_id,
        OperationalDataModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    record = result.scalar_one_or_none()
    
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    
    return OperationalData.model_validate(record)


@router.post("/", response_model=OperationalData, status_code=201)
async def create_operational_data(
    record: OperationalDataCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new operational data record."""
    db_record = OperationalDataModel(
        data_source_id=record.data_source_id,
        data_source_name=record.data_source_name,
        data_type=record.data_type,
        record_id=record.record_id,
        title=record.title,
        summary=record.summary,
        data=record.data,
        severity=record.severity,
        status=record.status,
        category=record.category,
        device_id=record.device_id,
        product_id=record.product_id,
        external_created_at=record.external_created_at,
        external_updated_at=record.external_updated_at,
        tenant_id=record.tenant_id or settings.DEFAULT_TENANT
    )
    
    db.add(db_record)
    await db.commit()
    await db.refresh(db_record)
    
    return OperationalData.model_validate(db_record)


@router.delete("/{record_id}", status_code=204)
async def delete_operational_data(
    record_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Delete an operational data record."""
    query = select(OperationalDataModel).where(
        OperationalDataModel.id == record_id,
        OperationalDataModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    record = result.scalar_one_or_none()
    
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    
    await db.delete(record)
    await db.commit()
