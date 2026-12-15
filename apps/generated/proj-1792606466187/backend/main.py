import io
import csv
import uuid
import logging
from datetime import date, datetime, timedelta
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException, status, Query, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr, Field

from sqlalchemy import create_engine, Column, String, Integer, Boolean, Date, DateTime, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship

DATABASE_URL = "sqlite:///./habitpulse.db"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    categories = relationship("Category", back_populates="user", cascade="all, delete-orphan")
    habits = relationship("Habit", back_populates="user", cascade="all, delete-orphan")
    check_ins = relationship("CheckIn", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")

class Category(Base):
    __tablename__ = "categories"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)

    user = relationship("User", back_populates="categories")
    habits = relationship("Habit", back_populates="category")

class Habit(Base):
    __tablename__ = "habits"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    category_id = Column(String, ForeignKey("categories.id"), nullable=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    frequency = Column(String, default="daily")
    current_streak = Column(Integer, default=0)
    is_archived = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="habits")
    category = relationship("Category", back_populates="habits")
    check_ins = relationship("CheckIn", back_populates="habit", cascade="all, delete-orphan")

class CheckIn(Base):
    __tablename__ = "check_ins"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    habit_id = Column(String, ForeignKey("habits.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    status = Column(String, nullable=False) # "Yes", "No", "Skip"
    date = Column(Date, nullable=False, default=date.today)
    created_at = Column(DateTime, default=datetime.utcnow)

    habit = relationship("Habit", back_populates="check_ins")
    user = relationship("User", back_populates="check_ins")

class Notification(Base):
    __tablename__ = "notifications"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    message = Column(String, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="notifications")

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    action = Column(String, nullable=False)
    details = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    user = db.query(User).filter(User.id == token).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

app = FastAPI(title="HabitPulse", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class UserRegister(BaseModel):
    email: EmailStr
    password: str

class PasswordResetRequest(BaseModel):
    email: EmailStr

class HabitCreate(BaseModel):
    title: str
    description: Optional[str] = None
    category_id: Optional[str] = None
    frequency: Optional[str] = "daily"

class HabitUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category_id: Optional[str] = None
    frequency: Optional[str] = None
    is_archived: Optional[bool] = None

class CheckInCreate(BaseModel):
    habit_id: str
    status: str # "Yes", "No", "Skip"
    date: Optional[date] = None

class CategoryCreate(BaseModel):
    name: str

@app.get("/api/health")
def health_check():
    return {"status": "ok", "app": "HabitPulse"}

@app.post("/api/seed")
def seed_database(db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == "admin@habitpulse.com").first()
    if existing_user:
        return {"message": "Database already seeded", "token": existing_user.id}

    admin_user = User(email="admin@habitpulse.com", hashed_password="securepassword", is_admin=True)
    db.add(admin_user)
    db.commit()
    db.refresh(admin_user)

    category = Category(name="Fitness", user_id=admin_user.id)
    db.add(category)
    db.commit()
    db.refresh(category)

    habit = Habit(title="Morning Run", description="Run 5k every morning", category_id=category.id, user_id=admin_user.id, current_streak=5)
    db.add(habit)
    db.commit()
    db.refresh(habit)

    notif = Notification(user_id=admin_user.id, message="Welcome to HabitPulse! You started strong.")
    db.add(notif)
    db.commit()

    audit = AuditLog(action="DATABASE_SEED", details="Seeded initial admin user and habit.")
    db.add(audit)
    db.commit()

    return {"message": "Database successfully seeded", "token": admin_user.id}

@app.post("/api/auth/register")
def register(payload: UserRegister, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user = User(email=payload.email, hashed_password=payload.password)
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "email": user.email, "message": "User registered successfully"}

@app.post("/api/auth/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or user.hashed_password != form_data.password:
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    return {"access_token": user.id, "token_type": "bearer"}

@app.post("/api/auth/password-reset")
def password_reset(payload: PasswordResetRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "Password reset instructions sent to email"}

@app.get("/api/habits")
def list_habits(category_id: Optional[str] = None, is_archived: Optional[bool] = False, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(Habit).filter(Habit.user_id == current_user.id, Habit.is_archived == is_archived)
    if category_id:
        query = query.filter(Habit.category_id == category_id)
    return query.all()

@app.post("/api/habits")
def create_habit(payload: HabitCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    habit = Habit(
        title=payload.title,
        description=payload.description,
        category_id=payload.category_id,
        user_id=current_user.id,
        frequency=payload.frequency or "daily"
    )
    db.add(habit)
    db.commit()
    db.refresh(habit)
    return habit

@app.put("/api/habits/{habit_id}")
def update_habit(habit_id: str, payload: HabitUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    habit = db.query(Habit).filter(Habit.id == habit_id, Habit.user_id == current_user.id).first()
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")
    
    if payload.title is not None:
        habit.title = payload.title
    if payload.description is not None:
        habit.description = payload.description
    if payload.category_id is not None:
        habit.category_id = payload.category_id
    if payload.frequency is not None:
        habit.frequency = payload.frequency
    if payload.is_archived is not None:
        habit.is_archived = payload.is_archived
        
    db.commit()
    db.refresh(habit)
    return habit

@app.delete("/api/habits/{habit_id}")
def delete_habit(habit_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    habit = db.query(Habit).filter(Habit.id == habit_id, Habit.user_id == current_user.id).first()
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")
    habit.is_archived = True
    db.commit()
    return {"message": "Habit archived successfully"}

@app.post("/api/check-ins")
def submit_check_in(payload: CheckInCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    habit = db.query(Habit).filter(Habit.id == payload.habit_id, Habit.user_id == current_user.id).first()
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")
    
    check_date = payload.date or date.today()

    existing = db.query(CheckIn).filter(CheckIn.habit_id == habit.id, CheckIn.date == check_date).first()
    if existing:
        existing.status = payload.status
        check_in = existing
    else:
        check_in = CheckIn(habit_id=habit.id, user_id=current_user.id, status=payload.status, date=check_date)
        db.add(check_in)
    
    if payload.status == "Yes":
        habit.current_streak += 1
    elif payload.status == "No":
        habit.current_streak = 0
    
    db.commit()
    db.refresh(check_in)
    db.refresh(habit)

    is_milestone = habit.current_streak in [7, 30, 100]
    if is_milestone:
        notif = Notification(user_id=current_user.id, message=f"Milestone reached! {habit.current_streak} days streak on {habit.title}!")
        db.add(notif)
        db.commit()

    return {
        "check_in": check_in,
        "current_streak": habit.current_streak,
        "is_milestone": is_milestone
    }

@app.get("/api/check-ins")
def get_check_ins(start_date: Optional[date] = None, end_date: Optional[date] = None, category_id: Optional[str] = None, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(CheckIn).join(Habit).filter(CheckIn.user_id == current_user.id)
    if start_date:
        query = query.filter(CheckIn.date >= start_date)
    if end_date:
        query = query.filter(CheckIn.date <= end_date)
    if category_id:
        query = query.filter(Habit.category_id == category_id)
    return query.all()

@app.get("/api/categories")
def list_categories(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Category).filter(Category.user_id == current_user.id).all()

@app.post("/api/categories")
def create_category(payload: CategoryCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    category = Category(name=payload.name, user_id=current_user.id)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category

@app.get("/api/analytics/dashboard")
def get_dashboard_analytics(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    habits = db.query(Habit).filter(Habit.user_id == current_user.id, Habit.is_archived == False).all()
    total_habits = len(habits)
    max_streak = max([h.current_streak for h in habits], default=0)
    
    check_ins = db.query(CheckIn).filter(CheckIn.user_id == current_user.id).all()
    total_checkins = len(check_ins)
    completed_checkins = sum(1 for c in check_ins if c.status == "Yes")
    completion_rate = (completed_checkins / total_checkins * 100) if total_checkins > 0 else 0.0

    return {
        "total_habits": total_habits,
        "max_streak": max_streak,
        "completion_rate": round(completion_rate, 2),
        "total_check_ins": total_checkins
    }

@app.get("/api/analytics/trends")
def get_analytics_trends(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    check_ins = db.query(CheckIn).filter(CheckIn.user_id == current_user.id).order_by(CheckIn.date).all()
    trends = {}
    for c in check_ins:
        d_str = c.date.isoformat()
        if d_str not in trends:
            trends[d_str] = {"total": 0, "completed": 0}
        trends[d_str]["total"] += 1
        if c.status == "Yes":
            trends[d_str]["completed"] += 1
    
    return [{"date": k, "total": v["total"], "completed": v["completed"]} for k, v in trends.items()]

@app.get("/api/analytics/monthly")
def get_analytics_monthly(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    check_ins = db.query(CheckIn).filter(CheckIn.user_id == current_user.id).all()
    monthly = {}
    for c in check_ins:
        m_str = c.date.strftime("%Y-%m")
        if m_str not in monthly:
            monthly[m_str] = {"total": 0, "completed": 0}
        monthly[m_str]["total"] += 1
        if c.status == "Yes":
            monthly[m_str]["completed"] += 1
            
    return [{"month": k, "total": v["total"], "completed": v["completed"]} for k, v in monthly.items()]

@app.post("/api/habits/import")
def import_habits_csv(file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    content = file.file.read().decode("utf-8")
    reader = csv.DictReader(io.StringIO(content))
    count = 0
    for row in reader:
        title = row.get("title")
        description = row.get("description", "")
        if title:
            habit = Habit(title=title, description=description, user_id=current_user.id)
            db.add(habit)
            count += 1
    db.commit()
    return {"message": f"Successfully imported {count} habits"}

@app.get("/api/habits/export")
def export_habits_csv(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    habits = db.query(Habit).filter(Habit.user_id == current_user.id).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "title", "description", "frequency", "current_streak", "is_archived"])
    for h in habits:
        writer.writerow([h.id, h.title, h.description, h.frequency, h.current_streak, h.is_archived])
    
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv", headers={"Content-Disposition": "attachmentfilename=habits.csv"})

@app.get("/api/notifications")
def get_notifications(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Notification).filter(Notification.user_id == current_user.id).order_by(Notification.created_at.desc()).all()

@app.post("/api/notifications/{id}/read")
def mark_notification_read(id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    notif = db.query(Notification).filter(Notification.id == id, Notification.user_id == current_user.id).first()
    if not notif:
        raise HTTPException(status_code=404, detail="Notification not found")
    notif.is_read = True
    db.commit()
    return {"message": "Notification marked as read"}

@app.get("/api/admin/users")
def admin_list_users(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return db.query(User).all()

@app.get("/api/admin/audit-logs")
def admin_audit_logs(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return db.query(AuditLog).order_by(AuditLog.timestamp.desc()).all()
