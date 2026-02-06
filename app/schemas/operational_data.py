"""Operational Data schemas for data browsing."""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class OperationalDataBase(BaseModel):
    """Base schema for operational data records."""
    data_source_id: int = Field(..., description="Source data source ID")
    data_source_name: str = Field(..., description="Source name for display")
    data_type: str = Field(..., description="Type of data (support_case, lifecycle, rma, etc.)")
    record_id: str = Field(..., description="External record ID")
    title: str = Field(..., description="Record title/subject")
    summary: Optional[str] = Field(None, description="Brief summary")
    data: Dict[str, Any] = Field(default={}, description="Full data payload")
    severity: Optional[str] = Field(None, description="Severity level")
    status: Optional[str] = Field(None, description="Current status")
    category: Optional[str] = Field(None, description="Category")
    device_id: Optional[str] = Field(None, description="Related device/serial")
    product_id: Optional[str] = Field(None, description="Related product ID")
    external_created_at: Optional[datetime] = Field(None, description="Creation time in source")
    external_updated_at: Optional[datetime] = Field(None, description="Update time in source")


class OperationalDataCreate(OperationalDataBase):
    """Schema for creating operational data records."""
    tenant_id: Optional[str] = Field(None, description="Tenant identifier")


class OperationalData(OperationalDataBase):
    """Complete operational data schema."""
    id: int = Field(..., description="Unique ID")
    tenant_id: str = Field(..., description="Tenant identifier")
    created_at: datetime = Field(..., description="Record creation timestamp")
    updated_at: datetime = Field(..., description="Record update timestamp")
    
    class Config:
        from_attributes = True


class OperationalDataList(BaseModel):
    """Paginated list of operational data."""
    items: List[OperationalData]
    total: int
    page: int
    page_size: int
