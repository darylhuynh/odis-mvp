"""Tenant schemas for multi-tenancy support."""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class TenantBase(BaseModel):
    """Base tenant schema."""
    name: str = Field(..., description="Tenant name", max_length=100)
    description: Optional[str] = Field(None, description="Tenant description")
    is_active: bool = Field(default=True, description="Whether tenant is active")


class TenantCreate(TenantBase):
    """Schema for creating a tenant."""
    pass


class Tenant(TenantBase):
    """Complete tenant schema."""
    id: str = Field(..., description="Unique tenant identifier")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        from_attributes = True
