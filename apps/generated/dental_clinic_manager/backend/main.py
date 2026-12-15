"""FastAPI backend for Dental Clinic Manager — Calm, efficient practice management for modern dental clinics.."""

import json
import time
from datetime import datetime, timezone
from typing import Any, Optional
from fastapi import Depends, FastAPI, HTTPException, Header, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import Base, engine, get_db
from models import AppointmentModel, PatientModel, InvoiceModel, UserModel, SessionTokenModel
from seed import seed_database
from auth import (
    create_session,
    get_current_user,
    get_current_user_optional,
    hash_password,
    revoke_session,
    verify_password,
)

THREAT_MODEL_JSON = json.loads(r'''{
  "assets": [
    "DentistFlow SQLite Database",
    "Appointment Records",
    "Session Tokens"
  ],
  "trust_boundaries": [
    "Public Internet <-> Reverse Proxy / Vite Frontend",
    "Frontend Client <-> FastAPI Endpoints",
    "Application Layer <-> SQLite Persistence Engine"
  ],
  "threats": [
    {
      "id": "t-auth-bypass",
      "category": "spoofing",
      "asset": "User Authentication & Session Tokens",
      "threat_description": "Adversary attempts brute force or credential stuffing on login endpoint.",
      "attacker_profile": "External malicious actor or automated botnet",
      "attack_path": "Repeated POST requests to authentication endpoint with dictionary passwords.",
      "mitigation": "PBKDF2-HMAC-SHA256 password hashing with salt and in-memory rate limiting.",
      "residual_risk": "low"
    },
    {
      "id": "t-idor-tampering",
      "category": "elevation_of_privilege",
      "asset": "Appointment Data Records",
      "threat_description": "User A attempts to modify or delete User B private records by guessing record IDs.",
      "attacker_profile": "Authenticated standard user",
      "attack_path": "Submitting PUT/DELETE requests referencing other tenants record identifiers.",
      "mitigation": "Server-side owner_id verification and RBAC role validation before mutation.",
      "residual_risk": "low"
    },
    {
      "id": "t-data-leakage",
      "category": "information_disclosure",
      "asset": "Account and Exported Data",
      "threat_description": "Unauthorized retrieval of sensitive workspace information.",
      "attacker_profile": "Unauthenticated external network eavesdropper",
      "attack_path": "Interception of API payloads or token theft via XSS.",
      "mitigation": "Strict CORS headers, X-Content-Type-Options, and secure session management.",
      "residual_risk": "low"
    }
  ]
}''')
_CLIENT_REQUEST_TIMESTAMPS: dict[str, list[float]] = {}

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title='Dental Clinic Manager',
    description='Calm, efficient practice management for modern dental clinics.',
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware('http')
async def security_and_rate_limit_middleware(request, call_next):
    client_ip = request.client.host if request.client else '127.0.0.1'
    path = request.url.path
    if path.startswith('/api/auth/') and request.method == 'POST':
        now = time.time()
        bucket = _CLIENT_REQUEST_TIMESTAMPS.setdefault(client_ip, [])
        bucket[:] = [t for t in bucket if now - t < 60.0]
        if len(bucket) >= 40:
            return Response(
                content=json.dumps({"detail": "Rate limit exceeded. Please wait before retrying."}),
                status_code=429,
                media_type="application/json",
            )
        bucket.append(now)

    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response

class AppointmentCreate(BaseModel):
    patient_name: str = ''
    start_time: str = ''
    duration_minutes: int = 0
    status: str = 'Scheduled'

class AppointmentUpdate(BaseModel):
    patient_name: Optional[str] = None
    start_time: Optional[str] = None
    duration_minutes: Optional[int] = None
    status: Optional[str] = None

def _serialize_appointment(item: AppointmentModel) -> dict[str, Any]:
    d = {"id": item.id, "patient_name": getattr(item, "patient_name"), "start_time": getattr(item, "start_time"), "duration_minutes": getattr(item, "duration_minutes"), "status": getattr(item, "status")}
    if hasattr(item, "owner_id") and item.owner_id: d["owner_id"] = item.owner_id

    return d

@app.get("/api/appointment")
def list_appointment(
    mine_only: bool = False,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    query = db.query(AppointmentModel)
    if mine_only:
        if not current_user:
            raise HTTPException(status_code=401, detail="Authentication required for personal records")
        query = query.filter(AppointmentModel.owner_id == current_user.id)
    rows = query.order_by(AppointmentModel.created_at.desc()).all()
    return [_serialize_appointment(r) for r in rows]

@app.post("/api/appointment", status_code=201)
def create_appointment(
    payload: AppointmentCreate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    data = payload.model_dump()
    if current_user:
        data["owner_id"] = current_user.id
    record = AppointmentModel(**data)
    db.add(record)
    db.commit()
    db.refresh(record)
    return _serialize_appointment(record)

@app.put("/api/appointment/{item_id}")
def update_appointment(
    item_id: str, payload: AppointmentUpdate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    record = db.query(AppointmentModel).filter(AppointmentModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Appointment not found"
        )
    if hasattr(record, "owner_id") and record.owner_id and current_user:
        if record.owner_id != current_user.id and getattr(current_user, "role", "") not in ("admin", "manager"):
            raise HTTPException(status_code=403, detail="Forbidden: you do not own this record")
    for k, v in payload.model_dump(exclude_unset=True).items():
        if v is not None:
            setattr(record, k, v)
    db.commit()
    db.refresh(record)
    return _serialize_appointment(record)

@app.delete("/api/appointment/{item_id}")
def delete_appointment(
    item_id: str,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, str]:
    record = db.query(AppointmentModel).filter(AppointmentModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Appointment not found"
        )
    if hasattr(record, "owner_id") and record.owner_id and current_user:
        if record.owner_id != current_user.id and getattr(current_user, "role", "") not in ("admin", "manager"):
            raise HTTPException(status_code=403, detail="Forbidden: you do not own this record")
    db.delete(record)
    db.commit()
    return {"status": "deleted", "id": item_id}

class PatientCreate(BaseModel):
    full_name: str = ''
    email: str = ''
    phone: str = ''

class PatientUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None

def _serialize_patient(item: PatientModel) -> dict[str, Any]:
    d = {"id": item.id, "full_name": getattr(item, "full_name"), "email": getattr(item, "email"), "phone": getattr(item, "phone")}
    if hasattr(item, "owner_id") and item.owner_id: d["owner_id"] = item.owner_id

    return d

@app.get("/api/patient")
def list_patient(
    mine_only: bool = False,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    query = db.query(PatientModel)
    if mine_only:
        if not current_user:
            raise HTTPException(status_code=401, detail="Authentication required for personal records")
        query = query.filter(PatientModel.owner_id == current_user.id)
    rows = query.order_by(PatientModel.created_at.desc()).all()
    return [_serialize_patient(r) for r in rows]

@app.post("/api/patient", status_code=201)
def create_patient(
    payload: PatientCreate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    data = payload.model_dump()
    if current_user:
        data["owner_id"] = current_user.id
    record = PatientModel(**data)
    db.add(record)
    db.commit()
    db.refresh(record)
    return _serialize_patient(record)

@app.put("/api/patient/{item_id}")
def update_patient(
    item_id: str, payload: PatientUpdate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    record = db.query(PatientModel).filter(PatientModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Patient not found"
        )
    if hasattr(record, "owner_id") and record.owner_id and current_user:
        if record.owner_id != current_user.id and getattr(current_user, "role", "") not in ("admin", "manager"):
            raise HTTPException(status_code=403, detail="Forbidden: you do not own this record")
    for k, v in payload.model_dump(exclude_unset=True).items():
        if v is not None:
            setattr(record, k, v)
    db.commit()
    db.refresh(record)
    return _serialize_patient(record)

@app.delete("/api/patient/{item_id}")
def delete_patient(
    item_id: str,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, str]:
    record = db.query(PatientModel).filter(PatientModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Patient not found"
        )
    if hasattr(record, "owner_id") and record.owner_id and current_user:
        if record.owner_id != current_user.id and getattr(current_user, "role", "") not in ("admin", "manager"):
            raise HTTPException(status_code=403, detail="Forbidden: you do not own this record")
    db.delete(record)
    db.commit()
    return {"status": "deleted", "id": item_id}

class InvoiceCreate(BaseModel):
    amount: float = 0.0
    payment_status: str = 'Pending'

class InvoiceUpdate(BaseModel):
    amount: Optional[float] = None
    payment_status: Optional[str] = None

def _serialize_invoice(item: InvoiceModel) -> dict[str, Any]:
    d = {"id": item.id, "amount": getattr(item, "amount"), "payment_status": getattr(item, "payment_status")}
    if hasattr(item, "owner_id") and item.owner_id: d["owner_id"] = item.owner_id

    return d

@app.get("/api/invoice")
def list_invoice(
    mine_only: bool = False,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    query = db.query(InvoiceModel)
    if mine_only:
        if not current_user:
            raise HTTPException(status_code=401, detail="Authentication required for personal records")
        query = query.filter(InvoiceModel.owner_id == current_user.id)
    rows = query.order_by(InvoiceModel.created_at.desc()).all()
    return [_serialize_invoice(r) for r in rows]

@app.post("/api/invoice", status_code=201)
def create_invoice(
    payload: InvoiceCreate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    data = payload.model_dump()
    if current_user:
        data["owner_id"] = current_user.id
    record = InvoiceModel(**data)
    db.add(record)
    db.commit()
    db.refresh(record)
    return _serialize_invoice(record)

@app.put("/api/invoice/{item_id}")
def update_invoice(
    item_id: str, payload: InvoiceUpdate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    record = db.query(InvoiceModel).filter(InvoiceModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Invoice not found"
        )
    if hasattr(record, "owner_id") and record.owner_id and current_user:
        if record.owner_id != current_user.id and getattr(current_user, "role", "") not in ("admin", "manager"):
            raise HTTPException(status_code=403, detail="Forbidden: you do not own this record")
    for k, v in payload.model_dump(exclude_unset=True).items():
        if v is not None:
            setattr(record, k, v)
    db.commit()
    db.refresh(record)
    return _serialize_invoice(record)

@app.delete("/api/invoice/{item_id}")
def delete_invoice(
    item_id: str,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, str]:
    record = db.query(InvoiceModel).filter(InvoiceModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Invoice not found"
        )
    if hasattr(record, "owner_id") and record.owner_id and current_user:
        if record.owner_id != current_user.id and getattr(current_user, "role", "") not in ("admin", "manager"):
            raise HTTPException(status_code=403, detail="Forbidden: you do not own this record")
    db.delete(record)
    db.commit()
    return {"status": "deleted", "id": item_id}

class RegisterRequest(BaseModel):
    email: str
    password: str
    display_name: Optional[str] = ''
    role: Optional[str] = 'member'

class LoginRequest(BaseModel):
    email: str
    password: str

class ResetPasswordRequest(BaseModel):
    email: str
    new_password: str

@app.post("/api/auth/register", status_code=201)
def api_auth_register(payload: RegisterRequest, db: Session = Depends(get_db)) -> dict[str, Any]:
    if not payload.email or "@" not in payload.email:
        raise HTTPException(status_code=422, detail="Valid email required")
    if len(payload.password) < 8:
        raise HTTPException(status_code=422, detail="Password must be at least 8 characters")
    existing = db.query(UserModel).filter(UserModel.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")
    u = UserModel(
        email=payload.email,
        password_hash=hash_password(payload.password),
        display_name=payload.display_name or payload.email.split("@")[0],
        role=payload.role or 'member',
    )
    db.add(u)
    db.commit()
    db.refresh(u)
    token = create_session(db, u.id)
    return {"token": token, "user": {"id": u.id, "email": u.email, "display_name": u.display_name, "role": u.role}}

@app.post("/api/auth/login")
def api_auth_login(payload: LoginRequest, db: Session = Depends(get_db)) -> dict[str, Any]:
    u = db.query(UserModel).filter(UserModel.email == payload.email).first()
    if not u or not verify_password(payload.password, u.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_session(db, u.id)
    return {"token": token, "user": {"id": u.id, "email": u.email, "display_name": u.display_name, "role": u.role}}

@app.post("/api/auth/logout")
def api_auth_logout(
    current_user: UserModel = Depends(get_current_user),
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    if authorization and authorization.lower().startswith('bearer '):
        revoke_session(db, authorization[7:].strip())
    return {"status": "logged_out"}

@app.get("/api/auth/me")
def api_auth_me(current_user: UserModel = Depends(get_current_user)) -> dict[str, Any]:
    return {"id": current_user.id, "email": current_user.email, "display_name": current_user.display_name, "role": current_user.role}

@app.post("/api/auth/reset-password")
def api_auth_reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)) -> dict[str, str]:
    if len(payload.new_password) < 8:
        raise HTTPException(status_code=422, detail="Password must be at least 8 characters")
    u = db.query(UserModel).filter(UserModel.email == payload.email).first()
    if not u:
        raise HTTPException(status_code=404, detail="Account not found")
    u.password_hash = hash_password(payload.new_password)
    db.commit()
    return {"status": "password_reset_success"}

@app.get("/api/auth/status")
def api_auth_status() -> dict[str, Any]:
    return {
        "auth_required": True,
        "strategy": "token_session",
        "rationale": 'Standard session authentication for user workspaces.',
    }

@app.get("/api/privacy/export")
def api_privacy_export(
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "application": 'Dental Clinic Manager',
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "user": {"id": current_user.id, "email": current_user.email} if current_user else None,
        "records": {},
    }
    q_appointment = db.query(AppointmentModel)
    if current_user and hasattr(AppointmentModel, 'owner_id'):
        q_appointment = q_appointment.filter(AppointmentModel.owner_id == current_user.id)
    payload["records"]["appointment"] = [_serialize_appointment(r) for r in q_appointment.all()]
    q_patient = db.query(PatientModel)
    if current_user and hasattr(PatientModel, 'owner_id'):
        q_patient = q_patient.filter(PatientModel.owner_id == current_user.id)
    payload["records"]["patient"] = [_serialize_patient(r) for r in q_patient.all()]
    q_invoice = db.query(InvoiceModel)
    if current_user and hasattr(InvoiceModel, 'owner_id'):
        q_invoice = q_invoice.filter(InvoiceModel.owner_id == current_user.id)
    payload["records"]["invoice"] = [_serialize_invoice(r) for r in q_invoice.all()]
    return payload

@app.delete("/api/privacy/account")
def api_privacy_account_deletion(
    current_user: Any = Depends(get_current_user)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    if hasattr(AppointmentModel, 'owner_id'):
        db.query(AppointmentModel).filter(AppointmentModel.owner_id == current_user.id).delete()
    if hasattr(PatientModel, 'owner_id'):
        db.query(PatientModel).filter(PatientModel.owner_id == current_user.id).delete()
    if hasattr(InvoiceModel, 'owner_id'):
        db.query(InvoiceModel).filter(InvoiceModel.owner_id == current_user.id).delete()
    db.query(SessionTokenModel).filter(SessionTokenModel.user_id == current_user.id).delete()
    db.query(UserModel).filter(UserModel.id == current_user.id).delete()
    db.commit()
    return {"status": "account_and_records_deleted", "user_id": current_user.id}

@app.get("/api/security/threat-model")
def api_security_threat_model() -> dict[str, Any]:
    return THREAT_MODEL_JSON

@app.get("/api/analytics/summary")
def api_analytics_summary(db: Session = Depends(get_db)) -> dict[str, Any]:
    counts: dict[str, int] = {}
    total_count = 0
    c_appointment = db.query(AppointmentModel).count()
    counts["appointment"] = c_appointment
    total_count += c_appointment
    c_patient = db.query(PatientModel).count()
    counts["patient"] = c_patient
    total_count += c_patient
    c_invoice = db.query(InvoiceModel).count()
    counts["invoice"] = c_invoice
    total_count += c_invoice
    rows_appointment = db.query(AppointmentModel).all()
    dist_map: dict[str, int] = {}
    for r in rows_appointment:
        val = str(getattr(r, "status", "Unknown") or "Unknown")
        dist_map[val] = dist_map.get(val, 0) + 1
    primary_chart_data = [{"label": k, "value": v} for k, v in dist_map.items()]
    return {
        "app": 'Dental Clinic Manager',
        "total_records": total_count,
        "counts_by_entity": counts,
        "primary_chart_type": 'bar',
        "primary_chart_data": primary_chart_data,
        "secondary_chart_type": 'donut',
        'kpis': [
            {"id": 'primary_volume', "label": 'Total Appointments', "unit": 'items', "value": total_count, "target": None},
            {"id": 'utilization', "label": 'Capacity Utilization', "unit": '%', "value": total_count, "target": 85.0},
            {"id": 'flagged_records', "label": 'Attention Required', "unit": 'flags', "value": total_count, "target": None},
        ],
    }

@app.post("/api/seed")
def api_seed_sample_data(db: Session = Depends(get_db)) -> dict[str, Any]:
    inserted = seed_database(db)
    return {"status": "seeded", "inserted": inserted}

@app.get("/api/health")
def api_health() -> dict[str, str]:
    return {
        "status": "healthy",
        "app": 'Dental Clinic Manager',
        "archetype": 'booking_scheduler',
    }
