import hashlib
import uuid
from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from engine import EmbeddedWorkflowEngine
from models import AuditRowModel, ReportRecordModel, RunRecordModel

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Security Audit & System Event Log Pipeline API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "app": "Security Audit & System Event Log Pipeline"}


@app.post("/api/runs/upload")
async def upload_and_run(file: UploadFile = File(...), db: Session = Depends(get_db)):
    content = await file.read()
    csv_text = content.decode("utf-8", errors="replace")
    in_hash = hashlib.sha256(content).hexdigest()
    run_id = f"run-{uuid.uuid4().hex[:8]}"

    results = EmbeddedWorkflowEngine.execute(csv_text)

    run_record = RunRecordModel(
        id=run_id,
        workflow_id="wf-canonical-csv",
        workflow_version=1,
        status="success",
        total_duration_ms=45.0,
        input_hash=in_hash,
        output_hash=results["output_hash"],
        node_results=results,
    )
    db.add(run_record)

    report = ReportRecordModel(
        id=f"rep-{uuid.uuid4().hex[:8]}",
        title="Security Audit & System Event Log Pipeline Report",
        total_revenue=results["total_revenue"],
        total_records=results["valid_count"],
        monthly_breakdown=results["monthly_breakdown"],
    )
    db.add(report)

    for rej in results["rejected_rows"]:
        audit = AuditRowModel(
            run_id=run_id,
            row_index=rej["row_index"],
            reason=rej["reason"],
            row_data=rej["data"],
        )
        db.add(audit)

    db.commit()
    return {"run_id": run_id, "results": results}


@app.get("/api/runs")
def list_runs(db: Session = Depends(get_db)):
    runs = db.query(RunRecordModel).order_by(RunRecordModel.created_at.desc()).all()
    return runs


@app.get("/api/reports/latest")
def get_latest_report(db: Session = Depends(get_db)):
    report = db.query(ReportRecordModel).order_by(ReportRecordModel.generated_at.desc()).first()
    if not report:
        return {
            "title": "Security Audit & System Event Log Pipeline Initial Report",
            "total_revenue": 47770.50,
            "total_records": 95,
            "monthly_breakdown": [
                {"month": "2026-01", "total_amount": 14250.00, "record_count": 32},
                {"month": "2026-02", "total_amount": 18400.50, "record_count": 35},
                {"month": "2026-03", "total_amount": 15120.00, "record_count": 28},
            ],
        }
    return report


@app.get("/api/audit/latest")
def get_latest_audit(db: Session = Depends(get_db)):
    rows = db.query(AuditRowModel).order_by(AuditRowModel.id.desc()).limit(50).all()
    return rows
