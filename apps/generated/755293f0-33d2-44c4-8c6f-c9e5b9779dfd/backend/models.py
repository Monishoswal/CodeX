import os
from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import create_engine, Column, String, Integer, Boolean, DateTime, Date, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship

DATABASE_URL = "sqlite:///./habitforge.db"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class UserModel(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, default="user", nullable=False)
    freeze_tokens = Column(Integer, default=3, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    habits = relationship("HabitModel", back_populates="user", cascade="all, delete-orphan")
    completion_logs = relationship("CompletionLogModel", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("NotificationModel", back_populates="user", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLogModel", back_populates="user", cascade="all, delete-orphan")
    categories = relationship("CategoryModel", back_populates="user", cascade="all, delete-orphan")
    activity_feeds = relationship("ActivityFeedModel", back_populates="user", cascade="all, delete-orphan")
    change_histories = relationship("ChangeHistoryModel", back_populates="user", cascade="all, delete-orphan")

class CategoryModel(Base):
    __tablename__ = "categories"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    color = Column(String, default="#4F46E5")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    user = relationship("UserModel", back_populates="categories")
    habits = relationship("HabitModel", back_populates="category")

class HabitModel(Base):
    __tablename__ = "habits"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    category_id = Column(String, ForeignKey("categories.id"), nullable=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    reminder_time = Column(String, nullable=True)
    current_streak = Column(Integer, default=0, nullable=False)
    longest_streak = Column(Integer, default=0, nullable=False)
    is_archived = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    user = relationship("UserModel", back_populates="habits")
    category = relationship("CategoryModel", back_populates="habits")
    completion_logs = relationship("CompletionLogModel", back_populates="habit", cascade="all, delete-orphan")

class CompletionLogModel(Base):
    __tablename__ = "completion_logs"
    
    id = Column(String, primary_key=True, index=True)
    habit_id = Column(String, ForeignKey("habits.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    log_date = Column(Date, nullable=False)
    status = Column(String, nullable=False)  # done, skipped, frozen, missed
    notes = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    habit = relationship("HabitModel", back_populates="completion_logs")
    user = relationship("UserModel", back_populates="completion_logs")

class NotificationModel(Base):
    __tablename__ = "notifications"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    message = Column(String, nullable=False)
    is_read = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    user = relationship("UserModel", back_populates="notifications")

class ActivityFeedModel(Base):
    __tablename__ = "activity_feeds"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    action_type = Column(String, nullable=False)
    details = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    user = relationship("UserModel", back_populates="activity_feeds")

class AuditLogModel(Base):
    __tablename__ = "audit_logs"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=True)
    event = Column(String, nullable=False)
    ip_address = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    user = relationship("UserModel", back_populates="audit_logs")

class ChangeHistoryModel(Base):
    __tablename__ = "change_histories"
    
    id = Column(String, primary_key=True, index=True)
    record_id = Column(String, nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    field_name = Column(String, nullable=False)
    old_value = Column(String, nullable=True)
    new_value = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    user = relationship("UserModel", back_populates="change_histories")

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Pydantic Schemas

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: Optional[str] = "user"

class UserResponse(BaseModel):
    id: str
    email: str
    role: str
    freeze_tokens: int
    is_active: bool
    created_at: datetime

    class Config:
        orm_mode = True

class CategoryCreate(BaseModel):
    name: str
    color: Optional[str] = "#4F46E5"

class CategoryResponse(BaseModel):
    id: str
    user_id: str
    name: str
    color: Optional[str]
    created_at: datetime

    class Config:
        orm_mode = True

class HabitCreate(BaseModel):
    category_id: Optional[str] = None
    name: str
    description: Optional[str] = None
    reminder_time: Optional[str] = None

class HabitUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    reminder_time: Optional[str] = None
    category_id: Optional[str] = None
    is_archived: Optional[bool] = None

class HabitResponse(BaseModel):
    id: str
    user_id: str
    category_id: Optional[str]
    name: str
    description: Optional[str]
    reminder_time: Optional[str]
    current_streak: int
    longest_streak: int
    is_archived: bool
    created_at: datetime

    class Config:
        orm_mode = True

class CompletionLogCreate(BaseModel):
    habit_id: str
    log_date: date
    status: str
    notes: Optional[str] = None

class CompletionLogResponse(BaseModel):
    id: str
    habit_id: str
    user_id: str
    log_date: date
    status: str
    notes: Optional[str]
    created_at: datetime

    class Config:
        orm_mode = True

class NotificationResponse(BaseModel):
    id: str
    user_id: str
    title: str
    message: str
    is_read: bool
    created_at: datetime

    class Config:
        orm_mode = True

class ActivityFeedResponse(BaseModel):
    id: str
    user_id: str
    action_type: str
    details: str
    created_at: datetime

    class Config:
        orm_mode = True

class AuditLogResponse(BaseModel):
    id: str
    user_id: Optional[str]
    event: str
    ip_address: Optional[str]
    created_at: datetime

    class Config:
        orm_mode = True

class ChangeHistoryResponse(BaseModel):
    id: str
    record_id: str
    user_id: str
    field_name: str
    old_value: Optional[str]
    new_value: Optional[str]
    created_at: datetime

    class Config:
        orm_mode = True