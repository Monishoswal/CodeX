import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, create_engine
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from pydantic import BaseModel, Field
from fastapi import Depends

DATABASE_URL = "sqlite:///./auditflow.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class RawTransaction(Base):
    __tablename__ = "raw_transactions"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    payload = Column(JSONB, nullable=False)
    source_batch_id = Column(String, nullable=False)
    ingested_at = Column(DateTime, default=datetime.utcnow, nullable=False)

class TestFixture(Base):
    __tablename__ = "test_fixtures"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    version = Column(String, nullable=False)
    input_snapshot = Column(JSONB, nullable=False)
    expected_output = Column(JSONB, nullable=False)
    logic_hash = Column(String, nullable=False)

class ValidationResult(Base):
    __tablename__ = "validation_results"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    transaction_id = Column(String, ForeignKey("raw_transactions.id"), nullable=False)
    status = Column(String, nullable=False)
    error_log = Column(Text, nullable=False)
    fixture_id = Column(String, ForeignKey("test_fixtures.id"), nullable=False)

class RawTransactionSchema(BaseModel):
    payload: dict
    source_batch_id: str
    class Config:
        from_attributes = True

class TestFixtureSchema(BaseModel):
    version: str
    input_snapshot: dict
    expected_output: dict
    logic_hash: str
    class Config:
        from_attributes = True

class ValidationResultSchema(BaseModel):
    transaction_id: str
    status: str
    error_log: str
    fixture_id: str
    class Config:
        from_attributes = True

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

Base.metadata.create_all(bind=engine)

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

app = FastAPI(title="AuditFlow Sales Pipeline")

@app.post("/transactions/")
def create_transaction(data: RawTransactionSchema, db: Session = Depends(get_db)):
    db_obj = RawTransaction(**data.dict())
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj

@app.post("/fixtures/")
def create_fixture(data: TestFixtureSchema, db: Session = Depends(get_db)):
    db_obj = TestFixture(**data.dict())
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj

@app.post("/validations/")
def create_validation(data: ValidationResultSchema, db: Session = Depends(get_db)):
    db_obj = ValidationResult(**data.dict())
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj

@app.get("/validations/{transaction_id}")
def get_validations(transaction_id: str, db: Session = Depends(get_db)):
    results = db.query(ValidationResult).filter(ValidationResult.transaction_id == transaction_id).all()
    return results