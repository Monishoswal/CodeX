import os
import csv
import io
import hashlib
from datetime import datetime, date, timedelta
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException, status, Query, UploadFile, File, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, EmailStr, Field

from sqlalchemy import create_engine, Column, Integer, String, Boolean, Date, DateTime, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship

DATABASE_URL = "sqlite:///./habitforge.db"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    habits = relationship("Habit", back_populates="user", cascade="all, delete-orphan")
    categories = relationship("Category", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    activity_feeds = relationship("ActivityFeed", back_populates="user", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user", cascade="all, delete-orphan")

class Category(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    user = relationship("User", back_populates="categories")
    habits = relationship("Habit", back_populates="category")

class Habit(Base):
    __tablename__ = "habits"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    frequency = Column(String, default="daily") # daily, weekly
    current_streak = Column(Integer, default=0)
    longest_streak = Column(Integer, default=0)
    freeze_tokens = Column(Integer, default=3)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="habits")
    category = relationship("Category", back_populates="habits")
    checkins = relationship("CheckIn", back_populates="habit", cascade="all, delete-orphan")
    history = relationship("HabitHistory", back_populates="habit", cascade="all, delete-orphan")

class CheckIn(Base):
    __tablename__ = "checkins"
    id = Column(Integer, primary_key=True, index=True)
    habit_id = Column(Integer, ForeignKey("habits.id"), nullable=False)
    status = Column(String, nullable=False) # done, skipped, frozen
    log_date = Column(Date, nullable=False, default=date.today)
    created_at = Column(DateTime, default=datetime.utcnow)

    habit = relationship("Habit", back_populates="checkins")

class HabitHistory(Base):
    __tablename__ = "habit_history"
    id = Column(Integer, primary_key=True, index=True)
    habit_id = Column(Integer, ForeignKey("habits.id"), nullable=False)
    action = Column(String, nullable=False) # created, updated, deleted
    details = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)

    habit = relationship("Habit", back_populates="history")

class Notification(Base):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    message = Column(String, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="notifications")

class ActivityFeed(Base):
    __tablename__ = "activity_feed"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    action = Column(String, nullable=False)
    details = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="activity_feeds")

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    endpoint = Column(String, nullable=False)
    action = Column(String, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="audit_logs")

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

app = FastAPI(title="HabitForge API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def get_current_user(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing or invalid token")
    token = authorization.split(" ")[1]
    user = db.query(User).filter(User.email == token).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")
    return user

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    is_admin: Optional[bool] = False

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class PasswordResetRequest(BaseModel):
    email: EmailStr

class HabitCreate(BaseModel):
    title: str
    description: Optional[str] = None
    frequency: Optional[str] = "daily"
    category_id: Optional[int] = None

class HabitUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    frequency: Optional[str] = None
    category_id: Optional[int] = None

class CheckInRequest(BaseModel):
    status: str = Field(..., description="done, skipped, frozen")
    log_date: Optional[date] = None

class CategoryCreate(BaseModel):
    name: str


@app.get("/api/health")
def health_check():
    return {"status": "ok", "app": "HabitForge"}

@app.post("/api/seed")
def seed_database(db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == "admin@habitforge.com").first():
        return {"message": "Database already seeded"}

    admin_user = User(email="admin@habitforge.com", hashed_password=hash_password("password123"), is_admin=True)
    demo_user = User(email="user@habitforge.com", hashed_password=hash_password("password123"), is_admin=False)
    db.add_all([admin_user, demo_user])
    db.commit()
    db.refresh(demo_user)

    cat1 = Category(name="Health", user_id=demo_user.id)
    cat2 = Category(name="Productivity", user_id=demo_user.id)
    db.add_all([cat1, cat2])
    db.commit()
    db.refresh(cat1)

    habit1 = Habit(title="Morning Jog", description="Run 3km", frequency="daily", user_id=demo_user.id, category_id=cat1.id)
    habit2 = Habit(title="Read Book", description="Read 10 pages", frequency="daily", user_id=demo_user.id, category_id=cat2.id)
    db.add_all([habit1, habit2])
    db.commit()

    return {"message": "Database seeded successfully"}

@app.post("/api/auth/register")
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user = User(
        email=payload.email,
        hashed_password=hash_password(payload.password),
        is_admin=payload.is_admin or False
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"message": "User registered successfully", "email": user.email, "token": user.email}

@app.post("/api/auth/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or user.hashed_password != hash_password(payload.password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    
    return {"token": user.email, "email": user.email, "is_admin": user.is_admin}

@app.post("/api/auth/password-reset-request")
def password_reset_request(payload: PasswordResetRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "Password reset email sent successfully"}

@app.get("/api/habits")
def list_habits(
    search: Optional[str] = None,
    sort_by: Optional[str] = "created_at",
    category_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Habit).filter(Habit.user_id == current_user.id)
    if search:
        query = query.filter(Habit.title.ilike(f"%{search}%"))
    if category_id:
        query = query.filter(Habit.category_id == category_id)
    
    if sort_by == "title":
        query = query.order_by(Habit.title)
    elif sort_by == "streak":
        query = query.order_by(Habit.current_streak.desc())
    else:
        query = query.order_by(Habit.created_at.desc())

    habits = query.all()
    return habits

@app.post("/api/habits")
def create_habit(payload: HabitCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    existing = db.query(Habit).filter(Habit.user_id == current_user.id, Habit.title == payload.title).first()
    if existing:
        raise HTTPException(status_code=400, detail="Habit with this title already exists")

    habit = Habit(
        title=payload.title,
        description=payload.description,
        frequency=payload.frequency or "daily",
        category_id=payload.category_id,
        user_id=current_user.id
    )
    db.add(habit)
    db.commit()
    db.refresh(habit)

    history = HabitHistory(habit_id=habit.id, action="created", details="Habit created")
    feed = ActivityFeed(user_id=current_user.id, action="CREATE_HABIT", details=f"Created habit: {habit.title}")
    db.add_all([history, feed])
    db.commit()

    return habit

@app.put("/api/habits/{id}")
def update_habit(id: int, payload: HabitUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    habit = db.query(Habit).filter(Habit.id == id, Habit.user_id == current_user.id).first()
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")

    if payload.title is not None:
        habit.title = payload.title
    if payload.description is not None:
        habit.description = payload.description
    if payload.frequency is not None:
        habit.frequency = payload.frequency
    if payload.category_id is not None:
        habit.category_id = payload.category_id

    db.commit()
    db.refresh(habit)

    history = HabitHistory(habit_id=habit.id, action="updated", details="Habit details updated")
    feed = ActivityFeed(user_id=current_user.id, action="UPDATE_HABIT", details=f"Updated habit: {habit.title}")
    db.add_all([history, feed])
    db.commit()

    return habit

@app.delete("/api/habits/{id}")
def delete_habit(id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    habit = db.query(Habit).filter(Habit.id == id, Habit.user_id == current_user.id).first()
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")

    feed = ActivityFeed(user_id=current_user.id, action="DELETE_HABIT", details=f"Deleted habit: {habit.title}")
    db.add(feed)
    db.delete(habit)
    db.commit()
    return {"message": "Habit deleted successfully"}

@app.post("/api/habits/{id}/checkin")
def habit_checkin(id: int, payload: CheckInRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    habit = db.query(Habit).filter(Habit.id == id, Habit.user_id == current_user.id).first()
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")

    log_date = payload.log_date or date.today()

    existing_checkin = db.query(CheckIn).filter(CheckIn.habit_id == id, CheckIn.log_date == log_date).first()
    if existing_checkin:
        raise HTTPException(status_code=400, detail="Check-in already exists for this date")

    if payload.status == "frozen":
        if habit.freeze_tokens > 0:
            habit.freeze_tokens -= 1
        else:
            raise HTTPException(status_code=400, detail="No freeze tokens available")

    checkin = CheckIn(habit_id=id, status=payload.status, log_date=log_date)
    db.add(checkin)

    if payload.status == "done":
        habit.current_streak += 1
        if habit.current_streak > habit.longest_streak:
            habit.longest_streak = habit.current_streak
    elif payload.status == "skipped":
        habit.current_streak = 0

    db.commit()

    if habit.current_streak in [5, 10, 25, 50, 100]:
        notif = Notification(user_id=current_user.id, message=f"Milestone reached! {habit.current_streak} streak on '{habit.title}'")
        db.add(notif)

    feed = ActivityFeed(user_id=current_user.id, action="CHECKIN", details=f"Checked in {payload.status} for {habit.title}")
    db.add(feed)
    db.commit()

    return {"message": "Check-in recorded successfully", "current_streak": habit.current_streak}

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

@app.get("/api/dashboard/metrics")
def dashboard_metrics(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    habits = db.query(Habit).filter(Habit.user_id == current_user.id).all()
    total_habits = len(habits)
    total_streaks = sum(h.current_streak for h in habits)
    max_streak = max([h.longest_streak for h in habits], default=0)
    
    today_checkins = db.query(CheckIn).join(Habit).filter(Habit.user_id == current_user.id, CheckIn.log_date == date.today()).count()

    return {
        "total_habits": total_habits,
        "total_streaks": total_streaks,
        "max_streak": max_streak,
        "today_checkins": today_checkins
    }

@app.get("/api/analytics/trends")
def analytics_trends(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    checkins = db.query(CheckIn).join(Habit).filter(Habit.user_id == current_user.id).all()
    heatmap = {}
    for c in checkins:
        d_str = str(c.log_date)
        heatmap[d_str] = c.status
    return {"heatmap": heatmap}

@app.get("/api/analytics/monthly-summary")
def monthly_summary(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    start_date = date.today().replace(day=1)
    checkins = db.query(CheckIn).join(Habit).filter(Habit.user_id == current_user.id, CheckIn.log_date >= start_date).all()
    
    done_count = sum(1 for c in checkins if c.status == "done")
    skipped_count = sum(1 for c in checkins if c.status == "skipped")
    frozen_count = sum(1 for c in checkins if c.status == "frozen")

    return {
        "month": start_date.strftime("%B %Y"),
        "done": done_count,
        "skipped": skipped_count,
        "frozen": frozen_count,
        "total_entries": len(checkins)
    }

@app.post("/api/habits/import-csv")
def import_csv(file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    content = file.file.read().decode("utf-8")
    reader = csv.DictReader(io.StringIO(content))
    imported_count = 0
    for row in reader:
        title = row.get("title")
        description = row.get("description", "")
        frequency = row.get("frequency", "daily")
        if title:
            habit = Habit(title=title, description=description, frequency=frequency, user_id=current_user.id)
            db.add(habit)
            imported_count += 1
    db.commit()
    return {"message": f"Successfully imported {imported_count} habits"}

@app.get("/api/habits/export-csv")
def export_csv(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    habits = db.query(Habit).filter(Habit.user_id == current_user.id).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "title", "description", "frequency", "current_streak", "longest_streak"])
    for h in habits:
        writer.writerow([h.id, h.title, h.description, h.frequency, h.current_streak, h.longest_streak])
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv", headers={"Content-Disposition": "attachment;filename=habits.csv"})

@app.get("/api/notifications")
def get_notifications(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Notification).filter(Notification.user_id == current_user.id).order_by(Notification.created_at.desc()).all()

@app.get("/api/activity-feed")
def get_activity_feed(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(ActivityFeed).filter(ActivityFeed.user_id == current_user.id).order_by(ActivityFeed.created_at.desc()).all()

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
