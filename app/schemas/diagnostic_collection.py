"""Diagnostic Data Collection List schemas."""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class CollectionItem(BaseModel):
    """Individual collection item within a diagnostic collection list."""
    id: str = Field(..., description="Unique collection item ID")
    name: str = Field(..., description="Collection item name")
    type: str = Field(..., description="Collection type: cli, gnmi_get, gnmi_subscribe, script, config")
    priority: str = Field(default="required", description="Priority: required, recommended, optional")
    
    # CLI configuration (when type=cli)
    cli: Optional[Dict[str, Any]] = Field(None, description="CLI configuration: command, parser_ref, timeout")
    
    # gNMI configuration (when type=gnmi_get or gnmi_subscribe)
    gnmi: Optional[Dict[str, Any]] = Field(None, description="gNMI configuration: path, origin, encoding, mode")
    
    # Script configuration (when type=script)
    script: Optional[Dict[str, Any]] = Field(None, description="Script configuration: language, interpreter, source, args, timeout")
    
    # Configuration data (when type=config)
    config: Optional[Dict[str, Any]] = Field(None, description="Configuration data for reference")
    
    # Output configuration
    output: Dict[str, Any] = Field(default={}, description="Output config: format, store_as")


class DiagnosticCollectionBase(BaseModel):
    """Base schema for diagnostic data collection lists."""
    collection_id: str = Field(..., description="Unique collection ID (e.g., 2000001)")
    name: str = Field(..., description="Collection name", max_length=100)
    version: str = Field(default="1.0.0", description="Version")
    description: str = Field(..., description="Detailed description")
    
    # Classification
    category: str = Field(..., description="Category: hardware, software, routing, etc.")
    component: str = Field(..., description="Component: OPTICS, CPU, MEMORY, etc.")
    
    # Platform targeting
    product_ids: List[str] = Field(default=[], description="Target product IDs")
    os_types: List[str] = Field(default=[], description="Target OS types")
    os_versions: Optional[str] = Field(None, description="OS version requirement (e.g., >=7.5.0)")
    
    # Collections
    collections: List[CollectionItem] = Field(default=[], description="Collection items")
    
    # Metadata
    tags: List[str] = Field(default=[], description="Tags for classification")
    created_by: Optional[str] = Field(None, description="Creator")
    created_date: Optional[str] = Field(None, description="Original creation date")


class DiagnosticCollectionCreate(DiagnosticCollectionBase):
    """Schema for creating a diagnostic collection."""
    tenant_id: Optional[str] = Field(None, description="Tenant identifier")


class DiagnosticCollectionUpdate(BaseModel):
    """Schema for updating a diagnostic collection."""
    name: Optional[str] = None
    version: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    component: Optional[str] = None
    product_ids: Optional[List[str]] = None
    os_types: Optional[List[str]] = None
    os_versions: Optional[str] = None
    collections: Optional[List[CollectionItem]] = None
    tags: Optional[List[str]] = None
    is_enabled: Optional[bool] = None


class DiagnosticCollection(DiagnosticCollectionBase):
    """Complete diagnostic collection schema."""
    id: int = Field(..., description="Database ID")
    tenant_id: str = Field(..., description="Tenant identifier")
    is_enabled: bool = Field(default=True, description="Whether collection is enabled")
    is_published: bool = Field(default=False, description="Whether collection is published")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        from_attributes = True


class DiagnosticCollectionList(BaseModel):
    """Paginated list of diagnostic collections."""
    items: List[DiagnosticCollection]
    total: int
    page: int
    page_size: int
