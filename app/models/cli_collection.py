"""CLI Collection database model."""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.sql import func
from .base import Base


class CLICollectionModel(Base):
    """CLI Collection database model for operational data collection."""
    __tablename__ = "cli_collections"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, index=True)
    version = Column(String(20), default="1.0.0")
    description = Column(Text, nullable=False)
    
    # Collection configuration
    category = Column(String(50), nullable=False)  # inventory, health, config, troubleshooting
    platform = Column(String(50), nullable=False)  # IOS-XR, NX-OS, IOS-XE, etc.
    
    # Commands
    commands = Column(JSON, default=[])  # List of CLI commands with metadata
    
    # Parsing configuration
    parsers = Column(JSON, default=[])  # Parser definitions for structured output
    
    # Scheduling (for automated collection)
    collection_interval = Column(Integer, nullable=True)  # seconds, null = on-demand only
    
    # Product targeting
    product_ids = Column(JSON, default=[])
    min_software_version = Column(String(50), nullable=True)
    max_software_version = Column(String(50), nullable=True)
    
    # Tags for organization
    tags = Column(JSON, default=[])
    
    # Multi-tenancy
    tenant_id = Column(String(50), ForeignKey("tenants.id"), nullable=False, index=True)
    
    # Metadata
    is_enabled = Column(Boolean, default=True)
    is_published = Column(Boolean, default=False)
    created_by = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
