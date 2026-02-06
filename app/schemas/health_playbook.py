"""Health Playbook schemas."""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class ExecutionConfig(BaseModel):
    """Execution configuration for the playbook."""
    schedule: Optional[str] = Field(None, description="Cron expression or frequency (e.g., 'every_5_minutes')")
    timeout_seconds: int = Field(default=300, description="Max execution time in seconds")
    retry_policy: Optional[Dict[str, Any]] = Field(None, description="Retry configuration")
    parallel_execution: bool = Field(default=False, description="Run collections in parallel")


class DeploymentConfig(BaseModel):
    """Deployment configuration for the playbook."""
    target_groups: List[str] = Field(default=[], description="Device groups to deploy to")
    rollout_strategy: str = Field(default="immediate", description="Rollout strategy: immediate, canary, phased")
    storage: Optional[str] = Field(None, description="Where to store collected data (e.g., 'azure_blob://...')")
    notifications: Optional[Dict[str, Any]] = Field(None, description="Notification channels for alerts")


class HealthPlaybookBase(BaseModel):
    """Base schema for health playbooks."""
    playbook_id: str = Field(..., description="Unique playbook ID (e.g., PB-OPTICS-001)")
    name: str = Field(..., description="Playbook name", max_length=100)
    version: str = Field(default="1.0.0", description="Version")
    description: str = Field(..., description="Detailed description of what this playbook does")
    
    # Classification
    category: str = Field(..., description="Category: hardware, software, routing, etc.")
    component: str = Field(..., description="Component: OPTICS, CPU, MEMORY, ASIC, etc.")
    
    # Platform targeting
    product_ids: List[str] = Field(default=[], description="Target product IDs")
    os_types: List[str] = Field(default=[], description="Target OS types")
    os_versions: Optional[str] = Field(None, description="OS version requirement (e.g., >=7.5.0)")
    
    # Component references - the relationships
    collection_refs: List[str] = Field(default=[], description="Collection list IDs to execute")
    parser_refs: List[str] = Field(default=[], description="Parser IDs to apply")
    rule_refs: List[str] = Field(default=[], description="Health check rule IDs to evaluate")
    
    # Execution configuration
    execution: Optional[Dict[str, Any]] = Field(default={}, description="Execution settings")
    
    # Deployment configuration
    deployment: Optional[Dict[str, Any]] = Field(default={}, description="Deployment settings")
    
    # Metadata
    tags: List[str] = Field(default=[], description="Tags for classification")
    knowledge_refs: List[str] = Field(default=[], description="Links to documentation")
    created_by: Optional[str] = Field(None, description="Creator")
    created_date: Optional[str] = Field(None, description="Original creation date")


class HealthPlaybookCreate(HealthPlaybookBase):
    """Schema for creating a health playbook."""
    tenant_id: Optional[str] = Field(None, description="Tenant identifier")


class HealthPlaybookUpdate(BaseModel):
    """Schema for updating a health playbook."""
    name: Optional[str] = None
    version: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    component: Optional[str] = None
    product_ids: Optional[List[str]] = None
    os_types: Optional[List[str]] = None
    os_versions: Optional[str] = None
    collection_refs: Optional[List[str]] = None
    parser_refs: Optional[List[str]] = None
    rule_refs: Optional[List[str]] = None
    execution: Optional[Dict[str, Any]] = None
    deployment: Optional[Dict[str, Any]] = None
    tags: Optional[List[str]] = None
    knowledge_refs: Optional[List[str]] = None
    is_enabled: Optional[bool] = None


class HealthPlaybook(HealthPlaybookBase):
    """Complete health playbook schema."""
    id: int = Field(..., description="Database ID")
    tenant_id: str = Field(..., description="Tenant identifier")
    is_enabled: bool = Field(default=True, description="Whether playbook is enabled")
    is_published: bool = Field(default=False, description="Whether playbook is published")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        from_attributes = True


class HealthPlaybookList(BaseModel):
    """Paginated list of health playbooks."""
    items: List[HealthPlaybook]
    total: int
    page: int
    page_size: int
