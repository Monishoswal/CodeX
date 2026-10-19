from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class AgentRole(str, Enum):
    ARCHITECT = "architect"
    BACKEND_ENGINEER = "backend_engineer"
    FRONTEND_ENGINEER = "frontend_engineer"
    DESIGN_CRITIC = "design_critic"
    SECURITY_REVIEWER = "security_reviewer"
    WORKFLOW_MAPPER = "workflow_mapper"
    COORDINATOR = "coordinator"


class AgentBudget(BaseModel):
    max_input_tokens: int = 150000
    max_output_tokens: int = 40000
    max_wall_clock_seconds: float = 300.0
    max_repair_rounds: int = 3


# ============================================================
# API & Data Model Contracts (Frozen at Stage A3)
# ============================================================

class ApiEndpointContract(BaseModel):
    method: str = Field(..., pattern="^(GET|POST|PUT|DELETE|PATCH)$")
    path: str
    summary: str
    request_schema: Optional[Dict[str, Any]] = None
    response_schema: Optional[Dict[str, Any]] = None
    auth_required: bool = False
    rate_limited: bool = False


class ApiContract(BaseModel):
    version: int = 1
    app_name: str
    endpoints: List[ApiEndpointContract] = Field(default_factory=list)
    global_headers: Dict[str, str] = Field(default_factory=dict)
    frozen: bool = False
    frozen_at: Optional[str] = None


class ContractChangeRequest(BaseModel):
    requesting_agent: str
    reason: str
    proposed_endpoints: List[ApiEndpointContract] = Field(default_factory=list)
    status: str = "pending"  # pending, approved, rejected


# ============================================================
# File Ownership & Boundary Contracts
# ============================================================

class FileOwnershipRule(BaseModel):
    path_pattern: str
    owner_role: str
    read_only: bool = False


class FileOwnershipMap(BaseModel):
    rules: List[FileOwnershipRule] = Field(default_factory=list)
    assigned_files: Dict[str, str] = Field(default_factory=dict)  # rel_path -> owner_role


# ============================================================
# Reviewer Contracts (Workflow, Security, Design)
# ============================================================

class WorkflowStepMapping(BaseModel):
    step_id: str
    node_id: str
    implementing_file: str
    implementing_symbol: str
    test_function: Optional[str] = None
    verified: bool = False


class WorkflowMap(BaseModel):
    mappings: List[WorkflowStepMapping] = Field(default_factory=list)
    unmapped_steps: List[str] = Field(default_factory=list)
    orphan_functions: List[str] = Field(default_factory=list)


class SecurityFinding(BaseModel):
    id: str
    severity: str = Field(..., pattern="^(blocker|high|medium|low)$")
    category: str
    file_path: str
    line_number: Optional[int] = None
    description: str
    proposed_patch: Optional[str] = None
    status: str = "open"  # open, fixed, ignored


class SecurityFindings(BaseModel):
    findings: List[SecurityFinding] = Field(default_factory=list)
    clean_install_verified: bool = False


class DesignCriticFinding(BaseModel):
    page_id: str
    region: str
    issue: str
    severity: str = Field(..., pattern="^(blocker|major|minor)$")
    evidence: str
    suggested_fix: str


class DesignCritique(BaseModel):
    score_out_of_10: int = 9
    findings: List[DesignCriticFinding] = Field(default_factory=list)
    contrast_passed: bool = True
    screenshots: Dict[str, str] = Field(default_factory=dict)  # desktop -> path, mobile -> path


# ============================================================
# Engineer Execution & Reporting Artifacts
# ============================================================

class EngineerReport(BaseModel):
    agent_role: str
    files_created: List[str] = Field(default_factory=list)
    files_modified: List[str] = Field(default_factory=list)
    decisions: List[str] = Field(default_factory=list)
    open_issues: List[str] = Field(default_factory=list)
    completed_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class AgentRunRecord(BaseModel):
    id: str
    project_id: str
    user_id: Optional[str] = None
    agent_role: str
    status: str = "queued"
    provider: str
    model: str
    input_artifacts: List[str] = Field(default_factory=list)
    output_artifact: Optional[Dict[str, Any]] = None
    input_tokens: int = 0
    output_tokens: int = 0
    latency_ms: float = 0.0
    retry_count: int = 0
    error_message: Optional[str] = None
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
