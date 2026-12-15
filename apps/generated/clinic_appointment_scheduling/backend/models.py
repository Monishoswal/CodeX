"""Domain SQLAlchemy ORM models for VitalsPath Clinic."""

from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text
from database import Base

class PatientVisitModel(Base):
    __tablename__ = "patient_visits"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    owner_id = Column(String, nullable=True)
    patient_full_name = Column(String, nullable=False, default='')
    appointment_slot = Column(String, nullable=False, default='')
    attending_clinician = Column(String, nullable=False, default='Dr. Amara Okafor (Internal Med)')
    visit_stage = Column(String, nullable=False, default='Checked In - Waiting')
    chief_complaint = Column(String, nullable=False, default='')
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class ExamRoomModel(Base):
    __tablename__ = "exam_rooms"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    owner_id = Column(String, nullable=True)
    room_code = Column(String, nullable=False, default='')
    wing_floor = Column(String, nullable=False, default='North Primary Wing')
    sanitation_state = Column(String, nullable=False, default='Ready for Patient')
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
