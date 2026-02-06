"""Work Queue Model for centralized task management."""
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, JSON, ForeignKey, Enum
from sqlalchemy.sql import func
from .base import Base
import enum


class WorkItemType(str, enum.Enum):
    """Types of work items in the queue."""
    ANOMALY = "anomaly"
    ALERT = "alert"
    SR_REQUEST = "sr_request"
    IC_UPDATE = "ic_update"
    PEER_REVIEW = "peer_review"
    NETWORK_EVENT = "network_event"
    HEALTH_CHECK = "health_check"
    CASE_ESCALATION = "case_escalation"


class WorkItemPriority(str, enum.Enum):
    """Priority levels for work items."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class WorkItemStatus(str, enum.Enum):
    """Status of work items."""
    NEW = "new"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    PENDING_REVIEW = "pending_review"
    RESOLVED = "resolved"
    CLOSED = "closed"


class WorkQueueItemModel(Base):
    """Model for work queue items."""
    __tablename__ = "work_queue_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Item identification
    item_id = Column(String(50), nullable=False, unique=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    
    # Classification
    item_type = Column(String(50), nullable=False, index=True)  # anomaly, alert, sr_request, etc.
    priority = Column(String(20), nullable=False, default="medium", index=True)
    status = Column(String(30), nullable=False, default="new", index=True)
    
    # Source information
    source_system = Column(String(100), nullable=True)  # e.g., "SNTC", "ThousandEyes", "Crosswork"
    source_id = Column(String(100), nullable=True)  # External reference ID
    source_url = Column(String(500), nullable=True)  # Link to source system
    
    # Related entities
    customer_id = Column(String(100), nullable=True, index=True)
    customer_name = Column(String(255), nullable=True)
    device_id = Column(String(100), nullable=True)
    device_name = Column(String(255), nullable=True)
    signature_id = Column(Integer, ForeignKey("fault_signatures.id"), nullable=True)
    
    # Assignment
    assigned_to = Column(String(255), nullable=True, index=True)
    assigned_by = Column(String(255), nullable=True)
    assigned_at = Column(DateTime(timezone=True), nullable=True)
    
    # Timing
    due_date = Column(DateTime(timezone=True), nullable=True)
    sla_target = Column(DateTime(timezone=True), nullable=True)
    
    # Additional context
    context = Column(JSON, default={})  # Flexible storage for type-specific data
    tags = Column(JSON, default=[])
    
    # Multi-tenancy
    tenant_id = Column(String(50), ForeignKey("tenants.id"), nullable=False, index=True)
    
    # Audit
    created_by = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    
    def __repr__(self):
        return f"<WorkQueueItem {self.item_id}: {self.title}>"
