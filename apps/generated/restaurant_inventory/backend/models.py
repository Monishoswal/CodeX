"""Domain SQLAlchemy ORM models for MiseEnPlace Larder."""

from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text
from database import Base

class PantryIngredientModel(Base):
    __tablename__ = "pantry_ingredients"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    owner_id = Column(String, nullable=True)
    ingredient_name = Column(String, nullable=False, default='')
    kitchen_station = Column(String, nullable=False, default='Walk-In Produce')
    on_hand_qty = Column(Float, nullable=False, default=0.0)
    par_target = Column(Float, nullable=False, default=0.0)
    stock_status = Column(String, nullable=False, default='At Par')
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class PurveyorOrderModel(Base):
    __tablename__ = "purveyor_orders"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    owner_id = Column(String, nullable=True)
    purveyor_name = Column(String, nullable=False, default='')
    delivery_window = Column(String, nullable=False, default='05:30 AM Dock')
    order_total = Column(Float, nullable=False, default=0.0)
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
