"""SQLAlchemy models for persisting users, projects, attachments, and adaptive generations."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from apps.api.database import Base, engine


class UserModel(Base):
    """User account model for authentication and data isolation."""

    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)
    salt: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[str] = mapped_column(
        String,
        default=lambda: datetime.now(timezone.utc).isoformat(),
        nullable=False,
    )

    projects: Mapped[list["ProjectRecord"]] = relationship("ProjectRecord", back_populates="owner")


class ProjectRecord(Base):
    """Persisted user project model with per-user data isolation."""

    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=True, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String, default="draft", nullable=False)
    current_step: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    created_at: Mapped[str] = mapped_column(
        String,
        default=lambda: datetime.now(timezone.utc).isoformat(),
        nullable=False,
    )
    updated_at: Mapped[str] = mapped_column(
        String,
        default=lambda: datetime.now(timezone.utc).isoformat(),
        nullable=False,
    )

    owner: Mapped[UserModel] = relationship("UserModel", back_populates="projects")
    attachments: Mapped[list["ProjectAttachmentRecord"]] = relationship("ProjectAttachmentRecord", back_populates="project")


class ProjectAttachmentRecord(Base):
    """Uploaded attachments for projects (sample data, migrations, reference screenshots)."""

    __tablename__ = "project_attachments"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id: Mapped[str] = mapped_column(String, ForeignKey("projects.id"), index=True, nullable=False)
    attachment_type: Mapped[str] = mapped_column(String, nullable=False)  # 'sample_data' | 'migration' | 'screenshot'
    filename: Mapped[str] = mapped_column(String, nullable=False)
    mime_type: Mapped[str] = mapped_column(String, nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    storage_path: Mapped[str] = mapped_column(String, nullable=False)
    meta_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    created_at: Mapped[str] = mapped_column(
        String,
        default=lambda: datetime.now(timezone.utc).isoformat(),
        nullable=False,
    )

    project: Mapped[ProjectRecord] = relationship("ProjectRecord", back_populates="attachments")


class AdaptiveGenerationRecord(Base):
    """Persists Stage A-D adaptive state per generated project."""

    __tablename__ = "adaptive_generations"

    project_id: Mapped[str] = mapped_column(String, primary_key=True, index=True)
    app_name: Mapped[str] = mapped_column(String, nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    workflow_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    domain_analysis_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    app_blueprint_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    design_direction_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    design_proposals_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    design_history_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    look_fingerprint_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    updated_at: Mapped[str] = mapped_column(
        String,
        default=lambda: datetime.now(timezone.utc).isoformat(),
        nullable=False,
    )


Base.metadata.create_all(bind=engine)
