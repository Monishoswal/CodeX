from enum import Enum
from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field

# ==========================================
# Stage 1: Product Understanding
# ==========================================

class UnderstandingItem(BaseModel):
    title: str
    description: str = ""
    attribution: str = Field(default="user_stated", pattern="^(user_stated|assumption|ai_recommendation)$")


class ClarificationQuestion(BaseModel):
    id: str
    question: str
    options: List[str] = Field(default_factory=list)
    selected_option: Optional[str] = None


class ProductUnderstanding(BaseModel):
    """Stage 1: AI-generated understanding of the domain and goals."""
    goal: str
    summary: str
    target_users: List[str] = Field(default_factory=list)
    context_of_use: str = ""
    primary_objects: List[str] = Field(default_factory=list)
    tone_and_mood: str = "modern, clean, functional"
    business_rules: List[UnderstandingItem] = Field(default_factory=list)
    inputs: List[UnderstandingItem] = Field(default_factory=list)
    outputs: List[UnderstandingItem] = Field(default_factory=list)
    assumptions: List[Union[str, UnderstandingItem, Dict[str, Any]]] = Field(default_factory=list)
    clarification_questions: List[ClarificationQuestion] = Field(default_factory=list)


# ==========================================
# Stage 2: Project Plan
# ==========================================

class EntityField(BaseModel):
    name: str
    type: str  # string, integer, float, boolean, datetime, etc.
    required: bool = True
    default: Optional[Any] = None
    description: str = ""


class DataEntity(BaseModel):
    name: str
    table_name: str
    fields: List[EntityField] = Field(default_factory=list)
    relationships: List[str] = Field(default_factory=list)
    description: str = ""


class ApiEndpoint(BaseModel):
    method: str  # GET, POST, PUT, DELETE
    path: str
    summary: str
    request_model: Optional[str] = None
    response_model: Optional[str] = None
    auth_required: bool = False


class PageSpec(BaseModel):
    id: str
    title: str
    route: str
    primary_job: str
    key_components: List[str] = Field(default_factory=list)


class WorkflowStep(BaseModel):
    step_id: str
    label: str
    action: str
    actor: str = "user"


class WorkflowNodeType(str, Enum):
    TRIGGER = "trigger"
    ACTION = "action"
    DECISION = "decision"
    TRANSFORMATION = "transformation"
    INTEGRATION = "integration"
    OUTPUT = "output"


class WorkflowNode(BaseModel):
    node_id: str
    label: str
    node_type: WorkflowNodeType = WorkflowNodeType.ACTION
    description: str = ""
    inputs: Dict[str, str] = Field(default_factory=dict)
    outputs: Dict[str, str] = Field(default_factory=dict)
    implemented_by: Optional[str] = None


class WorkflowEdge(BaseModel):
    from_node: str
    to_node: str
    condition: Optional[str] = None


class WorkflowDefinition(BaseModel):
    id: str
    name: str
    description: str
    trigger: str
    steps: List[WorkflowStep] = Field(default_factory=list)
    nodes: List[WorkflowNode] = Field(default_factory=list)
    edges: List[WorkflowEdge] = Field(default_factory=list)


class DesignBrief(BaseModel):
    palette: Dict[str, str] = Field(
        default_factory=lambda: {
            "primary": "#1E3A8A",
            "accent": "#3B82F6",
            "surface": "#FFFFFF",
            "background": "#F8FAFC",
            "text": "#0F172A",
            "text_muted": "#64748B",
            "border": "#E2E8F0",
        }
    )
    typography: Dict[str, str] = Field(
        default_factory=lambda: {
            "heading_font": "Inter",
            "body_font": "Inter",
            "mono_font": "JetBrains Mono",
        }
    )
    density: str = "comfortable"  # compact, comfortable, spacious
    radius_class: str = "rounded-xl"
    motion_feel: str = "smooth, fluid, responsive"
    copy_voice: str = "professional, direct, helpful"
    avoid: List[str] = Field(default_factory=list)


class FeatureMapItem(BaseModel):
    feature_id: str
    feature_name: str
    implemented_in_entities: List[str] = Field(default_factory=list)
    implemented_in_endpoints: List[str] = Field(default_factory=list)
    implemented_in_pages: List[str] = Field(default_factory=list)
    acceptance_criteria: List[str] = Field(default_factory=list)


class ProjectPlan(BaseModel):
    """Stage 2: Comprehensive architectural plan designed by AI for this specific product."""
    app_name: str
    tagline: str
    stack: Dict[str, str] = Field(
        default_factory=lambda: {
            "frontend": "React, TypeScript, Vite, Tailwind CSS, Framer Motion, Lucide",
            "backend": "Python, FastAPI, SQLite, SQLAlchemy",
        }
    )
    entities: List[DataEntity] = Field(default_factory=list)
    api_endpoints: List[ApiEndpoint] = Field(default_factory=list)
    pages: List[PageSpec] = Field(default_factory=list)
    workflows: List[WorkflowDefinition] = Field(default_factory=list)
    design_brief: DesignBrief = Field(default_factory=DesignBrief)
    feature_map: List[FeatureMapItem] = Field(default_factory=list)


# ==========================================
# Stages 4-7: Verification, Review, Report
# ==========================================

class VerificationCheck(BaseModel):
    check_name: str
    passed: bool
    details: str


class VerificationResult(BaseModel):
    all_passed: bool
    checks: List[VerificationCheck] = Field(default_factory=list)
    missing_files: List[str] = Field(default_factory=list)
    feature_contract_violations: List[str] = Field(default_factory=list)
    typecheck_errors: List[str] = Field(default_factory=list)
    test_failures: List[str] = Field(default_factory=list)


class FeatureStatus(str, Enum):
    WORKING = "Working"
    BUILT_UNTESTED = "Built but untested"
    NOT_BUILT = "Not built"


class FeatureReportItem(BaseModel):
    feature_id: str
    feature_name: str
    status: FeatureStatus
    details: str = ""


class LookReviewResult(BaseModel):
    score_out_of_10: int = 9
    critique: str = ""
    wcag_aa_compliant: bool = True
    needs_repair: bool = False
    repair_suggestions: List[str] = Field(default_factory=list)
    screenshot_desktop_path: Optional[str] = None
    screenshot_mobile_path: Optional[str] = None
    visual_checks: List[VerificationCheck] = Field(default_factory=list)
    contrast_ratio: float = 4.5
    has_placeholders: bool = False


class BuildReport(BaseModel):
    project_id: str
    app_name: str
    plan_summary: str
    files_created: List[str] = Field(default_factory=list)
    features_verified: List[str] = Field(default_factory=list)
    feature_statuses: List[FeatureReportItem] = Field(default_factory=list)
    verification_summary: str
    build_passed: bool
    created_at: str
    look_review: Optional[LookReviewResult] = None

