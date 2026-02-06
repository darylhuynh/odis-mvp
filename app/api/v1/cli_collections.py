"""CLI Collections API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
from app.models.base import get_db
from app.models.cli_collection import CLICollectionModel
from app.schemas.cli_collection import (
    CLICollection, 
    CLICollectionCreate, 
    CLICollectionUpdate,
    CLICollectionList
)
from app.core.config import settings

router = APIRouter()


@router.get("/", response_model=CLICollectionList)
async def list_cli_collections(
    tenant_id: str = Query(default=settings.DEFAULT_TENANT, description="Tenant ID"),
    category: Optional[str] = Query(None, description="Filter by category"),
    platform: Optional[str] = Query(None, description="Filter by platform"),
    is_enabled: Optional[bool] = Query(None, description="Filter by enabled status"),
    search: Optional[str] = Query(None, description="Search in name/description"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db)
):
    """List all CLI collections with filtering and pagination."""
    query = select(CLICollectionModel).where(CLICollectionModel.tenant_id == tenant_id)
    
    if category:
        query = query.where(CLICollectionModel.category == category)
    if platform:
        query = query.where(CLICollectionModel.platform == platform)
    if is_enabled is not None:
        query = query.where(CLICollectionModel.is_enabled == is_enabled)
    if search:
        query = query.where(
            CLICollectionModel.name.ilike(f"%{search}%") | 
            CLICollectionModel.description.ilike(f"%{search}%")
        )
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Paginate
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    
    result = await db.execute(query)
    collections = result.scalars().all()
    
    return CLICollectionList(
        items=[CLICollection.model_validate(c) for c in collections],
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{collection_id}", response_model=CLICollection)
async def get_cli_collection(
    collection_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific CLI collection by ID."""
    query = select(CLICollectionModel).where(
        CLICollectionModel.id == collection_id,
        CLICollectionModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    collection = result.scalar_one_or_none()
    
    if not collection:
        raise HTTPException(status_code=404, detail="CLI collection not found")
    
    return CLICollection.model_validate(collection)


@router.post("/", response_model=CLICollection, status_code=201)
async def create_cli_collection(
    collection: CLICollectionCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new CLI collection."""
    db_collection = CLICollectionModel(
        name=collection.name,
        description=collection.description,
        category=collection.category.value,
        platform=collection.platform.value,
        commands=[cmd.model_dump() for cmd in collection.commands],
        parsers=[p.model_dump() for p in collection.parsers],
        collection_interval=collection.collection_interval,
        product_ids=collection.product_ids,
        min_software_version=collection.min_software_version,
        max_software_version=collection.max_software_version,
        tags=collection.tags,
        tenant_id=collection.tenant_id or settings.DEFAULT_TENANT
    )
    
    db.add(db_collection)
    await db.commit()
    await db.refresh(db_collection)
    
    return CLICollection.model_validate(db_collection)


@router.put("/{collection_id}", response_model=CLICollection)
async def update_cli_collection(
    collection_id: int,
    collection: CLICollectionUpdate,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Update an existing CLI collection."""
    query = select(CLICollectionModel).where(
        CLICollectionModel.id == collection_id,
        CLICollectionModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    db_collection = result.scalar_one_or_none()
    
    if not db_collection:
        raise HTTPException(status_code=404, detail="CLI collection not found")
    
    update_data = collection.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if hasattr(value, 'value'):  # Handle enums
            value = value.value
        elif field in ['commands', 'parsers'] and value is not None:
            value = [item.model_dump() if hasattr(item, 'model_dump') else item for item in value]
        setattr(db_collection, field, value)
    
    await db.commit()
    await db.refresh(db_collection)
    
    return CLICollection.model_validate(db_collection)


@router.delete("/{collection_id}", status_code=204)
async def delete_cli_collection(
    collection_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Delete a CLI collection."""
    query = select(CLICollectionModel).where(
        CLICollectionModel.id == collection_id,
        CLICollectionModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    db_collection = result.scalar_one_or_none()
    
    if not db_collection:
        raise HTTPException(status_code=404, detail="CLI collection not found")
    
    await db.delete(db_collection)
    await db.commit()


@router.post("/{collection_id}/enable", response_model=CLICollection)
async def enable_cli_collection(
    collection_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Enable a CLI collection."""
    query = select(CLICollectionModel).where(
        CLICollectionModel.id == collection_id,
        CLICollectionModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    db_collection = result.scalar_one_or_none()
    
    if not db_collection:
        raise HTTPException(status_code=404, detail="CLI collection not found")
    
    db_collection.is_enabled = True
    await db.commit()
    await db.refresh(db_collection)
    
    return CLICollection.model_validate(db_collection)
