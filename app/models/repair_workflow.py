"""Repair Workflow database model aligned with IETF/NMOP spec."""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from .base import Base


class RepairWorkflowModel(Base):
    """Repair Workflow database model aligned with IETF ietf-repair-action-workflow YANG module."""
    __tablename__ = "repair_workflows"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    signature_id = Column(Integer, ForeignKey("fault_signatures.id"), nullable=False, index=True)
    
    # Per IETF spec Section 6.3
    workflow_metadata = Column(JSON, default={})  # name, description, version
    inputs = Column(JSON, default=[])  # Workflow input variables
    action_groups = Column(JSON, default=[])  # Reusable action groups (IETF spec Section 6.6)
    steps = Column(JSON, default=[])  # Ordered workflow steps
    
    # Multi-tenancy
    tenant_id = Column(String(50), ForeignKey("tenants.id"), nullable=False, index=True)
    
    # Metadata
    created_by = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
