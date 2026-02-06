"""Operational Data database model for storing data from external sources."""
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON
from sqlalchemy.sql import func
from .base import Base


class OperationalDataModel(Base):
    """Operational Data record - stores data retrieved from data sources."""
    __tablename__ = "operational_data"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Source reference
    data_source_id = Column(Integer, ForeignKey("data_sources.id"), nullable=False, index=True)
    data_source_name = Column(String(100), nullable=False)  # Denormalized for quick display
    
    # Data classification
    data_type = Column(String(50), nullable=False, index=True)  # support_case, lifecycle, rma, telemetry, etc.
    record_id = Column(String(100), nullable=False, index=True)  # External ID (SR number, PID, etc.)
    
    # Content
    title = Column(String(255), nullable=False)
    summary = Column(Text, nullable=True)
    data = Column(JSON, default={})  # Full data payload
    
    # Categorization
    severity = Column(String(20), nullable=True)
    status = Column(String(50), nullable=True)
    category = Column(String(100), nullable=True)
    
    # Related entities
    device_id = Column(String(100), nullable=True)  # Related device/serial
    product_id = Column(String(100), nullable=True)  # Related PID
    
    # Timestamps
    external_created_at = Column(DateTime(timezone=True), nullable=True)  # When created in source system
    external_updated_at = Column(DateTime(timezone=True), nullable=True)  # When updated in source system
    
    # Multi-tenancy
    tenant_id = Column(String(50), ForeignKey("tenants.id"), nullable=False, index=True)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
