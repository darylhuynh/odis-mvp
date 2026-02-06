"""Diagnostic Collection List API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from app.models.base import get_db
from app.models.diagnostic_collection import DiagnosticCollectionModel
from app.schemas.diagnostic_collection import (
    DiagnosticCollection,
    DiagnosticCollectionCreate,
    DiagnosticCollectionUpdate,
    DiagnosticCollectionList
)
from app.core.config import settings

router = APIRouter()


@router.get("/", response_model=DiagnosticCollectionList)
async def list_diagnostic_collections(
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    category: Optional[str] = Query(None),
    component: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=1000),
    db: AsyncSession = Depends(get_db)
):
    """List diagnostic collection lists with filtering."""
    query = select(DiagnosticCollectionModel).where(
        DiagnosticCollectionModel.tenant_id == tenant_id
    )
    
    if category:
        query = query.where(DiagnosticCollectionModel.category == category)
    if component:
        query = query.where(DiagnosticCollectionModel.component == component)
    if search:
        query = query.where(
            DiagnosticCollectionModel.name.ilike(f"%{search}%") |
            DiagnosticCollectionModel.description.ilike(f"%{search}%")
        )
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Paginate
    offset = (page - 1) * page_size
    query = query.order_by(DiagnosticCollectionModel.name).offset(offset).limit(page_size)
    
    result = await db.execute(query)
    items = result.scalars().all()
    
    return DiagnosticCollectionList(
        items=[DiagnosticCollection.model_validate(i) for i in items],
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{collection_id}", response_model=DiagnosticCollection)
async def get_diagnostic_collection(
    collection_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific diagnostic collection."""
    query = select(DiagnosticCollectionModel).where(
        DiagnosticCollectionModel.id == collection_id,
        DiagnosticCollectionModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    item = result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(status_code=404, detail="Collection not found")
    
    return DiagnosticCollection.model_validate(item)


@router.post("/", response_model=DiagnosticCollection, status_code=201)
async def create_diagnostic_collection(
    collection: DiagnosticCollectionCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new diagnostic collection."""
    db_item = DiagnosticCollectionModel(
        collection_id=collection.collection_id,
        name=collection.name,
        version=collection.version,
        description=collection.description,
        category=collection.category,
        component=collection.component,
        product_ids=collection.product_ids,
        os_types=collection.os_types,
        os_versions=collection.os_versions,
        collections=[c.model_dump() for c in collection.collections],
        tags=collection.tags,
        created_by=collection.created_by,
        created_date=collection.created_date,
        tenant_id=collection.tenant_id or settings.DEFAULT_TENANT
    )
    
    db.add(db_item)
    await db.commit()
    await db.refresh(db_item)
    
    return DiagnosticCollection.model_validate(db_item)


@router.put("/{collection_id}", response_model=DiagnosticCollection)
async def update_diagnostic_collection(
    collection_id: int,
    update: DiagnosticCollectionUpdate,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Update a diagnostic collection."""
    query = select(DiagnosticCollectionModel).where(
        DiagnosticCollectionModel.id == collection_id,
        DiagnosticCollectionModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    item = result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(status_code=404, detail="Collection not found")
    
    update_data = update.model_dump(exclude_unset=True)
    if 'collections' in update_data:
        update_data['collections'] = [c.model_dump() if hasattr(c, 'model_dump') else c for c in update_data['collections']]
    
    for key, value in update_data.items():
        setattr(item, key, value)
    
    await db.commit()
    await db.refresh(item)
    
    return DiagnosticCollection.model_validate(item)


@router.delete("/{collection_id}", status_code=204)
async def delete_diagnostic_collection(
    collection_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Delete a diagnostic collection."""
    query = select(DiagnosticCollectionModel).where(
        DiagnosticCollectionModel.id == collection_id,
        DiagnosticCollectionModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    item = result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(status_code=404, detail="Collection not found")
    
    await db.delete(item)
    await db.commit()
