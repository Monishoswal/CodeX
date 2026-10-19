"""Domain SQLAlchemy ORM models for Sales CRM."""

from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text
from database import Base

class SalesDealModel(Base):
    __tablename__ = "sales_deals"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    owner_id = Column(String, nullable=True)
    deal_name = Column(String, nullable=False, default='')
    account_name = Column(String, nullable=False, default='')
    deal_value = Column(Float, nullable=False, default=0.0)
    stage = Column(String, nullable=False, default='Prospect')
    contact_email = Column(String, nullable=False, default='')
    close_date = Column(String, nullable=False, default='')
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class DealActivityModel(Base):
    __tablename__ = "deal_activitys"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    owner_id = Column(String, nullable=True)
    activity_type = Column(String, nullable=False, default='Discovery Call')
    summary = Column(String, nullable=False, default='')
    deal_id = Column(String, nullable=False, default='')
    is_completed = Column(Boolean, nullable=False, default=True)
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
