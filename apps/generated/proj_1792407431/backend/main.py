import os
from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, status, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel

DATABASE_URL = "sqlite:///./auditflow.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class RawSale(Base):
    __tablename__ = "raw_sales"
    id = Column(Integer, primary_key=True, index=True)
    amount = Column(Float)
    sku = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="pending")

class MonthlyReport(Base):
    __tablename__ = "monthly_reports"
    id = Column(Integer, primary_key=True, index=True)
    month = Column(String)
    total_revenue = Column(Float)
    record_count = Column(Integer)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AuditFlow Sales Engine")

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

async def verify_token(x_token: str = Header(...)):
    if x_token != "secret-audit-token":
        raise HTTPException(status_code=403, detail="Invalid auth token")

@app.get("/api/health")
def health():
    return {"status": "healthy"}

@app.post("/api/seed")
def seed_db(db: Session = Depends(get_db)):
    db.add(RawSale(amount=100.0, sku="A1", status="pending"))
    db.add(RawSale(amount=250.0, sku="B2", status="pending"))
    db.commit()
    return {"message": "Database seeded"}

@app.post("/v1/ingest", dependencies=[Depends(verify_token)])
def ingest_data(data: dict, db: Session = Depends(get_db)):
    new_sale = RawSale(amount=data.get("amount", 0), sku=data.get("sku", "UNKNOWN"))
    db.add(new_sale)
    db.commit()
    return {"status": "ingested", "id": new_sale.id}

@app.post("/v1/pipeline/run", dependencies=[Depends(verify_token)])
def run_pipeline(db: Session = Depends(get_db)):
    records = db.query(RawSale).filter(RawSale.status == "pending").all()
    total = 0
    for rec in records:
        rec.status = "validated"
        total += rec.amount
    
    report = MonthlyReport(
        month=datetime.now().strftime("%Y-%m"),
        total_revenue=total,
        record_count=len(records)
    )
    db.add(report)
    db.commit()
    return {"status": "pipeline_complete", "processed": len(records)}

@app.get("/v1/reports/{month}", dependencies=[Depends(verify_token)])
def get_report(month: str, db: Session = Depends(get_db)):
    report = db.query(MonthlyReport).filter(MonthlyReport.month == month).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report
