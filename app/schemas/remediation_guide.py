"""Remediation Guide schemas based on ODIS PRD specifications."""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class SampleOutput(BaseModel):
    """Sample CLI output for healthy and faulty states."""
    healthy: Optional[str] = Field(None, description="Expected output when healthy")
    faulty: Optional[str] = Field(None, description="Expected output when faulty")


class RemediationStep(BaseModel):
    """Individual step in a remediation guide."""
    step: int = Field(..., description="Step number")
    name: str = Field(..., description="Step name")
    description: str = Field(..., description="Detailed description of the step")
    action: str = Field(..., description="Action to perform")
    expected_outcome: str = Field(..., description="Expected outcome after action")
    cli_commands: Optional[List[str]] = Field(default=[], description="CLI commands to execute")
    sample_cli_output: Optional[SampleOutput] = Field(None, description="Sample outputs")
    escalation_type: Optional[str] = Field(None, description="Type of escalation if needed")
    decision_point: Optional[str] = Field(None, description="Decision logic for next step")


class RemediationGuideBase(BaseModel):
    """Base schema for remediation guides."""
    signature_id: int = Field(..., description="Associated fault signature ID")
    
    # Header metadata from markdown format
    title: Optional[str] = Field(None, description="Title of the remediation guide")
    fault_condition: Optional[str] = Field(None, description="Fault condition being addressed")
    applicable_products: Optional[str] = Field(None, description="Applicable products description")
    triggering_event: Optional[str] = Field(None, description="Event that triggers this guide")
    operational_impact: Optional[str] = Field(None, description="Impact on operations")
    related_defects: Optional[str] = Field(None, description="Related defect IDs (CSC numbers)")
    
    overview: str = Field(..., description="Overview of the remediation process")
    steps: List[RemediationStep] = Field(default=[], description="Remediation steps")
    
    # Escalation section
    escalation_condition: Optional[str] = Field(None, description="When to escalate")
    escalation_action: Optional[str] = Field(None, description="How to escalate")
    
    # Full markdown content (for export/display)
    markdown_content: Optional[str] = Field(None, description="Full markdown content of the guide")


class RemediationGuideCreate(RemediationGuideBase):
    """Schema for creating a remediation guide."""
    tenant_id: Optional[str] = Field(None, description="Tenant identifier")


class RemediationGuide(RemediationGuideBase):
    """Complete remediation guide schema."""
    id: int = Field(..., description="Unique ID")
    version: str = Field(default="1.0.0", description="Semantic version")
    tenant_id: str = Field(..., description="Tenant identifier")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    created_by: Optional[str] = Field(None, description="Creator user ID")
    
    class Config:
        from_attributes = True
