"""Diagnostic Data Collection List database model."""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.sql import func
from .base import Base


class DiagnosticCollectionModel(Base):
    """Diagnostic Data Collection List for Health Intelligence.
    
    Comprehensive diagnostic data collection definition supporting:
    - CLI-based collections
    - gNMI GET operations
    - gNMI SUBSCRIBE (streaming telemetry)
    """
    __tablename__ = "diagnostic_collections"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    collection_id = Column(String(50), nullable=False, unique=True, index=True)  # e.g., "2000001"
    name = Column(String(100), nullable=False, index=True)
    version = Column(String(20), default="1.0.0")
    description = Column(Text, nullable=False)
    
    # Classification
    category = Column(String(50), nullable=False)  # hardware, software, routing, etc.
    component = Column(String(50), nullable=False)  # OPTICS, CPU, MEMORY, etc.
    
    # Platform targeting
    product_ids = Column(JSON, default=[])  # ["8201-SYS", "8808-SYS", ...]
    os_types = Column(JSON, default=[])  # ["IOS-XR", "NX-OS", ...]
    os_versions = Column(String(100), nullable=True)  # ">=7.5.0"
    
    # Collections - the actual data collection definitions
    # Each collection has: id, name, type (cli/gnmi_get/gnmi_subscribe), priority, config, output
    collections = Column(JSON, default=[])
    
    # Tags for organization
    tags = Column(JSON, default=[])
    
    # Authorship
    created_by = Column(String(255), nullable=True)
    created_date = Column(String(20), nullable=True)  # Original creation date
    
    # Multi-tenancy
    tenant_id = Column(String(50), ForeignKey("tenants.id"), nullable=False, index=True)
    
    # Metadata
    is_enabled = Column(Boolean, default=True)
    is_published = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
