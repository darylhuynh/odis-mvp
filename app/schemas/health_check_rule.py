"""Health Check Rule schemas."""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class HealthCondition(BaseModel):
    """Health check condition definition."""
    id: str = Field(..., description="Unique condition ID")
    name: str = Field(..., description="Condition name")
    description: str = Field(..., description="Condition description")
    
    # Evaluation configuration
    # eval.type: threshold, range, pattern, expression, trend
    # For threshold: eval.threshold.field, operator, value, unit
    # For range: eval.range.field, min, max, unit
    # For pattern: eval.pattern.field, regex, match
    # For expression: eval.expression.formula, variables
    # For trend: eval.trend.field, window, direction, rate
    eval: Dict[str, Any] = Field(..., description="Evaluation configuration")
    
    # Result messages
    result: Dict[str, str] = Field(default={}, description="healthy/unhealthy messages")


class HealthAction(BaseModel):
    """Action triggered by a health condition."""
    trigger: str = Field(..., description="Condition ID that triggers this action")
    type: str = Field(..., description="Action type: alert, collect_more, escalate, remediate")
    priority: str = Field(default="scheduled", description="Priority: immediate, scheduled")
    
    # Type-specific configuration
    alert: Optional[Dict[str, Any]] = Field(None, description="Alert configuration")
    collect_more: Optional[Dict[str, Any]] = Field(None, description="Additional collection config")
    escalate: Optional[Dict[str, Any]] = Field(None, description="Escalation configuration")
    remediate: Optional[Dict[str, Any]] = Field(None, description="Remediation workflow reference")


class HealthCheckRuleBase(BaseModel):
    """Base schema for health check rules."""
    rule_id: str = Field(..., description="Unique rule ID (e.g., 4000001)")
    name: str = Field(..., description="Rule name", max_length=100)
    version: str = Field(default="1.0.0", description="Version")
    description: str = Field(..., description="Detailed description")
    
    # Classification
    category: str = Field(..., description="Category: hardware, software, routing, etc.")
    component: str = Field(..., description="Component: OPTICS, CPU, MEMORY, etc.")
    severity: str = Field(..., description="Severity: CRITICAL, MAJOR, WARNING, INFO")
    
    # Platform targeting
    product_ids: List[str] = Field(default=[], description="Target product IDs")
    os_types: List[str] = Field(default=[], description="Target OS types")
    os_versions: Optional[str] = Field(None, description="OS version requirement")
    
    # Dependencies
    requires: Dict[str, List[str]] = Field(default={}, description="Required collection_lists and parsers")
    
    # Conditions and Actions
    conditions: List[HealthCondition] = Field(default=[], description="Health check conditions")
    actions: List[HealthAction] = Field(default=[], description="Actions triggered by conditions")
    
    # Metadata
    tags: List[str] = Field(default=[], description="Tags for classification")
    knowledge_refs: List[str] = Field(default=[], description="Knowledge base references")
    created_by: Optional[str] = Field(None, description="Creator")
    created_date: Optional[str] = Field(None, description="Original creation date")


class HealthCheckRuleCreate(HealthCheckRuleBase):
    """Schema for creating a health check rule."""
    tenant_id: Optional[str] = Field(None, description="Tenant identifier")


class HealthCheckRuleUpdate(BaseModel):
    """Schema for updating a health check rule."""
    name: Optional[str] = None
    version: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    component: Optional[str] = None
    severity: Optional[str] = None
    product_ids: Optional[List[str]] = None
    os_types: Optional[List[str]] = None
    os_versions: Optional[str] = None
    requires: Optional[Dict[str, List[str]]] = None
    conditions: Optional[List[HealthCondition]] = None
    actions: Optional[List[HealthAction]] = None
    tags: Optional[List[str]] = None
    knowledge_refs: Optional[List[str]] = None
    is_enabled: Optional[bool] = None


class HealthCheckRule(HealthCheckRuleBase):
    """Complete health check rule schema."""
    id: int = Field(..., description="Database ID")
    tenant_id: str = Field(..., description="Tenant identifier")
    is_enabled: bool = Field(default=True, description="Whether rule is enabled")
    is_published: bool = Field(default=False, description="Whether rule is published")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        from_attributes = True


class HealthCheckRuleList(BaseModel):
    """Paginated list of health check rules."""
    items: List[HealthCheckRule]
    total: int
    page: int
    page_size: int
