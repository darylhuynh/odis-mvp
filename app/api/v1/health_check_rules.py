"""Health Check Rule API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from app.models.base import get_db
from app.models.health_check_rule import HealthCheckRuleModel
from app.schemas.health_check_rule import (
    HealthCheckRule,
    HealthCheckRuleCreate,
    HealthCheckRuleUpdate,
    HealthCheckRuleList
)
from app.core.config import settings

router = APIRouter()


@router.get("/", response_model=HealthCheckRuleList)
async def list_health_check_rules(
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    category: Optional[str] = Query(None),
    component: Optional[str] = Query(None),
    severity: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=1000),
    db: AsyncSession = Depends(get_db)
):
    """List health check rules with filtering."""
    query = select(HealthCheckRuleModel).where(
        HealthCheckRuleModel.tenant_id == tenant_id
    )
    
    if category:
        query = query.where(HealthCheckRuleModel.category == category)
    if component:
        query = query.where(HealthCheckRuleModel.component == component)
    if severity:
        query = query.where(HealthCheckRuleModel.severity == severity)
    if search:
        query = query.where(
            HealthCheckRuleModel.name.ilike(f"%{search}%") |
            HealthCheckRuleModel.description.ilike(f"%{search}%")
        )
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Paginate
    offset = (page - 1) * page_size
    query = query.order_by(HealthCheckRuleModel.name).offset(offset).limit(page_size)
    
    result = await db.execute(query)
    items = result.scalars().all()
    
    return HealthCheckRuleList(
        items=[HealthCheckRule.model_validate(i) for i in items],
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{rule_id}", response_model=HealthCheckRule)
async def get_health_check_rule(
    rule_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific health check rule."""
    query = select(HealthCheckRuleModel).where(
        HealthCheckRuleModel.id == rule_id,
        HealthCheckRuleModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    item = result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(status_code=404, detail="Health check rule not found")
    
    return HealthCheckRule.model_validate(item)


@router.post("/", response_model=HealthCheckRule, status_code=201)
async def create_health_check_rule(
    rule: HealthCheckRuleCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new health check rule."""
    db_item = HealthCheckRuleModel(
        rule_id=rule.rule_id,
        name=rule.name,
        version=rule.version,
        description=rule.description,
        category=rule.category,
        component=rule.component,
        severity=rule.severity,
        product_ids=rule.product_ids,
        os_types=rule.os_types,
        os_versions=rule.os_versions,
        requires=rule.requires,
        conditions=[c.model_dump() for c in rule.conditions],
        actions=[a.model_dump() for a in rule.actions],
        tags=rule.tags,
        knowledge_refs=rule.knowledge_refs,
        created_by=rule.created_by,
        created_date=rule.created_date,
        tenant_id=rule.tenant_id or settings.DEFAULT_TENANT
    )
    
    db.add(db_item)
    await db.commit()
    await db.refresh(db_item)
    
    return HealthCheckRule.model_validate(db_item)


@router.put("/{rule_id}", response_model=HealthCheckRule)
async def update_health_check_rule(
    rule_id: int,
    update: HealthCheckRuleUpdate,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Update a health check rule."""
    query = select(HealthCheckRuleModel).where(
        HealthCheckRuleModel.id == rule_id,
        HealthCheckRuleModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    item = result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(status_code=404, detail="Health check rule not found")
    
    update_data = update.model_dump(exclude_unset=True)
    if 'conditions' in update_data:
        update_data['conditions'] = [c.model_dump() if hasattr(c, 'model_dump') else c for c in update_data['conditions']]
    if 'actions' in update_data:
        update_data['actions'] = [a.model_dump() if hasattr(a, 'model_dump') else a for a in update_data['actions']]
    
    for key, value in update_data.items():
        setattr(item, key, value)
    
    await db.commit()
    await db.refresh(item)
    
    return HealthCheckRule.model_validate(item)


@router.delete("/{rule_id}", status_code=204)
async def delete_health_check_rule(
    rule_id: int,
    tenant_id: str = Query(default=settings.DEFAULT_TENANT),
    db: AsyncSession = Depends(get_db)
):
    """Delete a health check rule."""
    query = select(HealthCheckRuleModel).where(
        HealthCheckRuleModel.id == rule_id,
        HealthCheckRuleModel.tenant_id == tenant_id
    )
    result = await db.execute(query)
    item = result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(status_code=404, detail="Health check rule not found")
    
    await db.delete(item)
    await db.commit()
