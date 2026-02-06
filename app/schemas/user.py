"""User schemas for authentication."""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    """Base user schema."""
    email: str = Field(..., description="User email")
    full_name: Optional[str] = Field(None, description="Full name")
    is_active: bool = Field(default=True, description="Whether user is active")
    role: str = Field(default="viewer", description="User role: admin, editor, viewer")


class UserCreate(UserBase):
    """Schema for creating a user."""
    password: str = Field(..., description="User password", min_length=8)
    tenant_id: str = Field(..., description="Tenant identifier")


class User(UserBase):
    """Complete user schema."""
    id: int = Field(..., description="Unique user ID")
    tenant_id: str = Field(..., description="Tenant identifier")
    created_at: datetime = Field(..., description="Creation timestamp")
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    """JWT token schema."""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Token payload data."""
    email: Optional[str] = None
    tenant_id: Optional[str] = None
