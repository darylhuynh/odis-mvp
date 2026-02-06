"""Data Source schemas for operational data framework."""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime


class SourceType(str, Enum):
    """Types of data sources."""
    DEVICE = "device"
    API = "api"
    COLLECTOR = "collector"
    STREAMING = "streaming"
    FILE = "file"


class Protocol(str, Enum):
    """Connection protocols and file formats."""
    SSH = "ssh"
    NETCONF = "netconf"
    GNMI = "gnmi"
    SNMP = "snmp"
    REST = "rest"
    GRPC = "grpc"
    KAFKA = "kafka"
    # File formats
    CSV = "csv"
    XLSX = "xlsx"
    PDF = "pdf"
    DOCX = "docx"
    JSON_FILE = "json_file"
    XML_FILE = "xml_file"


class HealthStatus(str, Enum):
    """Health status values."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


class DataSourceBase(BaseModel):
    """Base schema for data sources."""
    name: str = Field(..., description="Data source name", max_length=100)
    description: Optional[str] = Field(None, description="Data source description")
    
    # Source configuration
    source_type: SourceType = Field(..., description="Type of data source")
    protocol: Protocol = Field(..., description="Connection protocol")
    
    # Connection settings
    host: Optional[str] = Field(None, description="Host address")
    port: Optional[int] = Field(None, description="Port number")
    
    # Credential reference (not the actual credential)
    credential_id: Optional[str] = Field(None, description="Reference to credential store")
    
    # Protocol-specific settings
    settings: Dict[str, Any] = Field(default={}, description="Protocol-specific settings")
    
    # Health monitoring
    health_check_enabled: bool = Field(default=True, description="Enable health checks")
    health_check_interval: int = Field(default=60, description="Health check interval in seconds")
    
    # Organization
    tags: List[str] = Field(default=[], description="Tags for classification")
    device_group: Optional[str] = Field(None, description="Device group name")


class DataSourceCreate(DataSourceBase):
    """Schema for creating a data source."""
    tenant_id: Optional[str] = Field(None, description="Tenant identifier")


class DataSourceUpdate(BaseModel):
    """Schema for updating a data source."""
    name: Optional[str] = None
    description: Optional[str] = None
    source_type: Optional[SourceType] = None
    protocol: Optional[Protocol] = None
    host: Optional[str] = None
    port: Optional[int] = None
    credential_id: Optional[str] = None
    settings: Optional[Dict[str, Any]] = None
    health_check_enabled: Optional[bool] = None
    health_check_interval: Optional[int] = None
    tags: Optional[List[str]] = None
    device_group: Optional[str] = None
    is_enabled: Optional[bool] = None


class DataSource(DataSourceBase):
    """Complete data source schema."""
    id: int = Field(..., description="Unique ID")
    tenant_id: str = Field(..., description="Tenant identifier")
    is_enabled: bool = Field(default=True, description="Whether source is enabled")
    health_status: HealthStatus = Field(default=HealthStatus.UNKNOWN, description="Current health status")
    last_health_check: Optional[datetime] = Field(None, description="Last health check timestamp")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    created_by: Optional[str] = Field(None, description="Creator user ID")
    
    class Config:
        from_attributes = True


class DataSourceList(BaseModel):
    """Paginated list of data sources."""
    items: List[DataSource]
    total: int
    page: int
    page_size: int
