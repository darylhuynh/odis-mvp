"""Repair Action Workflow schemas aligned with IETF/NMOP fault-intelligence-data-models.

Reference: https://wwwin-github.cisco.com/spa-ie/fault-intelligence-data-models/
YANG Module: ietf-repair-action-workflow
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Union
from enum import Enum
from datetime import datetime


# ============================================================================
# Enums for Repair Actions and Validation Types
# ============================================================================
class RepairActionType(str, Enum):
    """Types of repair actions (extensible vocabulary)."""
    EXEC_CLI = "exec_cli"
    CONFIG_CLI = "config_cli"
    WAIT = "wait"
    GOTO = "goto"
    REVALIDATE = "revalidate"
    ESCALATE = "escalate"
    RESOLVE = "resolve"
    FAIL = "fail"
    CUSTOM_ACTION = "custom_action"
    LOG = "log"


class EscalationType(str, Enum):
    """Types of escalation actions."""
    RMA = "rma"
    OPEN_SUPPORT_CASE = "open_support_case"
    MAINTENANCE = "maintenance"
    HUMAN_INTERVENTION = "human_intervention"


class ValidationActionType(str, Enum):
    """Types of validation actions."""
    EVAL_CLI = "eval_cli"
    EVAL_LOGS = "eval_logs"
    EVAL_VAR = "eval_var"
    AND = "and"
    OR = "or"


# ============================================================================
# Workflow Metadata (per IETF spec Section 6.3)
# ============================================================================
class WorkflowMetadata(BaseModel):
    """Metadata for a repair action workflow.
    
    Per IETF spec Section 6.3:
    - name: Workflow name
    - description: Workflow description  
    - version: Semantic version
    """
    name: str = Field(..., description="Workflow name")
    description: str = Field(..., description="Workflow description")
    version: str = Field(default="1.0.0", description="Semantic version (MAJOR.MINOR.PATCH)")


# ============================================================================
# Workflow Inputs (per IETF spec Section 6.4)
# ============================================================================
class WorkflowInput(BaseModel):
    """Input variable for a repair workflow.
    
    Per IETF spec Section 6.4:
    - name: Variable name
    - source: Source expression (e.g., {{ alert_vars.fan_tray_id }})
    - type: Data type
    - description: Variable description
    """
    name: str = Field(..., description="Variable name")
    source: str = Field(..., description="Source expression for value")
    type: str = Field(default="string", description="Data type (string, integer, float, boolean)")
    description: Optional[str] = Field(None, description="Variable description")


# ============================================================================
# Validation Output (per IETF spec Section 6.5.2)
# ============================================================================
class ValidationOutput(BaseModel):
    """Output variable from a validation action."""
    name: str = Field(..., description="Output variable name")
    source: str = Field(..., description="Source expression (e.g., {{ result.matched }})")
    type: str = Field(default="string", description="Data type")
    description: Optional[str] = Field(None, description="Output description")


# ============================================================================
# Validation Actions (per IETF spec Section 6.5.2)
# ============================================================================
class EvalCli(BaseModel):
    """eval_cli validation action - execute CLI and evaluate output.
    
    Per IETF spec Section 6.5.2:
    - commands: List of CLI commands to execute
    - pattern: Regex pattern for matching
    - negate: If true, match is inverted
    - outputs: Variables to extract from match
    """
    commands: List[str] = Field(..., description="CLI commands to execute")
    pattern: str = Field(..., description="Regex pattern for evaluation")
    negate: bool = Field(default=False, description="Invert match result")
    outputs: List[ValidationOutput] = Field(default=[], description="Output variables")


class EvalLogs(BaseModel):
    """eval_logs validation action - evaluate logging buffer.
    
    Per IETF spec Section 6.5.2:
    - lookback_time: Time window in seconds
    - pattern: Regex pattern for matching
    - outputs: Variables to extract
    """
    lookback_time: int = Field(..., description="Lookback window in seconds")
    pattern: str = Field(..., description="Regex pattern for evaluation")
    outputs: List[ValidationOutput] = Field(default=[], description="Output variables")


class EvalVar(BaseModel):
    """eval_var validation action - evaluate a workflow variable.
    
    Per IETF spec Section 6.5.2:
    - var_name: Variable to evaluate
    - operator: Comparison operator
    - value: Value to compare against
    """
    var_name: str = Field(..., description="Variable name to evaluate")
    operator: str = Field(..., description="Comparison operator (eq, ne, lt, le, ge, gt)")
    value: str = Field(..., description="Value to compare against")


class ValidationAction(BaseModel):
    """Container for validation action with type selection.
    
    Per IETF spec: validation is a choice between eval_cli, eval_logs, eval_var, and/or
    """
    eval_cli: Optional[EvalCli] = Field(None, description="CLI evaluation action")
    eval_logs: Optional[EvalLogs] = Field(None, description="Logs evaluation action")
    eval_var: Optional[EvalVar] = Field(None, description="Variable evaluation action")
    # For 'and'/'or' combinators, nested validation actions
    and_actions: Optional[List['ValidationAction']] = Field(None, alias="and", description="AND combinator")
    or_actions: Optional[List['ValidationAction']] = Field(None, alias="or", description="OR combinator")


# ============================================================================
# Repair Actions (per IETF spec Section 6.7)
# ============================================================================
class GotoAction(BaseModel):
    """goto repair action - jump to specific step."""
    step_id: str = Field(..., description="Target step ID")


class WaitAction(BaseModel):
    """wait repair action - pause execution."""
    duration: int = Field(..., description="Wait duration in seconds")


class RevalidateAction(BaseModel):
    """revalidate repair action - restart workflow evaluation."""
    reason: Optional[str] = Field(None, description="Reason for revalidation")


class EscalateAction(BaseModel):
    """escalate repair action - escalate to external process.
    
    Per IETF spec Section 6.7:
    - type: Escalation type (rma, open_support_case, etc.)
    - message: Escalation message
    - component: Affected component identifier
    - data: Evidence payload
    """
    type: str = Field(..., description="Escalation type (rma, open_support_case, maintenance)")
    message: str = Field(..., description="Escalation message")
    component: Optional[str] = Field(None, description="Affected component identifier")
    data: Optional[Dict[str, Any]] = Field(None, description="Evidence payload")


class ResolveAction(BaseModel):
    """resolve repair action - signal successful resolution."""
    message: str = Field(..., description="Resolution message")


class FailAction(BaseModel):
    """fail repair action - exit with explicit failure."""
    reason: str = Field(..., description="Failure reason")


class ExecCliAction(BaseModel):
    """exec_cli repair action - execute CLI command."""
    command: str = Field(..., description="CLI command to execute")


class ConfigCliAction(BaseModel):
    """config_cli repair action - apply configuration."""
    commands: List[str] = Field(..., description="Configuration commands")


class CustomActionDef(BaseModel):
    """custom_action repair action - execute custom logic."""
    handler: str = Field(..., description="Handler/module identifier")
    params: Optional[Dict[str, Any]] = Field(None, description="Handler parameters")


class LogAction(BaseModel):
    """log repair action - log a message."""
    message: str = Field(..., description="Log message")


class RepairAction(BaseModel):
    """Container for a single repair action.
    
    Per IETF spec Section 6.7: repair actions are a vocabulary of distinct action nodes.
    """
    goto: Optional[GotoAction] = None
    wait: Optional[WaitAction] = None
    revalidate: Optional[RevalidateAction] = None
    escalate: Optional[EscalateAction] = None
    resolve: Optional[ResolveAction] = None
    fail: Optional[FailAction] = None
    exec_cli: Optional[ExecCliAction] = None
    config_cli: Optional[ConfigCliAction] = None
    custom_action: Optional[CustomActionDef] = None
    log: Optional[LogAction] = None


# ============================================================================
# Action Groups (per IETF spec Section 6.6)
# ============================================================================
class ActionGroup(BaseModel):
    """A sequence of repair actions.
    
    Per IETF spec Section 6.6:
    - actions: Ordered list of repair actions
    """
    actions: List[RepairAction] = Field(..., description="Ordered repair actions")


class ReusableActionGroup(BaseModel):
    """A named, reusable action group.
    
    Per IETF spec Section 6.3/6.6:
    - name: Unique identifier for the group
    - actions: Ordered list of repair actions
    """
    name: str = Field(..., description="Action group name")
    actions: List[RepairAction] = Field(..., description="Ordered repair actions")


# ============================================================================
# Action Selection (per IETF spec Section 6.5.3)
# ============================================================================
class ActionSelectCondition(BaseModel):
    """A condition for action selection."""
    condition: str = Field(..., description="Boolean expression over outputs/variables")


class ActionSelect(BaseModel):
    """Action selection based on validation outputs.
    
    Per IETF spec Section 6.5.3:
    - action_id: Unique identifier
    - name: Action name
    - description: Description
    - conditions: Boolean expressions over outputs/variables
    - action_groups: Action groups to execute (inline or reference)
    """
    action_id: str = Field(..., description="Unique action identifier")
    name: str = Field(..., description="Action name")
    description: Optional[str] = Field(None, description="Action description")
    conditions: List[ActionSelectCondition] = Field(default=[], description="Selection conditions")
    action_groups: List[ActionGroup] = Field(default=[], description="Action groups to execute")
    action_group_refs: Optional[List[str]] = Field(None, description="References to reusable action groups")


# ============================================================================
# Workflow Steps (per IETF spec Section 6.5.1)
# ============================================================================
class WorkflowStep(BaseModel):
    """A single step in a repair action workflow.
    
    Per IETF spec Section 6.5.1:
    - step_id: Stable identifier for the step
    - name: Step name
    - description: Step description
    - validation: Validation action(s)
    - action_select: Action selection based on validation results
    """
    step_id: str = Field(..., description="Stable step identifier")
    name: str = Field(..., description="Step name")
    description: Optional[str] = Field(None, description="Step description")
    validation: ValidationAction = Field(..., description="Validation action(s)")
    action_select: List[ActionSelect] = Field(default=[], description="Action selection entries")


# ============================================================================
# Repair Action Workflow (per IETF spec Section 6.3)
# ============================================================================
class RepairWorkflowBase(BaseModel):
    """Base schema for repair action workflows.
    
    Per IETF spec Section 6.3:
    - metadata: General information (name, description, version)
    - inputs: Input variables from fault management system
    - action_groups: Reusable action group definitions
    - steps: Ordered workflow steps
    """
    signature_id: int = Field(..., description="Associated fault signature ID")
    metadata: WorkflowMetadata = Field(..., description="Workflow metadata")
    inputs: List[WorkflowInput] = Field(default=[], description="Input variables")
    action_groups: List[ReusableActionGroup] = Field(default=[], description="Reusable action groups")
    steps: List[WorkflowStep] = Field(default=[], description="Ordered workflow steps")


class RepairWorkflowCreate(RepairWorkflowBase):
    """Schema for creating a repair workflow."""
    tenant_id: Optional[str] = Field(None, description="Tenant identifier")


class RepairWorkflowUpdate(BaseModel):
    """Schema for updating a repair workflow."""
    signature_id: Optional[int] = None
    metadata: Optional[WorkflowMetadata] = None
    inputs: Optional[List[WorkflowInput]] = None
    action_groups: Optional[List[ReusableActionGroup]] = None
    steps: Optional[List[WorkflowStep]] = None


class RepairWorkflow(BaseModel):
    """Complete repair workflow schema with database field mapping."""
    id: int = Field(..., description="Unique ID")
    signature_id: int = Field(..., description="Associated fault signature ID")
    metadata: WorkflowMetadata = Field(..., description="Workflow metadata", validation_alias="workflow_metadata")
    inputs: List[WorkflowInput] = Field(default=[], description="Input variables")
    action_groups: List[ReusableActionGroup] = Field(default=[], description="Reusable action groups")
    steps: List[WorkflowStep] = Field(default=[], description="Ordered workflow steps")
    tenant_id: str = Field(..., description="Tenant identifier")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    created_by: Optional[str] = Field(None, description="Creator user ID")
    
    class Config:
        from_attributes = True
        populate_by_name = True


class RepairWorkflowList(BaseModel):
    """Paginated list of repair workflows."""
    items: List[RepairWorkflow]
    total: int
    page: int
    page_size: int
# Enable forward reference resolution for nested ValidationAction
ValidationAction.model_rebuild()