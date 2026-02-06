"""Work Queue API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, case
from sqlalchemy.orm import selectinload
from typing import Optional, List
from datetime import datetime, timedelta
import uuid

from app.models.base import get_db
from app.models.work_queue import WorkQueueItemModel
from app.schemas.work_queue import (
    WorkQueueItem, WorkQueueItemCreate, WorkQueueItemUpdate,
    WorkQueueItemList, WorkQueueItemAssign, WorkQueueStats
)

router = APIRouter(tags=["Work Queue"])

# Default tenant for demo
DEFAULT_TENANT = "cisco-cx"


@router.get("/", response_model=WorkQueueItemList)
async def list_work_queue_items(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=1000),
    search: Optional[str] = None,
    item_type: Optional[str] = None,
    priority: Optional[str] = None,
    status: Optional[str] = None,
    assigned_to: Optional[str] = None,
    unassigned: Optional[bool] = None,
    customer_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """List work queue items with filtering and pagination."""
    query = select(WorkQueueItemModel).where(
        WorkQueueItemModel.tenant_id == DEFAULT_TENANT
    )
    
    # Apply filters
    if search:
        query = query.where(
            or_(
                WorkQueueItemModel.title.ilike(f"%{search}%"),
                WorkQueueItemModel.description.ilike(f"%{search}%"),
                WorkQueueItemModel.item_id.ilike(f"%{search}%"),
                WorkQueueItemModel.customer_name.ilike(f"%{search}%")
            )
        )
    
    if item_type:
        query = query.where(WorkQueueItemModel.item_type == item_type)
    
    if priority:
        query = query.where(WorkQueueItemModel.priority == priority)
    
    if status:
        query = query.where(WorkQueueItemModel.status == status)
    
    if assigned_to:
        query = query.where(WorkQueueItemModel.assigned_to == assigned_to)
    
    if unassigned:
        query = query.where(WorkQueueItemModel.assigned_to.is_(None))
    
    if customer_id:
        query = query.where(WorkQueueItemModel.customer_id == customer_id)
    
    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)
    
    # Apply ordering and pagination
    query = query.order_by(
        # Priority order: critical, high, medium, low
        case(
            (WorkQueueItemModel.priority == 'critical', 1),
            (WorkQueueItemModel.priority == 'high', 2),
            (WorkQueueItemModel.priority == 'medium', 3),
            (WorkQueueItemModel.priority == 'low', 4),
            else_=5
        ),
        WorkQueueItemModel.created_at.desc()
    )
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    items = result.scalars().all()
    
    return WorkQueueItemList(
        items=[WorkQueueItem.model_validate(item) for item in items],
        total=total or 0,
        page=page,
        page_size=page_size
    )


@router.get("/stats", response_model=WorkQueueStats)
async def get_work_queue_stats(
    db: AsyncSession = Depends(get_db)
):
    """Get work queue statistics for dashboard."""
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Base query for tenant
    base_query = select(WorkQueueItemModel).where(
        WorkQueueItemModel.tenant_id == DEFAULT_TENANT
    )
    
    # Total items (excluding closed)
    total_query = select(func.count()).select_from(
        base_query.where(WorkQueueItemModel.status != 'closed').subquery()
    )
    total_items = await db.scalar(total_query) or 0
    
    # By status
    new_query = select(func.count()).select_from(
        base_query.where(WorkQueueItemModel.status == 'new').subquery()
    )
    new_items = await db.scalar(new_query) or 0
    
    assigned_query = select(func.count()).select_from(
        base_query.where(WorkQueueItemModel.status == 'assigned').subquery()
    )
    assigned_items = await db.scalar(assigned_query) or 0
    
    in_progress_query = select(func.count()).select_from(
        base_query.where(WorkQueueItemModel.status == 'in_progress').subquery()
    )
    in_progress_items = await db.scalar(in_progress_query) or 0
    
    pending_review_query = select(func.count()).select_from(
        base_query.where(WorkQueueItemModel.status == 'pending_review').subquery()
    )
    pending_review_items = await db.scalar(pending_review_query) or 0
    
    # Resolved today
    resolved_query = select(func.count()).select_from(
        base_query.where(
            and_(
                WorkQueueItemModel.status == 'resolved',
                WorkQueueItemModel.resolved_at >= today_start
            )
        ).subquery()
    )
    resolved_today = await db.scalar(resolved_query) or 0
    
    # Overdue items
    overdue_query = select(func.count()).select_from(
        base_query.where(
            and_(
                WorkQueueItemModel.due_date < datetime.now(),
                WorkQueueItemModel.status.not_in(['resolved', 'closed'])
            )
        ).subquery()
    )
    overdue_items = await db.scalar(overdue_query) or 0
    
    # Critical and high priority
    critical_query = select(func.count()).select_from(
        base_query.where(
            and_(
                WorkQueueItemModel.priority == 'critical',
                WorkQueueItemModel.status.not_in(['resolved', 'closed'])
            )
        ).subquery()
    )
    critical_items = await db.scalar(critical_query) or 0
    
    high_query = select(func.count()).select_from(
        base_query.where(
            and_(
                WorkQueueItemModel.priority == 'high',
                WorkQueueItemModel.status.not_in(['resolved', 'closed'])
            )
        ).subquery()
    )
    high_priority_items = await db.scalar(high_query) or 0
    
    # By type
    type_query = select(
        WorkQueueItemModel.item_type,
        func.count(WorkQueueItemModel.id)
    ).where(
        and_(
            WorkQueueItemModel.tenant_id == DEFAULT_TENANT,
            WorkQueueItemModel.status.not_in(['resolved', 'closed'])
        )
    ).group_by(WorkQueueItemModel.item_type)
    
    type_result = await db.execute(type_query)
    by_type = {row[0]: row[1] for row in type_result.all()}
    
    # By assignee
    assignee_query = select(
        WorkQueueItemModel.assigned_to,
        func.count(WorkQueueItemModel.id)
    ).where(
        and_(
            WorkQueueItemModel.tenant_id == DEFAULT_TENANT,
            WorkQueueItemModel.assigned_to.isnot(None),
            WorkQueueItemModel.status.not_in(['resolved', 'closed'])
        )
    ).group_by(WorkQueueItemModel.assigned_to)
    
    assignee_result = await db.execute(assignee_query)
    by_assignee = {row[0]: row[1] for row in assignee_result.all()}
    
    return WorkQueueStats(
        total_items=total_items,
        new_items=new_items,
        assigned_items=assigned_items,
        in_progress_items=in_progress_items,
        pending_review_items=pending_review_items,
        resolved_today=resolved_today,
        overdue_items=overdue_items,
        critical_items=critical_items,
        high_priority_items=high_priority_items,
        by_type=by_type,
        by_assignee=by_assignee
    )


@router.get("/{item_id}", response_model=WorkQueueItem)
async def get_work_queue_item(
    item_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific work queue item."""
    query = select(WorkQueueItemModel).where(
        and_(
            WorkQueueItemModel.id == item_id,
            WorkQueueItemModel.tenant_id == DEFAULT_TENANT
        )
    )
    result = await db.execute(query)
    item = result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(status_code=404, detail="Work queue item not found")
    
    return WorkQueueItem.model_validate(item)


@router.post("/", response_model=WorkQueueItem)
async def create_work_queue_item(
    item_data: WorkQueueItemCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new work queue item."""
    item_id = item_data.item_id or f"WQ-{uuid.uuid4().hex[:8].upper()}"
    
    item = WorkQueueItemModel(
        item_id=item_id,
        title=item_data.title,
        description=item_data.description,
        item_type=item_data.item_type,
        priority=item_data.priority,
        status=item_data.status,
        source_system=item_data.source_system,
        source_id=item_data.source_id,
        source_url=item_data.source_url,
        customer_id=item_data.customer_id,
        customer_name=item_data.customer_name,
        device_id=item_data.device_id,
        device_name=item_data.device_name,
        signature_id=item_data.signature_id,
        assigned_to=item_data.assigned_to,
        assigned_by=item_data.assigned_by,
        due_date=item_data.due_date,
        sla_target=item_data.sla_target,
        context=item_data.context,
        tags=item_data.tags,
        tenant_id=DEFAULT_TENANT
    )
    
    if item_data.assigned_to:
        item.assigned_at = datetime.now()
    
    db.add(item)
    await db.commit()
    await db.refresh(item)
    
    return WorkQueueItem.model_validate(item)


@router.put("/{item_id}", response_model=WorkQueueItem)
async def update_work_queue_item(
    item_id: int,
    item_data: WorkQueueItemUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a work queue item."""
    query = select(WorkQueueItemModel).where(
        and_(
            WorkQueueItemModel.id == item_id,
            WorkQueueItemModel.tenant_id == DEFAULT_TENANT
        )
    )
    result = await db.execute(query)
    item = result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(status_code=404, detail="Work queue item not found")
    
    update_data = item_data.model_dump(exclude_unset=True)
    
    # Handle status change to resolved
    if update_data.get('status') == 'resolved' and item.status != 'resolved':
        item.resolved_at = datetime.now()
    
    for field, value in update_data.items():
        setattr(item, field, value)
    
    await db.commit()
    await db.refresh(item)
    
    return WorkQueueItem.model_validate(item)


@router.post("/{item_id}/assign", response_model=WorkQueueItem)
async def assign_work_queue_item(
    item_id: int,
    assignment: WorkQueueItemAssign,
    db: AsyncSession = Depends(get_db)
):
    """Assign a work queue item to a user."""
    query = select(WorkQueueItemModel).where(
        and_(
            WorkQueueItemModel.id == item_id,
            WorkQueueItemModel.tenant_id == DEFAULT_TENANT
        )
    )
    result = await db.execute(query)
    item = result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(status_code=404, detail="Work queue item not found")
    
    item.assigned_to = assignment.assigned_to
    item.assigned_by = assignment.assigned_by
    item.assigned_at = datetime.now()
    
    if item.status == 'new':
        item.status = 'assigned'
    
    await db.commit()
    await db.refresh(item)
    
    return WorkQueueItem.model_validate(item)


@router.post("/{item_id}/unassign", response_model=WorkQueueItem)
async def unassign_work_queue_item(
    item_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Remove assignment from a work queue item."""
    query = select(WorkQueueItemModel).where(
        and_(
            WorkQueueItemModel.id == item_id,
            WorkQueueItemModel.tenant_id == DEFAULT_TENANT
        )
    )
    result = await db.execute(query)
    item = result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(status_code=404, detail="Work queue item not found")
    
    item.assigned_to = None
    item.assigned_by = None
    item.assigned_at = None
    
    if item.status == 'assigned':
        item.status = 'new'
    
    await db.commit()
    await db.refresh(item)
    
    return WorkQueueItem.model_validate(item)


@router.delete("/{item_id}")
async def delete_work_queue_item(
    item_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete a work queue item."""
    query = select(WorkQueueItemModel).where(
        and_(
            WorkQueueItemModel.id == item_id,
            WorkQueueItemModel.tenant_id == DEFAULT_TENANT
        )
    )
    result = await db.execute(query)
    item = result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(status_code=404, detail="Work queue item not found")
    
    await db.delete(item)
    await db.commit()
    
    return {"message": "Work queue item deleted"}
