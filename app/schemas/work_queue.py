"""Pydantic schemas for Work Queue items."""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class WorkItemType(str, Enum):
    """Types of work items."""
    ANOMALY = "anomaly"
    ALERT = "alert"
    SR_REQUEST = "sr_request"
    IC_UPDATE = "ic_update"
    PEER_REVIEW = "peer_review"
    NETWORK_EVENT = "network_event"
    HEALTH_CHECK = "health_check"
    CASE_ESCALATION = "case_escalation"


class WorkItemPriority(str, Enum):
    """Priority levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class WorkItemStatus(str, Enum):
    """Status values."""
    NEW = "new"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    PENDING_REVIEW = "pending_review"
    RESOLVED = "resolved"
    CLOSED = "closed"


class WorkQueueItemBase(BaseModel):
    """Base schema for work queue items."""
    title: str = Field(..., max_length=255)
    description: Optional[str] = None
    item_type: str = Field(..., description="Type: anomaly, alert, sr_request, ic_update, peer_review, network_event, health_check, case_escalation")
    priority: str = Field(default="medium", description="Priority: critical, high, medium, low")
    status: str = Field(default="new", description="Status: new, assigned, in_progress, pending_review, resolved, closed")
    
    source_system: Optional[str] = None
    source_id: Optional[str] = None
    source_url: Optional[str] = None
    
    customer_id: Optional[str] = None
    customer_name: Optional[str] = None
    device_id: Optional[str] = None
    device_name: Optional[str] = None
    signature_id: Optional[int] = None
    
    assigned_to: Optional[str] = None
    assigned_by: Optional[str] = None
    
    due_date: Optional[datetime] = None
    sla_target: Optional[datetime] = None
    
    context: Dict[str, Any] = Field(default_factory=dict)
    tags: List[str] = Field(default_factory=list)


class WorkQueueItemCreate(WorkQueueItemBase):
    """Schema for creating a work queue item."""
    item_id: Optional[str] = None  # Auto-generated if not provided


class WorkQueueItemUpdate(BaseModel):
    """Schema for updating a work queue item."""
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    assigned_to: Optional[str] = None
    assigned_by: Optional[str] = None
    due_date: Optional[datetime] = None
    context: Optional[Dict[str, Any]] = None
    tags: Optional[List[str]] = None


class WorkQueueItemAssign(BaseModel):
    """Schema for assigning a work queue item."""
    assigned_to: str
    assigned_by: Optional[str] = None


class WorkQueueItem(WorkQueueItemBase):
    """Full work queue item response schema."""
    id: int
    item_id: str
    tenant_id: str
    assigned_at: Optional[datetime] = None
    created_by: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class WorkQueueItemList(BaseModel):
    """Paginated list of work queue items."""
    items: List[WorkQueueItem]
    total: int
    page: int
    page_size: int


class WorkQueueStats(BaseModel):
    """Statistics for work queue dashboard."""
    total_items: int = 0
    new_items: int = 0
    assigned_items: int = 0
    in_progress_items: int = 0
    pending_review_items: int = 0
    resolved_today: int = 0
    overdue_items: int = 0
    critical_items: int = 0
    high_priority_items: int = 0
    by_type: Dict[str, int] = Field(default_factory=dict)
    by_assignee: Dict[str, int] = Field(default_factory=dict)
