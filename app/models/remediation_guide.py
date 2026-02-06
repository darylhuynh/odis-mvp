"""Remediation Guide database model."""
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON
from sqlalchemy.sql import func
from .base import Base


class RemediationGuideModel(Base):
    """Remediation Guide database model."""
    __tablename__ = "remediation_guides"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    signature_id = Column(Integer, ForeignKey("fault_signatures.id"), nullable=False, index=True)
    version = Column(String(20), default="1.0.0")
    
    # Header metadata (from markdown format)
    title = Column(String(255), nullable=True)
    fault_condition = Column(Text, nullable=True)
    applicable_products = Column(Text, nullable=True)
    triggering_event = Column(Text, nullable=True)
    operational_impact = Column(Text, nullable=True)
    related_defects = Column(String(255), nullable=True)
    
    overview = Column(Text, nullable=False)
    steps = Column(JSON, default=[])  # List of remediation steps
    
    # Escalation section
    escalation_condition = Column(Text, nullable=True)
    escalation_action = Column(Text, nullable=True)
    
    # Full markdown content for export/display
    markdown_content = Column(Text, nullable=True)
    
    # Multi-tenancy
    tenant_id = Column(String(50), ForeignKey("tenants.id"), nullable=False, index=True)
    
    # Metadata
    created_by = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
