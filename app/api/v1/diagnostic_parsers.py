"""Diagnostic Parser API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from app.models.base import get_db
from app.models.diagnostic_parser import DiagnosticParserModel
from app.schemas.diagnostic_parser import (
    DiagnosticParser,
    DiagnosticParserCreate,
    DiagnosticParserUpdate,
    DiagnosticParserList
)
from app.core.config import settings

router = APIRouter()


@router.get("/", response_model=DiagnosticParserList)
async def list_diagnostic_parsers(
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    input_type: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=1000),
    db: AsyncSession = Depends(get_db)
):
    """List diagnostic parsers with filtering."""
    query = select(DiagnosticParserModel).where(
        DiagnosticParserModel.tenant_id == tenant_id
    )
    
    if input_type:
        query = query.where(DiagnosticParserModel.input_type == input_type)
    if search:
        query = query.where(
            DiagnosticParserModel.name.ilike(f"%{search}%") |
            DiagnosticParserModel.description.ilike(f"%{search}%")
        )
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Paginate
    offset = (page - 1) * page_size
    query = query.order_by(DiagnosticParserModel.name).offset(offset).limit(page_size)
    
    result = await db.execute(query)
    items = result.scalars().all()
    
    return DiagnosticParserList(
        items=[DiagnosticParser.model_validate(i) for i in items],
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{parser_id}", response_model=DiagnosticParser)
async def get_diagnostic_parser(
    parser_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific diagnostic parser."""
    query = select(DiagnosticParserModel).where(
        DiagnosticParserModel.id == parser_id,
        DiagnosticParserModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    item = result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(status_code=404, detail="Parser not found")
    
    return DiagnosticParser.model_validate(item)


@router.post("/", response_model=DiagnosticParser, status_code=201)
async def create_diagnostic_parser(
    parser: DiagnosticParserCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new diagnostic parser."""
    db_item = DiagnosticParserModel(
        parser_id=parser.parser_id,
        name=parser.name,
        version=parser.version,
        description=parser.description,
        input_type=parser.input_type,
        source_format=parser.source_format,
        os_types=parser.os_types,
        os_versions=parser.os_versions,
        parser=parser.parser,
        output_schema=[s.model_dump() for s in parser.output_schema],
        validation=parser.validation,
        tags=parser.tags,
        created_by=parser.created_by,
        created_date=parser.created_date,
        tenant_id=parser.tenant_id or settings.DEFAULT_TENANT
    )
    
    db.add(db_item)
    await db.commit()
    await db.refresh(db_item)
    
    return DiagnosticParser.model_validate(db_item)


@router.put("/{parser_id}", response_model=DiagnosticParser)
async def update_diagnostic_parser(
    parser_id: int,
    update: DiagnosticParserUpdate,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Update a diagnostic parser."""
    query = select(DiagnosticParserModel).where(
        DiagnosticParserModel.id == parser_id,
        DiagnosticParserModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    item = result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(status_code=404, detail="Parser not found")
    
    update_data = update.model_dump(exclude_unset=True)
    if 'output_schema' in update_data:
        update_data['output_schema'] = [s.model_dump() if hasattr(s, 'model_dump') else s for s in update_data['output_schema']]
    
    for key, value in update_data.items():
        setattr(item, key, value)
    
    await db.commit()
    await db.refresh(item)
    
    return DiagnosticParser.model_validate(item)


@router.delete("/{parser_id}", status_code=204)
async def delete_diagnostic_parser(
    parser_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Delete a diagnostic parser."""
    query = select(DiagnosticParserModel).where(
        DiagnosticParserModel.id == parser_id,
        DiagnosticParserModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    item = result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(status_code=404, detail="Parser not found")
    
    await db.delete(item)
    await db.commit()
