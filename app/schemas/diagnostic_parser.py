"""Diagnostic Data Parser schemas."""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class ParserPattern(BaseModel):
    """Pattern definition for regex-based parsing."""
    name: str = Field(..., description="Field name to extract")
    pattern: str = Field(..., description="Regex pattern with named groups")
    type: str = Field(default="string", description="Data type: string, float, int, list, bool")
    required: bool = Field(default=False, description="Whether this field is required")


class OutputSchemaField(BaseModel):
    """Output schema field definition."""
    name: str = Field(..., description="Field name")
    type: str = Field(..., description="Data type")
    description: str = Field(..., description="Field description")
    unit: Optional[str] = Field(None, description="Unit of measurement")


class DiagnosticParserBase(BaseModel):
    """Base schema for diagnostic data parsers."""
    parser_id: str = Field(..., description="Unique parser ID (e.g., 3000001)")
    name: str = Field(..., description="Parser name (e.g., PARSE_OPTICS_CONTROLLER)", max_length=100)
    version: str = Field(default="1.0.0", description="Version")
    description: str = Field(..., description="Detailed description")
    
    # Input configuration
    input_type: str = Field(..., description="Input type: cli_output, gnmi_response, snmp_response")
    source_format: str = Field(..., description="Source format: text, json, xml")
    
    # Platform targeting
    os_types: List[str] = Field(default=[], description="Target OS types")
    os_versions: Optional[str] = Field(None, description="OS version requirement")
    
    # Parser definition
    # For regex: {"type": "regex", "regex": {"patterns": [...]}}
    # For textfsm: {"type": "textfsm", "template": "..."}
    parser: Dict[str, Any] = Field(default={}, description="Parser definition")
    
    # Output schema
    output_schema: List[OutputSchemaField] = Field(default=[], description="Output field definitions")
    
    # Validation rules
    validation: Dict[str, Any] = Field(default={}, description="Validation rules")
    
    # Metadata
    tags: List[str] = Field(default=[], description="Tags for classification")
    created_by: Optional[str] = Field(None, description="Creator")
    created_date: Optional[str] = Field(None, description="Original creation date")


class DiagnosticParserCreate(DiagnosticParserBase):
    """Schema for creating a diagnostic parser."""
    tenant_id: Optional[str] = Field(None, description="Tenant identifier")


class DiagnosticParserUpdate(BaseModel):
    """Schema for updating a diagnostic parser."""
    name: Optional[str] = None
    version: Optional[str] = None
    description: Optional[str] = None
    input_type: Optional[str] = None
    source_format: Optional[str] = None
    os_types: Optional[List[str]] = None
    os_versions: Optional[str] = None
    parser: Optional[Dict[str, Any]] = None
    output_schema: Optional[List[OutputSchemaField]] = None
    validation: Optional[Dict[str, Any]] = None
    tags: Optional[List[str]] = None
    is_enabled: Optional[bool] = None


class DiagnosticParser(DiagnosticParserBase):
    """Complete diagnostic parser schema."""
    id: int = Field(..., description="Database ID")
    tenant_id: str = Field(..., description="Tenant identifier")
    is_enabled: bool = Field(default=True, description="Whether parser is enabled")
    is_published: bool = Field(default=False, description="Whether parser is published")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        from_attributes = True


class DiagnosticParserList(BaseModel):
    """Paginated list of diagnostic parsers."""
    items: List[DiagnosticParser]
    total: int
    page: int
    page_size: int
