"""Health Rule schemas for health intelligence."""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime


class HealthCategory(str, Enum):
    """Categories for health rules."""
    CPU = "CPU"
    MEMORY = "MEMORY"
    INTERFACE = "INTERFACE"
    OPTICS = "OPTICS"
    POWER = "POWER"
    TEMPERATURE = "TEMPERATURE"
    FAN = "FAN"
    STORAGE = "STORAGE"
    PROCESS = "PROCESS"
    BGP = "BGP"
    OSPF = "OSPF"
    ISIS = "ISIS"
    MPLS = "MPLS"
    QOS = "QOS"
    OTHER = "OTHER"


class MetricType(str, Enum):
    """Types of metrics to monitor."""
    UTILIZATION = "utilization"
    ERRORS = "errors"
    DROPS = "drops"
    TEMPERATURE = "temperature"
    POWER = "power"
    RATE = "rate"
    COUNT = "count"
    LATENCY = "latency"
    AVAILABILITY = "availability"
    STATE = "state"


class DataSourceType(str, Enum):
    """Data source types for health data."""
    TELEMETRY = "telemetry"
    SNMP = "snmp"
    CLI = "cli"
    API = "api"
    SYSLOG = "syslog"


class ThresholdOperator(str, Enum):
    """Operators for threshold comparison."""
    GTE = ">="
    LTE = "<="
    GT = ">"
    LT = "<"
    EQ = "=="
    NE = "!="


class AggregationMethod(str, Enum):
    """Methods for aggregating metrics."""
    AVG = "avg"
    MAX = "max"
    MIN = "min"
    SUM = "sum"
    LAST = "last"
    COUNT = "count"
    P95 = "p95"
    P99 = "p99"


class HealthRuleBase(BaseModel):
    """Base schema for health rules."""
    name: str = Field(..., description="Rule name", max_length=100)
    description: str = Field(..., description="Rule description")
    category: HealthCategory = Field(..., description="Health category")
    metric_type: MetricType = Field(..., description="Type of metric")
    data_source: DataSourceType = Field(..., description="Data source type")
    
    # Thresholds
    warning_threshold: Optional[float] = Field(None, description="Warning threshold value")
    critical_threshold: Optional[float] = Field(None, description="Critical threshold value")
    threshold_operator: ThresholdOperator = Field(default=ThresholdOperator.GTE, description="Comparison operator")
    threshold_unit: Optional[str] = Field(None, description="Unit of measurement")
    
    # Evaluation settings
    evaluation_interval: int = Field(default=300, description="Evaluation interval in seconds")
    evaluation_window: int = Field(default=300, description="Rolling window in seconds")
    aggregation_method: AggregationMethod = Field(default=AggregationMethod.AVG, description="Aggregation method")
    
    # Data collection configuration
    conditions: List[Dict[str, Any]] = Field(default=[], description="Additional conditions")
    cli_commands: List[str] = Field(default=[], description="CLI commands for data collection")
    oid_paths: List[str] = Field(default=[], description="SNMP OID paths")
    telemetry_paths: List[str] = Field(default=[], description="Telemetry sensor paths")
    
    # Targeting
    product_ids: List[str] = Field(default=[], description="Target product IDs")
    component: Optional[str] = Field(None, description="Target component")
    tags: List[str] = Field(default=[], description="Tags for classification")


class HealthRuleCreate(HealthRuleBase):
    """Schema for creating a health rule."""
    tenant_id: Optional[str] = Field(None, description="Tenant identifier")


class HealthRuleUpdate(BaseModel):
    """Schema for updating a health rule."""
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[HealthCategory] = None
    metric_type: Optional[MetricType] = None
    data_source: Optional[DataSourceType] = None
    warning_threshold: Optional[float] = None
    critical_threshold: Optional[float] = None
    threshold_operator: Optional[ThresholdOperator] = None
    threshold_unit: Optional[str] = None
    evaluation_interval: Optional[int] = None
    evaluation_window: Optional[int] = None
    aggregation_method: Optional[AggregationMethod] = None
    conditions: Optional[List[Dict[str, Any]]] = None
    cli_commands: Optional[List[str]] = None
    oid_paths: Optional[List[str]] = None
    telemetry_paths: Optional[List[str]] = None
    product_ids: Optional[List[str]] = None
    component: Optional[str] = None
    tags: Optional[List[str]] = None
    is_enabled: Optional[bool] = None


class HealthRule(HealthRuleBase):
    """Complete health rule schema."""
    id: int = Field(..., description="Unique ID")
    version: str = Field(default="1.0.0", description="Version")
    tenant_id: str = Field(..., description="Tenant identifier")
    is_enabled: bool = Field(default=True, description="Whether rule is enabled")
    is_published: bool = Field(default=False, description="Whether rule is published")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    created_by: Optional[str] = Field(None, description="Creator user ID")
    
    class Config:
        from_attributes = True


class HealthRuleList(BaseModel):
    """Paginated list of health rules."""
    items: List[HealthRule]
    total: int
    page: int
    page_size: int
