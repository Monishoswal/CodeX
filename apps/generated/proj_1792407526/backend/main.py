import uuid
from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, String, DateTime, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

# Database Setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./auditflow.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Models
class TransactionBatch(Base):
    __tablename__ = "transaction_batches"
    id = Column(String, primary_key=True, index=True)
    data = Column(JSON)
    status = Column(String, default="ingested")
    created_at = Column(DateTime, default=datetime.utcnow)

class ValidationResult(Base):
    __tablename__ = "validation_results"
    id = Column(String, primary_key=True, index=True)
    batch_id = Column(String, ForeignKey("transaction_batches.id"))
    summary = Column(JSON)

Base.metadata.create_all(bind=engine)

# Schemas
class IngestRequest(BaseModel):
    payload: List[dict]

class IngestResponse(BaseModel):
    batch_id: str
    status: str

class ValidationSummary(BaseModel):
    batch_id: str
    passed: bool
    details: dict

# App Initialization
app = FastAPI(title="AuditFlow Sales Pipeline")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Endpoints
@app.get("/api/health")
def health():
    return {"status": "healthy"}

@app.post("/api/seed")
def seed_db(db: Session = Depends(get_db)):
    batch_id = str(uuid.uuid4())
    batch = TransactionBatch(id=batch_id, data={"test": "data"}, status="seeded")
    db.add(batch)
    db.commit()
    return {"message": "Database seeded", "batch_id": batch_id}

@app.post("/v1/ingest", response_model=IngestResponse)
def ingest_batch(request: IngestRequest, db: Session = Depends(get_db)):
    batch_id = str(uuid.uuid4())
    new_batch = TransactionBatch(id=batch_id, data=request.payload, status="ingested")
    db.add(new_batch)
    db.commit()
    return {"batch_id": batch_id, "status": "ingested"}

@app.post("/v1/validate/{batch_id}", response_model=ValidationSummary)
def validate_batch(batch_id: str, db: Session = Depends(get_db)):
    batch = db.query(TransactionBatch).filter(TransactionBatch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    
    # Workflow Implementation: Schema -> Fixture -> Quarantine -> Aggregate
    # Mocking the pipeline logic
    validation_logic = {
        "schema_check": "passed",
        "fixture_match": "passed",
        "quarantine_check": "none",
        "aggregate": "success"
    }
    
    result = ValidationResult(
        id=str(uuid.uuid4()),
        batch_id=batch_id,
        summary=validation_logic
    )
    db.add(result)
    batch.status = "validated"
    db.commit()
    
    return ValidationSummary(
        batch_id=batch_id,
        passed=True,
        details=validation_logic
    )
