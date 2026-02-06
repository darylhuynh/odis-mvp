"""Health Rules API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
from app.models.base import get_db
from app.models.health_rule import HealthRuleModel
from app.schemas.health_rule import (
    HealthRule, 
    HealthRuleCreate, 
    HealthRuleUpdate,
    HealthRuleList
)
from app.core.config import settings

router = APIRouter()


@router.get("/", response_model=HealthRuleList)
async def list_health_rules(
    tenant_id: str = Query(default=settings.DEFAULT_TENANT, description="Tenant ID"),
    category: Optional[str] = Query(None, description="Filter by category"),
    metric_type: Optional[str] = Query(None, description="Filter by metric type"),
    data_source: Optional[str] = Query(None, description="Filter by data source"),
    is_enabled: Optional[bool] = Query(None, description="Filter by enabled status"),
    search: Optional[str] = Query(None, description="Search in name/description"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db)
):
    """List all health rules with filtering and pagination."""
    query = select(HealthRuleModel).where(HealthRuleModel.tenant_id == tenant_id)
    
    if category:
        query = query.where(HealthRuleModel.category == category)
    if metric_type:
        query = query.where(HealthRuleModel.metric_type == metric_type)
    if data_source:
        query = query.where(HealthRuleModel.data_source == data_source)
    if is_enabled is not None:
        query = query.where(HealthRuleModel.is_enabled == is_enabled)
    if search:
        query = query.where(
            HealthRuleModel.name.ilike(f"%{search}%") | 
            HealthRuleModel.description.ilike(f"%{search}%")
        )
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Paginate
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    
    result = await db.execute(query)
    rules = result.scalars().all()
    
    return HealthRuleList(
        items=[HealthRule.model_validate(r) for r in rules],
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{rule_id}", response_model=HealthRule)
async def get_health_rule(
    rule_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific health rule by ID."""
    query = select(HealthRuleModel).where(
        HealthRuleModel.id == rule_id,
        HealthRuleModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    rule = result.scalar_one_or_none()
    
    if not rule:
        raise HTTPException(status_code=404, detail="Health rule not found")
    
    return HealthRule.model_validate(rule)


@router.post("/", response_model=HealthRule, status_code=201)
async def create_health_rule(
    rule: HealthRuleCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new health rule."""
    db_rule = HealthRuleModel(
        name=rule.name,
        description=rule.description,
        category=rule.category.value,
        metric_type=rule.metric_type.value,
        data_source=rule.data_source.value,
        warning_threshold=rule.warning_threshold,
        critical_threshold=rule.critical_threshold,
        threshold_operator=rule.threshold_operator.value,
        threshold_unit=rule.threshold_unit,
        evaluation_interval=rule.evaluation_interval,
        evaluation_window=rule.evaluation_window,
        aggregation_method=rule.aggregation_method.value,
        conditions=rule.conditions,
        cli_commands=rule.cli_commands,
        oid_paths=rule.oid_paths,
        telemetry_paths=rule.telemetry_paths,
        product_ids=rule.product_ids,
        component=rule.component,
        tags=rule.tags,
        tenant_id=rule.tenant_id or settings.DEFAULT_TENANT
    )
    
    db.add(db_rule)
    await db.commit()
    await db.refresh(db_rule)
    
    return HealthRule.model_validate(db_rule)


@router.put("/{rule_id}", response_model=HealthRule)
async def update_health_rule(
    rule_id: int,
    rule: HealthRuleUpdate,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Update an existing health rule."""
    query = select(HealthRuleModel).where(
        HealthRuleModel.id == rule_id,
        HealthRuleModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    db_rule = result.scalar_one_or_none()
    
    if not db_rule:
        raise HTTPException(status_code=404, detail="Health rule not found")
    
    update_data = rule.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if hasattr(value, 'value'):  # Handle enums
            value = value.value
        setattr(db_rule, field, value)
    
    await db.commit()
    await db.refresh(db_rule)
    
    return HealthRule.model_validate(db_rule)


@router.delete("/{rule_id}", status_code=204)
async def delete_health_rule(
    rule_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Delete a health rule."""
    query = select(HealthRuleModel).where(
        HealthRuleModel.id == rule_id,
        HealthRuleModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    db_rule = result.scalar_one_or_none()
    
    if not db_rule:
        raise HTTPException(status_code=404, detail="Health rule not found")
    
    await db.delete(db_rule)
    await db.commit()


@router.post("/{rule_id}/enable", response_model=HealthRule)
async def enable_health_rule(
    rule_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Enable a health rule."""
    query = select(HealthRuleModel).where(
        HealthRuleModel.id == rule_id,
        HealthRuleModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    db_rule = result.scalar_one_or_none()
    
    if not db_rule:
        raise HTTPException(status_code=404, detail="Health rule not found")
    
    db_rule.is_enabled = True
    await db.commit()
    await db.refresh(db_rule)
    
    return HealthRule.model_validate(db_rule)


@router.post("/{rule_id}/disable", response_model=HealthRule)
async def disable_health_rule(
    rule_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Disable a health rule."""
    query = select(HealthRuleModel).where(
        HealthRuleModel.id == rule_id,
        HealthRuleModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    db_rule = result.scalar_one_or_none()
    
    if not db_rule:
        raise HTTPException(status_code=404, detail="Health rule not found")
    
    db_rule.is_enabled = False
    await db.commit()
    await db.refresh(db_rule)
    
    return HealthRule.model_validate(db_rule)
