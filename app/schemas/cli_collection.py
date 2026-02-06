"""CLI Collection schemas for operational data collection."""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime


class CollectionCategory(str, Enum):
    """Categories for CLI collections."""
    INVENTORY = "inventory"
    HEALTH = "health"
    CONFIG = "config"
    TROUBLESHOOTING = "troubleshooting"
    COMPLIANCE = "compliance"
    PERFORMANCE = "performance"


class Platform(str, Enum):
    """Supported platforms."""
    IOS_XR = "IOS-XR"
    NX_OS = "NX-OS"
    IOS_XE = "IOS-XE"
    IOS = "IOS"
    ASA = "ASA"
    JUNOS = "JUNOS"
    ARISTA_EOS = "ARISTA-EOS"
    GENERIC = "GENERIC"


class CLICommand(BaseModel):
    """Individual CLI command with metadata."""
    command: str = Field(..., description="CLI command to execute")
    description: Optional[str] = Field(None, description="Command description")
    timeout: int = Field(default=30, description="Command timeout in seconds")
    privileged: bool = Field(default=False, description="Requires privileged mode")
    parser_id: Optional[str] = Field(None, description="Parser to apply to output")


class ParserField(BaseModel):
    """Field definition for parsing CLI output."""
    name: str = Field(..., description="Field name")
    pattern: str = Field(..., description="Regex pattern to extract value")
    type: str = Field(default="string", description="Data type")
    description: Optional[str] = Field(None, description="Field description")


class CLIParser(BaseModel):
    """Parser definition for structured CLI output."""
    parser_id: str = Field(..., description="Unique parser identifier")
    name: str = Field(..., description="Parser name")
    pattern_type: str = Field(default="regex", description="Pattern type: regex, textfsm, ttp")
    fields: List[ParserField] = Field(default=[], description="Fields to extract")
    template: Optional[str] = Field(None, description="Template content for textfsm/ttp")


class CLICollectionBase(BaseModel):
    """Base schema for CLI collections."""
    name: str = Field(..., description="Collection name", max_length=100)
    description: str = Field(..., description="Collection description")
    category: CollectionCategory = Field(..., description="Collection category")
    platform: Platform = Field(..., description="Target platform")
    
    # Commands
    commands: List[CLICommand] = Field(default=[], description="CLI commands to execute")
    
    # Parsers
    parsers: List[CLIParser] = Field(default=[], description="Parser definitions")
    
    # Scheduling
    collection_interval: Optional[int] = Field(None, description="Auto-collection interval in seconds")
    
    # Targeting
    product_ids: List[str] = Field(default=[], description="Target product IDs")
    min_software_version: Optional[str] = Field(None, description="Minimum software version")
    max_software_version: Optional[str] = Field(None, description="Maximum software version")
    
    # Tags
    tags: List[str] = Field(default=[], description="Tags for classification")


class CLICollectionCreate(CLICollectionBase):
    """Schema for creating a CLI collection."""
    tenant_id: Optional[str] = Field(None, description="Tenant identifier")


class CLICollectionUpdate(BaseModel):
    """Schema for updating a CLI collection."""
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[CollectionCategory] = None
    platform: Optional[Platform] = None
    commands: Optional[List[CLICommand]] = None
    parsers: Optional[List[CLIParser]] = None
    collection_interval: Optional[int] = None
    product_ids: Optional[List[str]] = None
    min_software_version: Optional[str] = None
    max_software_version: Optional[str] = None
    tags: Optional[List[str]] = None
    is_enabled: Optional[bool] = None


class CLICollection(CLICollectionBase):
    """Complete CLI collection schema."""
    id: int = Field(..., description="Unique ID")
    version: str = Field(default="1.0.0", description="Version")
    tenant_id: str = Field(..., description="Tenant identifier")
    is_enabled: bool = Field(default=True, description="Whether collection is enabled")
    is_published: bool = Field(default=False, description="Whether collection is published")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    created_by: Optional[str] = Field(None, description="Creator user ID")
    
    class Config:
        from_attributes = True


class CLICollectionList(BaseModel):
    """Paginated list of CLI collections."""
    items: List[CLICollection]
    total: int
    page: int
    page_size: int
