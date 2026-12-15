"""Domain SQLAlchemy ORM models for DescribePipeline Pro."""

from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text
from database import Base

class PipelineModel(Base):
    __tablename__ = "pipelines"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    owner_id = Column(String, nullable=True)
    title = Column(String, nullable=False, default='')
    status = Column(String, nullable=False, default='Active')
    priority = Column(String, nullable=False, default='High')
    metric_score = Column(Integer, nullable=False, default=10)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class PipelineLogModel(Base):
    __tablename__ = "pipeline_logs"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    owner_id = Column(String, nullable=True)
    note = Column(String, nullable=False, default='')
    logged_on = Column(String, nullable=False, default='')
    pipeline_id = Column(String, nullable=False, default='')
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class UserModel(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    email = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    display_name = Column(String, nullable=False, default='')
    role = Column(String, nullable=False, default='member')
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class SessionTokenModel(Base):
    __tablename__ = "session_tokens"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    token = Column(String, unique=True, nullable=False)
    user_id = Column(String, nullable=False)
    revoked = Column(Boolean, default=False, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
