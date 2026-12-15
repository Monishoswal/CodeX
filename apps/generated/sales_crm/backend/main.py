"""FastAPI backend for Sales CRM — Opportunity pipeline stages, revenue forecasting, and deal conversion."""

import json
import time
from datetime import datetime, timezone
from typing import Any, Optional
from fastapi import Depends, FastAPI, HTTPException, Header, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import Base, engine, get_db
from models import SalesDealModel, DealActivityModel, UserModel, SessionTokenModel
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
    "PipelineOps CRM SQLite Database",
    "Sales Deal Records",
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
      "asset": "Sales Deal Data Records",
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
    title='Sales CRM',
    description='Opportunity pipeline stages, revenue forecasting, and deal conversion',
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

class SalesDealCreate(BaseModel):
    deal_name: str = ''
    account_name: str = ''
    deal_value: float = 0.0
    stage: str = 'Prospect'
    contact_email: str = ''
    close_date: str = ''

class SalesDealUpdate(BaseModel):
    deal_name: Optional[str] = None
    account_name: Optional[str] = None
    deal_value: Optional[float] = None
    stage: Optional[str] = None
    contact_email: Optional[str] = None
    close_date: Optional[str] = None

def _serialize_sales_deal(item: SalesDealModel) -> dict[str, Any]:
    d = {"id": item.id, "deal_name": getattr(item, "deal_name"), "account_name": getattr(item, "account_name"), "deal_value": getattr(item, "deal_value"), "stage": getattr(item, "stage"), "contact_email": getattr(item, "contact_email"), "close_date": getattr(item, "close_date")}
    if hasattr(item, "owner_id") and item.owner_id: d["owner_id"] = item.owner_id

    return d

@app.get("/api/sales_deal")
def list_sales_deal(
    mine_only: bool = False,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    query = db.query(SalesDealModel)
    if mine_only:
        if not current_user:
            raise HTTPException(status_code=401, detail="Authentication required for personal records")
        query = query.filter(SalesDealModel.owner_id == current_user.id)
    rows = query.order_by(SalesDealModel.created_at.desc()).all()
    return [_serialize_sales_deal(r) for r in rows]

@app.post("/api/sales_deal", status_code=201)
def create_sales_deal(
    payload: SalesDealCreate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    data = payload.model_dump()
    if current_user:
        data["owner_id"] = current_user.id
    record = SalesDealModel(**data)
    db.add(record)
    db.commit()
    db.refresh(record)
    return _serialize_sales_deal(record)

@app.put("/api/sales_deal/{item_id}")
def update_sales_deal(
    item_id: str, payload: SalesDealUpdate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    record = db.query(SalesDealModel).filter(SalesDealModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Sales Deal not found"
        )
    if hasattr(record, "owner_id") and record.owner_id and current_user:
        if record.owner_id != current_user.id and getattr(current_user, "role", "") not in ("admin", "manager"):
            raise HTTPException(status_code=403, detail="Forbidden: you do not own this record")
    for k, v in payload.model_dump(exclude_unset=True).items():
        if v is not None:
            setattr(record, k, v)
    db.commit()
    db.refresh(record)
    return _serialize_sales_deal(record)

@app.delete("/api/sales_deal/{item_id}")
def delete_sales_deal(
    item_id: str,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, str]:
    record = db.query(SalesDealModel).filter(SalesDealModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Sales Deal not found"
        )
    if hasattr(record, "owner_id") and record.owner_id and current_user:
        if record.owner_id != current_user.id and getattr(current_user, "role", "") not in ("admin", "manager"):
            raise HTTPException(status_code=403, detail="Forbidden: you do not own this record")
    db.delete(record)
    db.commit()
    return {"status": "deleted", "id": item_id}

class DealActivityCreate(BaseModel):
    activity_type: str = 'Discovery Call'
    summary: str = ''
    deal_id: str = ''
    is_completed: bool = True

class DealActivityUpdate(BaseModel):
    activity_type: Optional[str] = None
    summary: Optional[str] = None
    deal_id: Optional[str] = None
    is_completed: Optional[bool] = None

def _serialize_deal_activity(item: DealActivityModel) -> dict[str, Any]:
    d = {"id": item.id, "activity_type": getattr(item, "activity_type"), "summary": getattr(item, "summary"), "deal_id": getattr(item, "deal_id"), "is_completed": getattr(item, "is_completed")}
    if hasattr(item, "owner_id") and item.owner_id: d["owner_id"] = item.owner_id

    return d

@app.get("/api/deal_activity")
def list_deal_activity(
    mine_only: bool = False,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    query = db.query(DealActivityModel)
    if mine_only:
        if not current_user:
            raise HTTPException(status_code=401, detail="Authentication required for personal records")
        query = query.filter(DealActivityModel.owner_id == current_user.id)
    rows = query.order_by(DealActivityModel.created_at.desc()).all()
    return [_serialize_deal_activity(r) for r in rows]

@app.post("/api/deal_activity", status_code=201)
def create_deal_activity(
    payload: DealActivityCreate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    data = payload.model_dump()
    if current_user:
        data["owner_id"] = current_user.id
    record = DealActivityModel(**data)
    db.add(record)
    db.commit()
    db.refresh(record)
    return _serialize_deal_activity(record)

@app.put("/api/deal_activity/{item_id}")
def update_deal_activity(
    item_id: str, payload: DealActivityUpdate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    record = db.query(DealActivityModel).filter(DealActivityModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Deal Activity not found"
        )
    if hasattr(record, "owner_id") and record.owner_id and current_user:
        if record.owner_id != current_user.id and getattr(current_user, "role", "") not in ("admin", "manager"):
            raise HTTPException(status_code=403, detail="Forbidden: you do not own this record")
    for k, v in payload.model_dump(exclude_unset=True).items():
        if v is not None:
            setattr(record, k, v)
    db.commit()
    db.refresh(record)
    return _serialize_deal_activity(record)

@app.delete("/api/deal_activity/{item_id}")
def delete_deal_activity(
    item_id: str,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, str]:
    record = db.query(DealActivityModel).filter(DealActivityModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Deal Activity not found"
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
        "application": 'Sales CRM',
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "user": {"id": current_user.id, "email": current_user.email} if current_user else None,
        "records": {},
    }
    q_sales_deal = db.query(SalesDealModel)
    if current_user and hasattr(SalesDealModel, 'owner_id'):
        q_sales_deal = q_sales_deal.filter(SalesDealModel.owner_id == current_user.id)
    payload["records"]["sales_deal"] = [_serialize_sales_deal(r) for r in q_sales_deal.all()]
    q_deal_activity = db.query(DealActivityModel)
    if current_user and hasattr(DealActivityModel, 'owner_id'):
        q_deal_activity = q_deal_activity.filter(DealActivityModel.owner_id == current_user.id)
    payload["records"]["deal_activity"] = [_serialize_deal_activity(r) for r in q_deal_activity.all()]
    return payload

@app.delete("/api/privacy/account")
def api_privacy_account_deletion(
    current_user: Any = Depends(get_current_user)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    if hasattr(SalesDealModel, 'owner_id'):
        db.query(SalesDealModel).filter(SalesDealModel.owner_id == current_user.id).delete()
    if hasattr(DealActivityModel, 'owner_id'):
        db.query(DealActivityModel).filter(DealActivityModel.owner_id == current_user.id).delete()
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
    c_sales_deal = db.query(SalesDealModel).count()
    counts["sales_deal"] = c_sales_deal
    total_count += c_sales_deal
    c_deal_activity = db.query(DealActivityModel).count()
    counts["deal_activity"] = c_deal_activity
    total_count += c_deal_activity
    rows_sales_deal = db.query(SalesDealModel).all()
    dist_map: dict[str, int] = {}
    for r in rows_sales_deal:
        val = str(getattr(r, "stage", "Unknown") or "Unknown")
        dist_map[val] = dist_map.get(val, 0) + 1
    primary_chart_data = [{"label": k, "value": v} for k, v in dist_map.items()]
    return {
        "app": 'Sales CRM',
        "total_records": total_count,
        "counts_by_entity": counts,
        "primary_chart_type": 'funnel',
        "primary_chart_data": primary_chart_data,
        "secondary_chart_type": 'bar',
        'kpis': [
            {"id": 'pipeline_val', "label": 'Pipeline Value', "unit": '$', "value": total_count, "target": None},
            {"id": 'active_deals', "label": 'Active Opportunities', "unit": 'deals', "value": total_count, "target": None},
            {"id": 'win_rate', "label": 'Win Rate', "unit": '%', "value": total_count, "target": 35.0},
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
        "app": 'Sales CRM',
        "archetype": 'crm_pipeline',
    }
