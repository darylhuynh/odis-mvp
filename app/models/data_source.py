"""Data Source database model."""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.sql import func
from .base import Base


class DataSourceModel(Base):
    """Data Source database model for operational data framework."""
    __tablename__ = "data_sources"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, index=True)
    description = Column(Text, nullable=True)
    
    # Source type and configuration
    source_type = Column(String(50), nullable=False)  # device, api, collector, streaming
    protocol = Column(String(50), nullable=False)  # ssh, netconf, gnmi, snmp, rest, grpc
    
    # Connection settings (encrypted/sensitive fields should use proper secrets management)
    host = Column(String(255), nullable=True)
    port = Column(Integer, nullable=True)
    
    # Authentication (reference to credentials, not stored directly)
    credential_id = Column(String(100), nullable=True)  # Reference to external credential store
    
    # Protocol-specific settings
    settings = Column(JSON, default={})  # Protocol-specific configuration
    
    # Health monitoring
    health_check_enabled = Column(Boolean, default=True)
    health_check_interval = Column(Integer, default=60)  # seconds
    last_health_check = Column(DateTime(timezone=True), nullable=True)
    health_status = Column(String(20), default="unknown")  # healthy, degraded, unhealthy, unknown
    
    # Tags and organization
    tags = Column(JSON, default=[])
    device_group = Column(String(100), nullable=True)
    
    # Multi-tenancy
    tenant_id = Column(String(50), ForeignKey("tenants.id"), nullable=False, index=True)
    
    # Metadata
    is_enabled = Column(Boolean, default=True)
    created_by = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
