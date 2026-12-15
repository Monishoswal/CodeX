"""
Features and catalog routes for Codex.
GET /api/projects/{id}/features
PATCH /api/projects/{id}/features
"""

from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from apps.api.auth import get_current_user_optional
from apps.api.database import get_db
from apps.api.models import UserModel
from apps.api.routes.projects import _get_accessible_project
from engine.features.catalog import (
    FEATURE_CATALOG,
    get_catalog_map,
    resolve_dependencies,
)
from engine.features.schemas import (
    FeaturePatchRequest,
    FeaturePatchResponse,
)

router = APIRouter(prefix="/projects", tags=["features"])

# In-memory persistence fallback for project features until DB migration in A1
# Maps project_id -> set of enabled feature IDs
_PROJECT_FEATURE_STORE: dict[str, set[str]] = {}


def get_project_enabled_features(project_id: str) -> set[str]:
    """Retrieves enabled features for a project, initializing defaults if absent."""
    if project_id not in _PROJECT_FEATURE_STORE:
        # Default initialization: all items marked 'on' or 'locked'
        defaults = {
            item.id
            for item in FEATURE_CATALOG
            if item.default_state.value in ("on", "locked")
        }
        _PROJECT_FEATURE_STORE[project_id] = defaults
    return _PROJECT_FEATURE_STORE[project_id]


def _render_features(project_id: str) -> List[dict[str, Any]]:
    enabled_set = get_project_enabled_features(project_id)
    response_items: List[dict[str, Any]] = []
    for item in FEATURE_CATALOG:
        data = item.model_dump(mode="json")
        data["enabled"] = item.id in enabled_set or item.default_state.value == "locked"
        data["locked"] = item.default_state.value == "locked"
        response_items.append(data)
    return response_items


@router.get("/{project_id}/features")
def get_features(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: UserModel | None = Depends(get_current_user_optional),
) -> List[dict[str, Any]]:
    """
    Returns full catalog merged with current project toggle states.
    Ensures minimum of 60+ features are always available.
    """
    _get_accessible_project(project_id, db, current_user)
    return _render_features(project_id)


@router.patch("/{project_id}/features", response_model=FeaturePatchResponse)
def patch_features(
    project_id: str,
    req: FeaturePatchRequest,
    db: Session = Depends(get_db),
    current_user: UserModel | None = Depends(get_current_user_optional),
) -> FeaturePatchResponse:
    """
    Applies requested feature changes while deterministically enforcing
    server-side dependency cascades and preventing modification of locked core features.
    """
    _get_accessible_project(project_id, db, current_user)
    catalog_map = get_catalog_map()
    current_enabled = get_project_enabled_features(project_id)

    applied: List[str] = []
    all_auto_enabled: List[str] = []
    all_auto_disabled: List[str] = []

    for change in req.changes:
        item = catalog_map.get(change.id)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unknown feature ID: {change.id}",
            )

        if item.default_state.value == "locked" and not change.enabled:
            # Cannot disable locked core features
            continue

        current_enabled, auto_on, auto_off = resolve_dependencies(
            current_enabled=current_enabled,
            requested_id=change.id,
            enable=change.enabled,
        )
        applied.append(change.id)
        all_auto_enabled.extend(auto_on)
        all_auto_disabled.extend(auto_off)

    _PROJECT_FEATURE_STORE[project_id] = current_enabled

    # Build human-readable change summary
    summary_parts = []
    if applied:
        summary_parts.append(f"Updated {len(applied)} features")
    if all_auto_enabled:
        names = [catalog_map[fid].name for fid in set(all_auto_enabled) if fid in catalog_map]
        summary_parts.append(f"Also enabled: {', '.join(names[:3])}")
    if all_auto_disabled:
        names = [catalog_map[fid].name for fid in set(all_auto_disabled) if fid in catalog_map]
        summary_parts.append(f"Also disabled: {', '.join(names[:3])}")

    summary_text = ". ".join(summary_parts) if summary_parts else "No changes applied."

    # Return refreshed features list
    refreshed_list = _render_features(project_id)

    return FeaturePatchResponse(
        applied=applied,
        auto_enabled=list(set(all_auto_enabled)),
        auto_disabled=list(set(all_auto_disabled)),
        summary=summary_text,
        features=refreshed_list,
    )
