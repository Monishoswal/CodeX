"""
Pydantic schemas for Codex's feature catalog and toggle system.
"""

from enum import Enum
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class FeatureDefaultState(str, Enum):
    ON = "on"
    OFF = "off"
    LOCKED = "locked"


class FeatureStatus(str, Enum):
    AVAILABLE = "available"
    NEEDS_SETUP = "needs_setup"
    PLANNED = "planned"


class FeatureSource(str, Enum):
    CORE = "core"
    CATALOG = "catalog"
    AI_SUGGESTED = "ai_suggested"


class FeatureItem(BaseModel):
    id: str = Field(..., description="Unique slug identifier (e.g., 'find.search')")
    name: str = Field(..., max_length=30, description="Short name, max 30 characters")
    summary: str = Field(..., max_length=60, description="One-line summary, max 60 characters")
    category: str = Field(..., description="Group category name")
    default_state: FeatureDefaultState = Field(
        default=FeatureDefaultState.OFF, description="Initial state: on, off, or locked"
    )
    status: FeatureStatus = Field(
        default=FeatureStatus.AVAILABLE, description="Status: available, needs_setup, or planned"
    )
    requires: List[str] = Field(default_factory=list, description="IDs of prerequisite features")
    conflicts: List[str] = Field(default_factory=list, description="IDs of incompatible features")
    applies_to: List[str] = Field(
        default_factory=lambda: ["all"],
        description="List of target archetypes or ['all']",
    )
    capability: str = Field(..., description="ID of the matching generator capability module")
    setup_note: Optional[str] = Field(default=None, description="Optional brief configuration requirements")
    source: FeatureSource = Field(default=FeatureSource.CATALOG, description="core, catalog, or ai_suggested")


class FeatureToggleChange(BaseModel):
    id: str
    enabled: bool


class FeaturePatchRequest(BaseModel):
    changes: List[FeatureToggleChange]


class FeaturePatchResponse(BaseModel):
    applied: List[str]
    auto_enabled: List[str] = Field(default_factory=list)
    auto_disabled: List[str] = Field(default_factory=list)
    summary: str
    features: List[dict[str, Any]]
