"""Data Sources API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
from app.models.base import get_db
from app.models.data_source import DataSourceModel
from app.schemas.data_source import (
    DataSource, 
    DataSourceCreate, 
    DataSourceUpdate,
    DataSourceList
)
from app.core.config import settings

router = APIRouter()


@router.get("/", response_model=DataSourceList)
async def list_data_sources(
    tenant_id: str = Query(default=settings.DEFAULT_TENANT, description="Tenant ID"),
    source_type: Optional[str] = Query(None, description="Filter by source type"),
    protocol: Optional[str] = Query(None, description="Filter by protocol"),
    health_status: Optional[str] = Query(None, description="Filter by health status"),
    device_group: Optional[str] = Query(None, description="Filter by device group"),
    is_enabled: Optional[bool] = Query(None, description="Filter by enabled status"),
    search: Optional[str] = Query(None, description="Search in name/description"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db)
):
    """List all data sources with filtering and pagination."""
    query = select(DataSourceModel).where(DataSourceModel.tenant_id == tenant_id)
    
    if source_type:
        query = query.where(DataSourceModel.source_type == source_type)
    if protocol:
        query = query.where(DataSourceModel.protocol == protocol)
    if health_status:
        query = query.where(DataSourceModel.health_status == health_status)
    if device_group:
        query = query.where(DataSourceModel.device_group == device_group)
    if is_enabled is not None:
        query = query.where(DataSourceModel.is_enabled == is_enabled)
    if search:
        query = query.where(
            DataSourceModel.name.ilike(f"%{search}%") | 
            DataSourceModel.description.ilike(f"%{search}%")
        )
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Paginate
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    
    result = await db.execute(query)
    sources = result.scalars().all()
    
    return DataSourceList(
        items=[DataSource.model_validate(s) for s in sources],
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{source_id}", response_model=DataSource)
async def get_data_source(
    source_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific data source by ID."""
    query = select(DataSourceModel).where(
        DataSourceModel.id == source_id,
        DataSourceModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    source = result.scalar_one_or_none()
    
    if not source:
        raise HTTPException(status_code=404, detail="Data source not found")
    
    return DataSource.model_validate(source)


@router.post("/", response_model=DataSource, status_code=201)
async def create_data_source(
    source: DataSourceCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new data source."""
    db_source = DataSourceModel(
        name=source.name,
        description=source.description,
        source_type=source.source_type.value,
        protocol=source.protocol.value,
        host=source.host,
        port=source.port,
        credential_id=source.credential_id,
        settings=source.settings,
        health_check_enabled=source.health_check_enabled,
        health_check_interval=source.health_check_interval,
        tags=source.tags,
        device_group=source.device_group,
        tenant_id=source.tenant_id or settings.DEFAULT_TENANT
    )
    
    db.add(db_source)
    await db.commit()
    await db.refresh(db_source)
    
    return DataSource.model_validate(db_source)


@router.put("/{source_id}", response_model=DataSource)
async def update_data_source(
    source_id: int,
    source: DataSourceUpdate,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Update an existing data source."""
    query = select(DataSourceModel).where(
        DataSourceModel.id == source_id,
        DataSourceModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    db_source = result.scalar_one_or_none()
    
    if not db_source:
        raise HTTPException(status_code=404, detail="Data source not found")
    
    update_data = source.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if hasattr(value, 'value'):  # Handle enums
            value = value.value
        setattr(db_source, field, value)
    
    await db.commit()
    await db.refresh(db_source)
    
    return DataSource.model_validate(db_source)


@router.delete("/{source_id}", status_code=204)
async def delete_data_source(
    source_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Delete a data source."""
    query = select(DataSourceModel).where(
        DataSourceModel.id == source_id,
        DataSourceModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    db_source = result.scalar_one_or_none()
    
    if not db_source:
        raise HTTPException(status_code=404, detail="Data source not found")
    
    await db.delete(db_source)
    await db.commit()


@router.post("/{source_id}/enable", response_model=DataSource)
async def enable_data_source(
    source_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Enable a data source."""
    query = select(DataSourceModel).where(
        DataSourceModel.id == source_id,
        DataSourceModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    db_source = result.scalar_one_or_none()
    
    if not db_source:
        raise HTTPException(status_code=404, detail="Data source not found")
    
    db_source.is_enabled = True
    await db.commit()
    await db.refresh(db_source)
    
    return DataSource.model_validate(db_source)


@router.post("/{source_id}/check-health", response_model=DataSource)
async def check_data_source_health(
    source_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Trigger a health check for a data source."""
    from datetime import datetime
    
    query = select(DataSourceModel).where(
        DataSourceModel.id == source_id,
        DataSourceModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    db_source = result.scalar_one_or_none()
    
    if not db_source:
        raise HTTPException(status_code=404, detail="Data source not found")
    
    # In a real implementation, this would actually check connectivity
    # For now, just update the timestamp and set to healthy
    db_source.last_health_check = datetime.utcnow()
    db_source.health_status = "healthy"  # Placeholder - real check would determine status
    
    await db.commit()
    await db.refresh(db_source)
    
    return DataSource.model_validate(db_source)
