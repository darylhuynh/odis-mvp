"""Health Playbook model - orchestrates collections, parsers, and rules."""
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from .base import Base


class HealthPlaybookModel(Base):
    """
    Health Playbook - wraps collections, parsers, and health check rules
    into a single deployable unit.
    """
    __tablename__ = "health_playbooks"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Unique identifier
    playbook_id = Column(String(50), nullable=False, unique=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    version = Column(String(20), default="1.0.0")
    description = Column(Text, nullable=False)
    
    # Classification
    category = Column(String(50), nullable=False)  # hardware, software, routing, etc.
    component = Column(String(50), nullable=False)  # OPTICS, CPU, MEMORY, ASIC, etc.
    
    # Platform targeting
    product_ids = Column(JSON, default=[])  # List of product IDs
    os_types = Column(JSON, default=[])  # IOS-XR, NX-OS, SONiC, etc.
    os_versions = Column(String(100), nullable=True)  # Version requirement
    
    # Component references - the core relationships
    collection_refs = Column(JSON, default=[])  # List of collection_id references
    parser_refs = Column(JSON, default=[])  # List of parser_id references
    rule_refs = Column(JSON, default=[])  # List of rule_id references
    
    # Execution configuration
    execution = Column(JSON, default={})  # schedule, timeout, retry policy, etc.
    
    # Deployment configuration
    deployment = Column(JSON, default={})  # target_groups, rollout_strategy, etc.
    
    # Metadata
    tags = Column(JSON, default=[])
    knowledge_refs = Column(JSON, default=[])  # Links to documentation
    created_by = Column(String(255), nullable=True)
    created_date = Column(String(20), nullable=True)
    
    # System fields
    tenant_id = Column(String(50), ForeignKey("tenants.id"), nullable=False, index=True)
    is_enabled = Column(Boolean, default=True)
    is_published = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
