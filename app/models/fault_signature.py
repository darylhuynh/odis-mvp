"""Fault Signature database model aligned with IETF/NMOP spec."""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.sql import func
from .base import Base


class FaultSignatureModel(Base):
    """Fault Signature database model aligned with IETF fault-signature YANG module."""
    __tablename__ = "fault_signatures"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, index=True)
    schema_version = Column(String(20), default="0.0.1")  # Schema format version
    version = Column(String(20), default="1.0.0")
    
    # Classification (per IETF spec Section 5.4)
    severity = Column(String(20), nullable=False)  # CRITICAL, MAJOR, WARNING, MINOR, UNKNOWN
    priority = Column(Integer, default=5)  # 1=highest, 10=lowest (IETF spec)
    symptom = Column(String(100), nullable=True)  # OpenConfig alarm symptom (IETF spec)
    
    # Description
    description = Column(Text, nullable=False)
    
    # Applicability (per IETF spec Section 5.4)
    product_ids = Column(JSON, default=[])  # List of product IDs (regex allowed)
    os_versions = Column(JSON, default=[])  # List of OS versions (IETF spec)
    component = Column(String(50), nullable=False)
    
    # Categorization
    tags = Column(JSON, default=[])  # List of tags
    
    # Detection logic (per IETF spec Section 5.5)
    # Now stores full Conditions object with logic, logic_lookback_time, events
    conditions = Column(JSON, default={})
    
    # Cross-references to related artifacts
    remediation_ref = Column(Integer, nullable=True)  # Reference ID to remediation guide
    workflow_ref = Column(Integer, nullable=True)  # Reference ID to repair workflow
    
    # Linkage to RAW (per IETF spec Section 5.7)
    corresponding_raw = Column(String(100), nullable=True)
    
    # Multi-tenancy
    tenant_id = Column(String(50), ForeignKey("tenants.id"), nullable=False, index=True)
    
    # Metadata
    is_published = Column(Boolean, default=False)
    created_by = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
