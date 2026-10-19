import uuid
import datetime
from typing import List, Optional
from enum import Enum
from sqlalchemy import create_engine, Column, String, Boolean, DateTime, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel, Field

DATABASE_URL = "sqlite:///./auditflow.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class SalesStatus(str, Enum):
    pending = "pending"
    validated = "validated"
    quarantined = "quarantined"

class SalesRecord(Base):
    __tablename__ = "sales_records"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    raw_data = Column(JSONB, nullable=False)
    status = Column(SQLEnum(SalesStatus), nullable=False)
    pipeline_run_id = Column(String, nullable=False)

class ValidationFixture(Base):
    __tablename__ = "validation_fixtures"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    logic_code = Column(String, nullable=False)
    is_active = Column(Boolean, nullable=False)

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    event_type = Column(String, nullable=False)
    payload = Column(JSONB, nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

Base.metadata.create_all(bind=engine)

class SalesRecordCreate(BaseModel):
    raw_data: dict
    status: SalesStatus
    pipeline_run_id: str

class SalesRecordResponse(SalesRecordCreate):
    id: str

class ValidationFixtureCreate(BaseModel):
    name: str
    logic_code: str
    is_active: bool

class ValidationFixtureResponse(ValidationFixtureCreate):
    id: str

class AuditLogCreate(BaseModel):
    event_type: str
    payload: dict

class AuditLogResponse(AuditLogCreate):
    id: str
    timestamp: datetime.datetime

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

from fastapi import FastAPI, Depends, HTTPException
app = FastAPI()

@app.post("/sales", response_model=SalesRecordResponse)
def create_sales_record(record: SalesRecordCreate, db: Session = Depends(get_db)):
    db_record = SalesRecord(**record.dict())
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record

@app.post("/fixtures", response_model=ValidationFixtureResponse)
def create_fixture(fixture: ValidationFixtureCreate, db: Session = Depends(get_db)):
    db_fixture = ValidationFixture(**fixture.dict())
    db.add(db_fixture)
    db.commit()
    db.refresh(db_fixture)
    return db_fixture

@app.post("/audit", response_model=AuditLogResponse)
def create_audit_log(log: AuditLogCreate, db: Session = Depends(get_db)):
    db_log = AuditLog(**log.dict())
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log

@app.get("/sales/{record_id}", response_model=SalesRecordResponse)
def get_sales_record(record_id: str, db: Session = Depends(get_db)):
    record = db.query(SalesRecord).filter(SalesRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    return record