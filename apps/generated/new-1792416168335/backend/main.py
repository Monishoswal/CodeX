import os
from datetime import datetime, timedelta
from typing import List
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship
from pydantic import BaseModel

DATABASE_URL = "sqlite:///./habitflow.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True)

class Habit(Base):
    __tablename__ = "habits"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String)
    streak = Column(Integer, default=0)

class Log(Base):
    __tablename__ = "logs"
    id = Column(Integer, primary_key=True, index=True)
    habit_id = Column(Integer, ForeignKey("habits.id"))
    timestamp = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="HabitFlow API")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_methods=["*"], allow_headers=["*"])

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

@app.get("/api/health")
def health():
    return {"status": "healthy"}

@app.post("/api/seed")
def seed_db(db: Session = Depends(get_db)):
    user = User(username="admin")
    db.add(user)
    db.commit()
    habit = Habit(user_id=user.id, name="Meditation")
    db.add(habit)
    db.commit()
    return {"message": "Database seeded"}

@app.post("/api/auth/login")
def login():
    return {"token": "mock-jwt-token"}

@app.post("/api/habits")
def create_habit(name: str, db: Session = Depends(get_db)):
    habit = Habit(name=name, user_id=1)
    db.add(habit)
    db.commit()
    return habit

@app.get("/api/habits/stats")
def get_stats(db: Session = Depends(get_db)):
    habits = db.query(Habit).all()
    return {"stats": habits}

@app.post("/api/logs")
def log_completion(habit_id: int, db: Session = Depends(get_db)):
    # Workflow Implementation: n1 (Receive Log)
    new_log = Log(habit_id=habit_id)
    db.add(new_log)
    db.commit()
    
    # Workflow Implementation: n2 (Check History)
    logs = db.query(Log).filter(Log.habit_id == habit_id).order_by(Log.timestamp.desc()).all()
    
    # Workflow Implementation: n3 (Update Streak)
    habit = db.query(Habit).filter(Habit.id == habit_id).first()
    if habit:
        habit.streak = len(logs)
        db.commit()
        
    return {"status": "success", "new_streak": habit.streak}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
