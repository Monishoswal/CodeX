"""Domain SQLAlchemy ORM models for Habit Tracker & Streak Consistency Engine."""

from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text
from database import Base

class FitnessModel(Base):
    __tablename__ = "fitnesss"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    owner_id = Column(String, nullable=True)
    title = Column(String, nullable=False, default='')
    status = Column(String, nullable=False, default='Active')
    priority = Column(String, nullable=False, default='High')
    metric_value = Column(Integer, nullable=False, default=25)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class FitnessLogModel(Base):
    __tablename__ = "fitness_logs"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    owner_id = Column(String, nullable=True)
    note = Column(String, nullable=False, default='')
    logged_on = Column(String, nullable=False, default='')
    fitness_id = Column(String, nullable=False, default='')
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class AutomationExecutionModel(Base):
    __tablename__ = "automation_executions"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    automation_id = Column(String, nullable=False)
    status = Column(String, nullable=False, default='completed')
    summary_json = Column(Text, nullable=False, default='{}')
    executed_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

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
