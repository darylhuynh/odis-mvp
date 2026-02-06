"""Diagnostic Data Parser database model."""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.sql import func
from .base import Base


class DiagnosticParserModel(Base):
    """Diagnostic Data Parser for Health Intelligence.
    
    Parses output from CLI commands or other sources into structured data.
    Supports regex-based extraction with typed fields and validation.
    """
    __tablename__ = "diagnostic_parsers"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    parser_id = Column(String(50), nullable=False, unique=True, index=True)  # e.g., "3000001"
    name = Column(String(100), nullable=False, index=True)  # e.g., "PARSE_OPTICS_CONTROLLER"
    version = Column(String(20), default="1.0.0")
    description = Column(Text, nullable=False)
    
    # Input configuration
    input_type = Column(String(50), nullable=False)  # cli_output, gnmi_response, snmp_response
    source_format = Column(String(50), nullable=False)  # text, json, xml
    
    # Platform targeting
    os_types = Column(JSON, default=[])  # ["IOS-XR", "NX-OS", ...]
    os_versions = Column(String(100), nullable=True)  # ">=7.0.0"
    
    # Parser definition
    # parser.type: regex, textfsm, ttp, jmespath
    # parser.regex.patterns: list of pattern definitions
    parser = Column(JSON, default={})
    
    # Output schema definition
    # List of field definitions with name, type, description, unit
    output_schema = Column(JSON, default=[])
    
    # Validation rules
    # required_fields, type_checks, etc.
    validation = Column(JSON, default={})
    
    # Tags for organization
    tags = Column(JSON, default=[])
    
    # Authorship
    created_by = Column(String(255), nullable=True)
    created_date = Column(String(20), nullable=True)
    
    # Multi-tenancy
    tenant_id = Column(String(50), ForeignKey("tenants.id"), nullable=False, index=True)
    
    # Metadata
    is_enabled = Column(Boolean, default=True)
    is_published = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
