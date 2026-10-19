import json
import logging
from pathlib import Path
from typing import List, Optional

from pydantic import BaseModel

from apps.api.database import SessionLocal
from apps.api.models import AgentRunModel
from engine.agents.contracts import AgentRunRecord
from engine.sandbox.workspace import ProjectSandbox

logger = logging.getLogger("codex.agents.store")


class ArtifactStore:
    """Manages versioned, schema-validated artifact persistence inside project sandboxes."""

    def __init__(self, sandbox: ProjectSandbox):
        self.sandbox = sandbox
        self.artifacts_dir = sandbox.root_path / ".codex" / "artifacts"
        self.artifacts_dir.mkdir(parents=True, exist_ok=True)

    def save_artifact(self, artifact_name: str, artifact: BaseModel, version: int = 1) -> Path:
        """Saves a Pydantic artifact into .codex/artifacts/v{version}/{artifact_name}.json."""
        ver_dir = self.artifacts_dir / f"v{version}"
        ver_dir.mkdir(parents=True, exist_ok=True)
        file_path = ver_dir / f"{artifact_name}.json"
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(json.dumps(artifact.model_dump(), indent=2))
        logger.info("Saved artifact '%s' (v%d) at %s", artifact_name, version, file_path)
        return file_path

    def load_artifact(self, artifact_name: str, schema_class: type[BaseModel], version: int = 1) -> Optional[BaseModel]:
        """Loads a Pydantic artifact from .codex/artifacts/v{version}/{artifact_name}.json."""
        file_path = self.artifacts_dir / f"v{version}" / f"{artifact_name}.json"
        if not file_path.exists():
            return None
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.loads(f.read())
        return schema_class.model_validate(data)

    def list_artifacts(self) -> List[str]:
        """Lists all stored artifact paths relative to .codex/artifacts."""
        if not self.artifacts_dir.exists():
            return []
        return [str(p.relative_to(self.artifacts_dir)) for p in self.artifacts_dir.rglob("*.json")]


def persist_agent_run(record: AgentRunRecord) -> None:
    """Persists or updates an agent run in the database."""
    db = SessionLocal()
    try:
        existing = db.query(AgentRunModel).filter(AgentRunModel.id == record.id).first()
        out_json = json.dumps(record.output_artifact) if record.output_artifact else None
        in_json = json.dumps(record.input_artifacts)

        if existing:
            existing.status = record.status
            existing.output_artifact_json = out_json
            existing.input_tokens = record.input_tokens
            existing.output_tokens = record.output_tokens
            existing.latency_ms = record.latency_ms
            existing.retry_count = record.retry_count
            existing.error_message = record.error_message
            existing.updated_at = record.updated_at
        else:
            new_run = AgentRunModel(
                id=record.id,
                project_id=record.project_id,
                user_id=record.user_id,
                agent_role=record.agent_role,
                status=record.status,
                provider=record.provider,
                model=record.model,
                input_artifacts_json=in_json,
                output_artifact_json=out_json,
                input_tokens=record.input_tokens,
                output_tokens=record.output_tokens,
                latency_ms=record.latency_ms,
                retry_count=record.retry_count,
                error_message=record.error_message,
                created_at=record.created_at,
                updated_at=record.updated_at,
            )
            db.add(new_run)
        db.commit()
    except Exception as e:
        logger.error("Failed to persist agent run %s: %s", record.id, e)
        db.rollback()
    finally:
        db.close()


def get_agent_runs_for_project(project_id: str, user_id: Optional[str] = None) -> List[AgentRunRecord]:
    """Retrieves all agent runs for a project, enforcing user scoping if user_id is provided."""
    db = SessionLocal()
    try:
        query = db.query(AgentRunModel).filter(AgentRunModel.project_id == project_id)
        if user_id:
            query = query.filter(AgentRunModel.user_id == user_id)
        runs = query.order_by(AgentRunModel.created_at.asc()).all()

        records: List[AgentRunRecord] = []
        for r in runs:
            out_art = json.loads(r.output_artifact_json) if r.output_artifact_json else None
            in_arts = json.loads(r.input_artifacts_json) if r.input_artifacts_json else []
            records.append(
                AgentRunRecord(
                    id=r.id,
                    project_id=r.project_id,
                    user_id=r.user_id,
                    agent_role=r.agent_role,
                    status=r.status,
                    provider=r.provider,
                    model=r.model,
                    input_artifacts=in_arts,
                    output_artifact=out_art,
                    input_tokens=r.input_tokens,
                    output_tokens=r.output_tokens,
                    latency_ms=r.latency_ms,
                    retry_count=r.retry_count,
                    error_message=r.error_message,
                    created_at=r.created_at,
                    updated_at=r.updated_at,
                )
            )
        return records
    finally:
        db.close()
