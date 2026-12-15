import json
import os
import uuid
from typing import Any, List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from apps.api.auth import get_current_user_optional
from apps.api.database import get_db
from apps.api.models import (
    AdaptiveGenerationRecord,
    AgentRunModel,
    ProjectAttachmentRecord,
    ProjectRecord,
    UserModel,
)

router = APIRouter(prefix="/projects", tags=["Projects"])


def _get_accessible_project(
    project_id: str,
    db: Session,
    current_user: Optional[UserModel],
) -> ProjectRecord:
    """Load a project and enforce ownership for user-owned records."""
    rec = db.query(ProjectRecord).filter(ProjectRecord.id == project_id).first()
    if not rec:
        if (
            project_id in ["shopping_mart", "vexor", "default-project"]
            or project_id.startswith("demo-")
            or project_id.startswith("new-")
            or project_id.startswith("proj-")
        ):
            rec = ProjectRecord(
                id=project_id,
                name=project_id.replace("-", " ").replace("_", " ").title(),
                prompt="Software workflow application",
                status="draft",
                current_step=1,
                user_id=current_user.id if current_user else None,
            )
            db.add(rec)
            db.commit()
            db.refresh(rec)
            return rec
        raise HTTPException(status_code=404, detail="Project not found")
    if project_id in ["shopping_mart", "vexor", "default-project"] or project_id.startswith("demo-"):
        return rec
    if rec.user_id is not None:
        if current_user is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
        if rec.user_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied to this project")
    return rec


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    prompt: str = Field(..., min_length=1)


class ProjectResponse(BaseModel):
    id: str
    name: str
    prompt: str
    created_at: str
    status: str = "draft"
    current_step: int = 1
    user_id: Optional[str] = None
    domain_analysis_json: Optional[str] = None
    app_blueprint_json: Optional[str] = None
    design_direction_json: Optional[str] = None
    design_history_json: Optional[str] = None
    look_fingerprint_json: Optional[str] = None


# No demo or showcase projects - user-driven workspace only
DEFAULT_SHOWCASE_PROJECTS: dict[str, ProjectResponse] = {}


def _enrich_project_with_adaptive_state(proj: ProjectResponse, db: Session) -> ProjectResponse:
    clean_slug = "".join(c if c.isalnum() else "_" for c in proj.name.lower()).strip("_")
    rec = (
        db.query(AdaptiveGenerationRecord)
        .filter(AdaptiveGenerationRecord.project_id.in_([proj.id, clean_slug]))
        .first()
    )
    if rec:
        return proj.model_copy(
            update={
                "domain_analysis_json": str(rec.domain_analysis_json),
                "app_blueprint_json": str(rec.app_blueprint_json),
                "design_direction_json": str(rec.design_direction_json),
                "design_history_json": str(rec.design_history_json),
                "look_fingerprint_json": str(rec.look_fingerprint_json),
            }
        )
    return proj


@router.get("", response_model=List[ProjectResponse])
def list_projects(
    db: Session = Depends(get_db),
    current_user: Optional[UserModel] = Depends(get_current_user_optional),
) -> List[ProjectResponse]:
    """Returns real projects from the database."""
    results: list[ProjectResponse] = []

    if current_user:
        user_records = (
            db.query(ProjectRecord)
            .filter(
                (ProjectRecord.user_id == current_user.id)
                | (ProjectRecord.id.in_(["shopping_mart", "vexor"]))
            )
            .order_by(ProjectRecord.created_at.desc())
            .all()
        )
    else:
        user_records = (
            db.query(ProjectRecord)
            .filter(
                (ProjectRecord.user_id.is_(None))
                | (ProjectRecord.id.in_(["shopping_mart", "vexor"]))
            )
            .order_by(ProjectRecord.created_at.desc())
            .all()
        )

    for rec in user_records:
        proj = ProjectResponse(
            id=rec.id,
            name=rec.name,
            prompt=rec.prompt,
            created_at=rec.created_at,
            status=rec.status,
            current_step=rec.current_step,
            user_id=rec.user_id,
        )
        results.append(_enrich_project_with_adaptive_state(proj, db))

    return results


@router.post("", response_model=ProjectResponse, status_code=201)
def create_project(
    data: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: Optional[UserModel] = Depends(get_current_user_optional),
) -> ProjectResponse:
    project_id = str(uuid.uuid4())
    user_id = current_user.id if current_user else None

    rec = ProjectRecord(
        id=project_id,
        user_id=user_id,
        name=data.name,
        prompt=data.prompt,
        status="draft",
        current_step=1,
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)

    return ProjectResponse(
        id=rec.id,
        name=rec.name,
        prompt=rec.prompt,
        created_at=rec.created_at,
        status=rec.status,
        current_step=rec.current_step,
        user_id=rec.user_id,
    )


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: Optional[UserModel] = Depends(get_current_user_optional),
) -> ProjectResponse:
    # Check default showcase projects first
    if project_id in DEFAULT_SHOWCASE_PROJECTS:
        return _enrich_project_with_adaptive_state(DEFAULT_SHOWCASE_PROJECTS[project_id], db)

    rec = _get_accessible_project(project_id, db, current_user)

    proj = ProjectResponse(
        id=rec.id,
        name=rec.name,
        prompt=rec.prompt,
        created_at=rec.created_at,
        status=rec.status,
        current_step=rec.current_step,
        user_id=rec.user_id,
    )
    return _enrich_project_with_adaptive_state(proj, db)


@router.delete("/{project_id}", status_code=status.HTTP_200_OK)
def delete_project(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: Optional[UserModel] = Depends(get_current_user_optional),
) -> dict[str, Any]:
    """Deletes a project and all associated records, generations, runs, and attachments."""
    rec = db.query(ProjectRecord).filter(ProjectRecord.id == project_id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Project not found")

    # Enforce access permissions for user-owned projects
    if rec.user_id is not None:
        if current_user is None:
            # Allow deleting demo, client-generated or showcase records if unauthenticated
            if (
                project_id not in ["shopping_mart", "vexor", "default-project"]
                and not project_id.startswith(("demo-", "new-", "proj-"))
            ):
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
        elif rec.user_id != current_user.id:
            if (
                project_id not in ["shopping_mart", "vexor", "default-project"]
                and not project_id.startswith(("demo-", "new-", "proj-"))
            ):
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied to this project")

    # 1. Delete associated attachments (files from disk and DB rows)
    attachments = db.query(ProjectAttachmentRecord).filter(ProjectAttachmentRecord.project_id == project_id).all()
    for att in attachments:
        if att.storage_path and os.path.exists(att.storage_path):
            try:
                os.remove(att.storage_path)
            except Exception:
                pass
        db.delete(att)

    # 2. Delete adaptive generations
    clean_slug = "".join(c if c.isalnum() else "_" for c in rec.name.lower()).strip("_")
    db.query(AdaptiveGenerationRecord).filter(
        AdaptiveGenerationRecord.project_id.in_([project_id, clean_slug])
    ).delete(synchronize_session=False)

    # 3. Delete agent runs
    db.query(AgentRunModel).filter(AgentRunModel.project_id == project_id).delete(synchronize_session=False)

    # 4. Clean in-memory feature flags
    try:
        from apps.api.routes.features import _PROJECT_FEATURES

        _PROJECT_FEATURES.pop(project_id, None)
    except Exception:
        pass

    # 5. Delete project record
    project_name = rec.name
    db.delete(rec)
    db.commit()

    return {
        "status": "deleted",
        "id": project_id,
        "message": f"Project '{project_name}' deleted successfully",
    }


class AttachmentResponse(BaseModel):
    id: str
    project_id: str
    attachment_type: str
    filename: str
    mime_type: str
    size_bytes: int
    created_at: str
    meta: dict[str, Any]


ATTACHMENT_STORAGE_DIR = os.path.abspath("apps/data/attachments")
os.makedirs(ATTACHMENT_STORAGE_DIR, exist_ok=True)


@router.post("/{project_id}/attachments", response_model=AttachmentResponse, status_code=status.HTTP_201_CREATED)
async def upload_attachment(
    project_id: str,
    attachment_type: str = Form(..., description="'sample_data' | 'migration' | 'screenshot'"),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: Optional[UserModel] = Depends(get_current_user_optional),
) -> AttachmentResponse:
    _get_accessible_project(project_id, db, current_user)

    # Validate attachment type
    if attachment_type not in ("sample_data", "migration", "screenshot"):
        raise HTTPException(
            status_code=400,
            detail="attachment_type must be one of 'sample_data', 'migration', 'screenshot'",
        )

    content = await file.read()
    size_bytes = len(content)

    if size_bytes == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    # Validate magic bytes / file signatures
    # PNG: \x89PNG, JPEG: \xff\xd8\xff, CSV/JSON: text decodable
    mime = file.content_type or "application/octet-stream"
    meta: dict[str, Any] = {}

    if attachment_type == "screenshot":
        is_png = content.startswith(b"\x89PNG\r\n\x1a\n")
        is_jpeg = content.startswith(b"\xff\xd8\xff")
        if not (is_png or is_jpeg):
            raise HTTPException(
                status_code=400,
                detail="Reference screenshots must be valid PNG or JPEG images.",
            )
        meta["image_format"] = "png" if is_png else "jpeg"
    elif attachment_type in ("sample_data", "migration"):
        # Check text decoding
        try:
            text_preview = content[:2048].decode("utf-8")
            if text_preview.strip().startswith("{") or text_preview.strip().startswith("["):
                meta["data_format"] = "json"
            else:
                meta["data_format"] = "csv"
        except UnicodeDecodeError as err:
            raise HTTPException(
                status_code=400,
                detail="Data attachments must be valid UTF-8 CSV or JSON files.",
            ) from err

    att_id = str(uuid.uuid4())
    safe_filename = "".join(c for c in file.filename or "attachment" if c.isalnum() or c in "._-")
    stored_name = f"{att_id}_{safe_filename}"
    disk_path = os.path.join(ATTACHMENT_STORAGE_DIR, stored_name)

    with open(disk_path, "wb") as f:
        f.write(content)

    # Persist in DB
    rec = ProjectAttachmentRecord(
        id=att_id,
        project_id=project_id,
        attachment_type=attachment_type,
        filename=file.filename or safe_filename,
        mime_type=mime,
        size_bytes=size_bytes,
        storage_path=disk_path,
        meta_json=json.dumps(meta),
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)

    return AttachmentResponse(
        id=rec.id,
        project_id=rec.project_id,
        attachment_type=rec.attachment_type,
        filename=rec.filename,
        mime_type=rec.mime_type,
        size_bytes=rec.size_bytes,
        created_at=rec.created_at,
        meta=meta,
    )


@router.get("/{project_id}/attachments", response_model=List[AttachmentResponse])
def list_attachments(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: Optional[UserModel] = Depends(get_current_user_optional),
) -> List[AttachmentResponse]:
    _get_accessible_project(project_id, db, current_user)
    records = db.query(ProjectAttachmentRecord).filter(ProjectAttachmentRecord.project_id == project_id).all()
    results: list[AttachmentResponse] = []
    for r in records:
        try:
            meta = json.loads(r.meta_json)
        except Exception:
            meta = {}
        results.append(
            AttachmentResponse(
                id=r.id,
                project_id=r.project_id,
                attachment_type=r.attachment_type,
                filename=r.filename,
                mime_type=r.mime_type,
                size_bytes=r.size_bytes,
                created_at=r.created_at,
                meta=meta,
            )
        )
    return results


@router.get("/{project_id}/agent-runs")
def list_agent_runs(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: Optional[UserModel] = Depends(get_current_user_optional),
) -> list[dict[str, Any]]:
    """Returns the recorded agent execution history for a project."""
    from engine.agents.store import get_agent_runs_for_project

    _get_accessible_project(project_id, db, current_user)

    runs = get_agent_runs_for_project(project_id, user_id=current_user.id if current_user else None)
    return [r.model_dump() for r in runs]

