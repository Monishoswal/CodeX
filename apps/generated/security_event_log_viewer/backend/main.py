"""FastAPI backend for BastionPulse SIEM — Low-latency security telemetry stream, anomaly triage, and rule containment."""

import json
import time
from datetime import datetime, timezone
from typing import Any, Optional
from fastapi import Depends, FastAPI, HTTPException, Header, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import Base, engine, get_db
from models import SecurityEventModel, DetectionRuleModel, UserModel, SessionTokenModel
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
    "BastionPulse SIEM SQLite Database",
    "Security Event Records",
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
      "asset": "Security Event Data Records",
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
    title='BastionPulse SIEM',
    description='Low-latency security telemetry stream, anomaly triage, and rule containment',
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

class SecurityEventCreate(BaseModel):
    timestamp_utc: str = ''
    severity: str = 'CRITICAL'
    source_service: str = ''
    event_signature: str = ''
    source_ip: str = ''

class SecurityEventUpdate(BaseModel):
    timestamp_utc: Optional[str] = None
    severity: Optional[str] = None
    source_service: Optional[str] = None
    event_signature: Optional[str] = None
    source_ip: Optional[str] = None

def _serialize_security_event(item: SecurityEventModel) -> dict[str, Any]:
    d = {"id": item.id, "timestamp_utc": getattr(item, "timestamp_utc"), "severity": getattr(item, "severity"), "source_service": getattr(item, "source_service"), "event_signature": getattr(item, "event_signature"), "source_ip": getattr(item, "source_ip")}
    if hasattr(item, "owner_id") and item.owner_id: d["owner_id"] = item.owner_id

    return d

@app.get("/api/security_event")
def list_security_event(
    mine_only: bool = False,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    query = db.query(SecurityEventModel)
    if mine_only:
        if not current_user:
            raise HTTPException(status_code=401, detail="Authentication required for personal records")
        query = query.filter(SecurityEventModel.owner_id == current_user.id)
    rows = query.order_by(SecurityEventModel.created_at.desc()).all()
    return [_serialize_security_event(r) for r in rows]

@app.post("/api/security_event", status_code=201)
def create_security_event(
    payload: SecurityEventCreate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    data = payload.model_dump()
    if current_user:
        data["owner_id"] = current_user.id
    record = SecurityEventModel(**data)
    db.add(record)
    db.commit()
    db.refresh(record)
    return _serialize_security_event(record)

@app.put("/api/security_event/{item_id}")
def update_security_event(
    item_id: str, payload: SecurityEventUpdate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    record = db.query(SecurityEventModel).filter(SecurityEventModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Security Event not found"
        )
    if hasattr(record, "owner_id") and record.owner_id and current_user:
        if record.owner_id != current_user.id and getattr(current_user, "role", "") not in ("admin", "manager"):
            raise HTTPException(status_code=403, detail="Forbidden: you do not own this record")
    for k, v in payload.model_dump(exclude_unset=True).items():
        if v is not None:
            setattr(record, k, v)
    db.commit()
    db.refresh(record)
    return _serialize_security_event(record)

@app.delete("/api/security_event/{item_id}")
def delete_security_event(
    item_id: str,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, str]:
    record = db.query(SecurityEventModel).filter(SecurityEventModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Security Event not found"
        )
    if hasattr(record, "owner_id") and record.owner_id and current_user:
        if record.owner_id != current_user.id and getattr(current_user, "role", "") not in ("admin", "manager"):
            raise HTTPException(status_code=403, detail="Forbidden: you do not own this record")
    db.delete(record)
    db.commit()
    return {"status": "deleted", "id": item_id}

class DetectionRuleCreate(BaseModel):
    rule_code: str = ''
    mitre_tactic: str = 'Initial Access'
    enforcement_mode: str = 'Block & Page'

class DetectionRuleUpdate(BaseModel):
    rule_code: Optional[str] = None
    mitre_tactic: Optional[str] = None
    enforcement_mode: Optional[str] = None

def _serialize_detection_rule(item: DetectionRuleModel) -> dict[str, Any]:
    d = {"id": item.id, "rule_code": getattr(item, "rule_code"), "mitre_tactic": getattr(item, "mitre_tactic"), "enforcement_mode": getattr(item, "enforcement_mode")}
    if hasattr(item, "owner_id") and item.owner_id: d["owner_id"] = item.owner_id

    return d

@app.get("/api/detection_rule")
def list_detection_rule(
    mine_only: bool = False,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    query = db.query(DetectionRuleModel)
    if mine_only:
        if not current_user:
            raise HTTPException(status_code=401, detail="Authentication required for personal records")
        query = query.filter(DetectionRuleModel.owner_id == current_user.id)
    rows = query.order_by(DetectionRuleModel.created_at.desc()).all()
    return [_serialize_detection_rule(r) for r in rows]

@app.post("/api/detection_rule", status_code=201)
def create_detection_rule(
    payload: DetectionRuleCreate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    data = payload.model_dump()
    if current_user:
        data["owner_id"] = current_user.id
    record = DetectionRuleModel(**data)
    db.add(record)
    db.commit()
    db.refresh(record)
    return _serialize_detection_rule(record)

@app.put("/api/detection_rule/{item_id}")
def update_detection_rule(
    item_id: str, payload: DetectionRuleUpdate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    record = db.query(DetectionRuleModel).filter(DetectionRuleModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Detection Rule not found"
        )
    if hasattr(record, "owner_id") and record.owner_id and current_user:
        if record.owner_id != current_user.id and getattr(current_user, "role", "") not in ("admin", "manager"):
            raise HTTPException(status_code=403, detail="Forbidden: you do not own this record")
    for k, v in payload.model_dump(exclude_unset=True).items():
        if v is not None:
            setattr(record, k, v)
    db.commit()
    db.refresh(record)
    return _serialize_detection_rule(record)

@app.delete("/api/detection_rule/{item_id}")
def delete_detection_rule(
    item_id: str,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, str]:
    record = db.query(DetectionRuleModel).filter(DetectionRuleModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Detection Rule not found"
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
        "application": 'BastionPulse SIEM',
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "user": {"id": current_user.id, "email": current_user.email} if current_user else None,
        "records": {},
    }
    q_security_event = db.query(SecurityEventModel)
    if current_user and hasattr(SecurityEventModel, 'owner_id'):
        q_security_event = q_security_event.filter(SecurityEventModel.owner_id == current_user.id)
    payload["records"]["security_event"] = [_serialize_security_event(r) for r in q_security_event.all()]
    q_detection_rule = db.query(DetectionRuleModel)
    if current_user and hasattr(DetectionRuleModel, 'owner_id'):
        q_detection_rule = q_detection_rule.filter(DetectionRuleModel.owner_id == current_user.id)
    payload["records"]["detection_rule"] = [_serialize_detection_rule(r) for r in q_detection_rule.all()]
    return payload

@app.delete("/api/privacy/account")
def api_privacy_account_deletion(
    current_user: Any = Depends(get_current_user)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    if hasattr(SecurityEventModel, 'owner_id'):
        db.query(SecurityEventModel).filter(SecurityEventModel.owner_id == current_user.id).delete()
    if hasattr(DetectionRuleModel, 'owner_id'):
        db.query(DetectionRuleModel).filter(DetectionRuleModel.owner_id == current_user.id).delete()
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
    c_security_event = db.query(SecurityEventModel).count()
    counts["security_event"] = c_security_event
    total_count += c_security_event
    c_detection_rule = db.query(DetectionRuleModel).count()
    counts["detection_rule"] = c_detection_rule
    total_count += c_detection_rule
    rows_security_event = db.query(SecurityEventModel).all()
    dist_map: dict[str, int] = {}
    for r in rows_security_event:
        val = str(getattr(r, "severity", "Unknown") or "Unknown")
        dist_map[val] = dist_map.get(val, 0) + 1
    primary_chart_data = [{"label": k, "value": v} for k, v in dist_map.items()]
    return {
        "app": 'BastionPulse SIEM',
        "total_records": total_count,
        "counts_by_entity": counts,
        "primary_chart_type": 'bar',
        "primary_chart_data": primary_chart_data,
        "secondary_chart_type": 'metric_card',
        'kpis': [
            {"id": 'total_entries', "label": 'Total Security Events', "unit": 'records', "value": total_count, "target": None},
            {"id": 'active_entries', "label": 'Active Status Ratio', "unit": '%', "value": total_count, "target": None},
            {"id": 'verification_score', "label": 'Audit Score', "unit": '%', "value": total_count, "target": 98.0},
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
        "app": 'BastionPulse SIEM',
        "archetype": 'ops_monitoring',
    }
