"""Health Check Rule database model."""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.sql import func
from .base import Base


class HealthCheckRuleModel(Base):
    """Health Check Rule for Health Intelligence.
    
    Defines health check rules that evaluate parsed diagnostic data
    against thresholds, ranges, patterns, and expressions.
    Triggers actions based on conditions (alerts, escalations, remediation).
    """
    __tablename__ = "health_check_rules"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    rule_id = Column(String(50), nullable=False, unique=True, index=True)  # e.g., "4000001"
    name = Column(String(100), nullable=False, index=True)
    version = Column(String(20), default="1.0.0")
    description = Column(Text, nullable=False)
    
    # Classification
    category = Column(String(50), nullable=False)  # hardware, software, routing, etc.
    component = Column(String(50), nullable=False)  # OPTICS, CPU, MEMORY, etc.
    severity = Column(String(20), nullable=False)  # CRITICAL, MAJOR, WARNING, INFO
    
    # Platform targeting
    product_ids = Column(JSON, default=[])
    os_types = Column(JSON, default=[])
    os_versions = Column(String(100), nullable=True)
    
    # Dependencies - references to collection lists and parsers
    # requires.collection_lists: list of collection list names
    # requires.parsers: list of parser names
    requires = Column(JSON, default={})
    
    # Conditions - the health check conditions
    # Each condition has: id, name, description, eval (type, threshold/range/pattern/expression/trend), result
    conditions = Column(JSON, default=[])
    
    # Actions - triggered by conditions
    # Each action has: trigger (condition id), type (alert/collect_more/escalate/remediate), priority, config
    actions = Column(JSON, default=[])
    
    # Tags for organization
    tags = Column(JSON, default=[])
    
    # Knowledge references
    knowledge_refs = Column(JSON, default=[])
    
    # Authorship
    created_by = Column(String(255), nullable=True)
    created_date = Column(String(20), nullable=True)
    
    # Multi-tenancy
    tenant_id = Column(String(50), ForeignKey("tenants.id"), nullable=False, index=True)
    
    # Metadata
    is_enabled = Column(Boolean, default=True)
    is_published = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
