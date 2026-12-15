"""Domain SQLAlchemy ORM models for ShipMate Hackers."""

from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text
from database import Base

class TeamPitchModel(Base):
    __tablename__ = "team_pitchs"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    owner_id = Column(String, nullable=True)
    project_title = Column(String, nullable=False, default='')
    prize_track = Column(String, nullable=False, default='AI Agents & Tooling')
    needed_role = Column(String, nullable=False, default='Full-Stack TypeScript')
    open_spots = Column(Integer, nullable=False, default=2)
    discord_handle = Column(String, nullable=False, default='')
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class HackerProfileModel(Base):
    __tablename__ = "hacker_profiles"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    owner_id = Column(String, nullable=True)
    hacker_name = Column(String, nullable=False, default='')
    university = Column(String, nullable=False, default='')
    primary_stack = Column(String, nullable=False, default='')
    bounty_points = Column(Integer, nullable=False, default=120)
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
