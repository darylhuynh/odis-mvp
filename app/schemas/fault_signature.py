"""Fault Signature schemas aligned with IETF/NMOP fault-intelligence-data-models.

Reference: https://wwwin-github.cisco.com/spa-ie/fault-intelligence-data-models/
YANG Module: ietf-fault-signature
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime


class SeverityLevel(str, Enum):
    """Alarm severity levels aligned with OPENCONFIG_ALARM_SEVERITY."""
    CRITICAL = "CRITICAL"
    MAJOR = "MAJOR"
    WARNING = "WARNING"
    MINOR = "MINOR"
    UNKNOWN = "UNKNOWN"


class ComponentType(str, Enum):
    """Component categories affected by faults."""
    FAN = "FAN"
    PSU = "PSU"
    CHASSIS = "CHASSIS"
    LINECARD = "LINECARD"
    FABRIC = "FABRIC"
    OPTICS = "OPTICS"
    CPU = "CPU"
    MEMORY = "MEMORY"
    STORAGE = "STORAGE"
    INTERFACE = "INTERFACE"
    SOFTWARE = "SOFTWARE"
    OTHER = "OTHER"


class EventType(str, Enum):
    """Types of events that can trigger fault detection (extensible identity)."""
    SYSLOG = "syslog"
    SNMP_TRAP = "snmp_trap"
    TELEMETRY = "telemetry"
    CLI_OUTPUT = "cli_output"
    API_RESPONSE = "api_response"
    ALARM = "alarm"
    STATE_COUNTER = "state_counter"


class EvaluationType(str, Enum):
    """Types of evaluation rules (extensible identity)."""
    REGEX = "regex"
    THRESHOLD = "threshold"
    STATE_MATCH = "state_match"
    EQUALS = "equals"


class ThresholdOperator(str, Enum):
    """Operators for threshold evaluation."""
    LT = "lt"
    LE = "le"
    EQ = "eq"
    GE = "ge"
    GT = "gt"


# ============================================================================
# Event Parameter Extraction (per IETF spec Section 5.6.1)
# ============================================================================
class EventParameter(BaseModel):
    """Parameter extracted from event pattern match.
    
    Per IETF spec: parameters with type, name, source, description
    """
    type: str = Field(default="extract_to_variable", description="Parameter extraction type")
    name: str = Field(..., description="Parameter name (variable name)")
    source: str = Field(..., description="Source expression for extraction (e.g., match.group(1))")
    description: Optional[str] = Field(None, description="Parameter description")


# ============================================================================
# Clear Event (per IETF spec Section 5.6.2)
# ============================================================================
class ClearEvent(BaseModel):
    """Configuration for auto-clearing the fault.
    
    Per IETF spec Section 5.6.2:
    - pattern: Evaluation pattern that identifies the clear condition
    - lookback_period: Time window in seconds for clear event validity
    """
    pattern: str = Field(..., description="Regex pattern to match clear event")
    lookback_period: int = Field(
        default=1200, 
        description="Time window (seconds) during which clear event is valid"
    )


# ============================================================================
# Evaluation Container (per IETF spec Section 5.6.1)
# ============================================================================
class Evaluation(BaseModel):
    """Evaluation rule for determining event match.
    
    Per IETF spec: evaluation contains type, value, and optional parameters
    """
    type: EvaluationType = Field(default=EvaluationType.REGEX, description="Evaluation rule type")
    value: str = Field(..., description="Pattern or threshold value for evaluation")
    parameters: Optional[List[EventParameter]] = Field(
        default=[], 
        description="Parameters to extract from pattern match"
    )
    # Threshold-specific fields (when type=threshold)
    operator: Optional[ThresholdOperator] = Field(None, description="Comparison operator for threshold")
    threshold_value: Optional[float] = Field(None, description="Threshold value for comparison")


# ============================================================================
# Event Definition (per IETF spec Section 5.6)
# ============================================================================
class EventDefinition(BaseModel):
    """Event definition for fault detection.
    
    Per IETF spec Section 5.6:
    - id: Unique identifier within signature (referenced by logic expression)
    - type: Data source type (syslog, alarm, telemetry, etc.)
    - path: Data source specification
    - message_type: Message type identifier (for syslog)
    - message_sample: Sample message for reference
    - evaluation: Single evaluation rule
    - match_count: Number of positive evaluations needed
    - match_period: Time window for accumulating matches
    - clear_event: Optional clear criteria
    """
    id: int = Field(..., description="Unique identifier referenced in logic expression")
    type: EventType = Field(..., description="Event source type")
    path: Optional[str] = Field(default="syslog", description="Data source path/location")
    
    # Syslog-specific fields (per IETF spec type-params)
    message_type: Optional[str] = Field(None, description="Message type identifier (e.g., PKT_INFRA-FM-2-FAULT_CRITICAL)")
    message_sample: Optional[str] = Field(None, description="Sample message for reference")
    
    # Evaluation rule
    evaluation: Evaluation = Field(..., description="Evaluation rule for matching")
    
    # Match configuration
    match_count: int = Field(default=1, description="Minimum matches required")
    match_period: int = Field(default=0, description="Time window (seconds) for match accumulation; 0 = instant")
    
    # Clear event (optional)
    clear_event: Optional[ClearEvent] = Field(None, description="Clear event configuration")


# ============================================================================
# Conditions (per IETF spec Section 5.5)
# ============================================================================
class Conditions(BaseModel):
    """Conditions for fault detection with logic expression.
    
    Per IETF spec Section 5.5:
    - logic: Boolean logic expression (e.g., "1 OR 2", "(1 AND 2) OR 3")
    - logic_lookback_time: Correlation window for events
    - events: List of event definitions
    """
    logic: str = Field(
        default="1", 
        description="Boolean expression over event IDs (e.g., '1', '1 AND 2', '(1 OR 2) AND 3')"
    )
    logic_lookback_time: Optional[int] = Field(
        default=120,
        description="Time window (seconds) for correlating events in logic expression"
    )
    events: List[EventDefinition] = Field(
        default=[], 
        description="Event definitions referenced by the logic expression"
    )


# ============================================================================
# Fault Signature (per IETF spec Section 5.4)
# ============================================================================
class FaultSignatureBase(BaseModel):
    """Base schema for fault signatures aligned with IETF spec.
    
    Per IETF spec Section 5.4 Metadata:
    - name: Unique human-readable identifier
    - version: Semantic version (MAJOR.MINOR.PATCH)
    - description: Multi-line human-readable explanation
    - product_ids: Hardware products where signature applies
    - os_versions: Software versions where signature is validated
    - component: Primary component category affected
    - symptom: OpenConfig alarm symptom enumeration
    - severity: OpenConfig alarm severity value
    - priority: Numeric priority (lower = higher priority, default 5)
    - tags: Categorization tags
    - conditions: Logic expression over events
    """
    # Identity
    name: str = Field(..., description="Unique human-readable identifier", max_length=100)
    
    # Classification
    severity: SeverityLevel = Field(..., description="Severity level (OPENCONFIG_ALARM_SEVERITY)")
    priority: int = Field(default=5, ge=1, le=10, description="Priority (1=highest, 10=lowest, default=5)")
    symptom: Optional[str] = Field(None, description="OpenConfig alarm symptom enumeration value")
    
    # Description
    description: str = Field(..., description="Human-readable explanation of the fault")
    
    # Applicability
    product_ids: List[str] = Field(default=[], description="Hardware product identifiers (regex allowed)")
    os_versions: List[str] = Field(default=[], description="Software versions where validated (regex allowed)")
    component: ComponentType = Field(..., description="Primary component category affected")
    
    # Categorization
    tags: List[str] = Field(default=[], description="Tags for filtering and organization")
    
    # Detection logic
    conditions: Conditions = Field(default_factory=Conditions, description="Detection conditions with logic expression")
    
    # Cross-references to related artifacts
    remediation_ref: Optional[int] = Field(None, description="Reference ID to related remediation guide")
    workflow_ref: Optional[int] = Field(None, description="Reference ID to related repair action workflow")


class FaultSignatureCreate(FaultSignatureBase):
    """Schema for creating a new fault signature."""
    tenant_id: Optional[str] = Field(None, description="Tenant identifier")


class FaultSignatureUpdate(BaseModel):
    """Schema for updating a fault signature."""
    name: Optional[str] = None
    severity: Optional[SeverityLevel] = None
    priority: Optional[int] = None
    symptom: Optional[str] = None
    description: Optional[str] = None
    product_ids: Optional[List[str]] = None
    os_versions: Optional[List[str]] = None
    component: Optional[ComponentType] = None
    tags: Optional[List[str]] = None
    conditions: Optional[Conditions] = None
    remediation_ref: Optional[int] = None
    workflow_ref: Optional[int] = None


class FaultSignature(FaultSignatureBase):
    """Complete fault signature schema with metadata."""
    id: int = Field(..., description="Unique numeric ID")
    schema_version: str = Field(default="0.0.1", description="Schema version for artifact format")
    version: str = Field(default="1.0.0", description="Semantic version (MAJOR.MINOR.PATCH)")
    tenant_id: str = Field(..., description="Tenant identifier")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    created_by: Optional[str] = Field(None, description="Creator user ID")
    is_published: bool = Field(default=False, description="Publication status")
    
    # Linkage to RAW (per IETF spec Section 5.7)
    corresponding_raw: Optional[str] = Field(None, description="Identifier of corresponding repair action workflow")
    
    class Config:
        from_attributes = True


class FaultSignatureList(BaseModel):
    """Paginated list of fault signatures."""
    items: List[FaultSignature]
    total: int
    page: int
    page_size: int
