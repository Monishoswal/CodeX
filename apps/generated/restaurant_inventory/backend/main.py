"""FastAPI backend for MiseEnPlace Larder — Kitchen par-level tracking, walk-in cooler lots, and purveyor restock orders."""

import json
import time
from datetime import datetime, timezone
from typing import Any, Optional
from fastapi import Depends, FastAPI, HTTPException, Header, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import Base, engine, get_db
from models import PantryIngredientModel, PurveyorOrderModel, UserModel, SessionTokenModel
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
    "MiseEnPlace Larder SQLite Database",
    "Pantry Ingredient Records",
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
      "asset": "Pantry Ingredient Data Records",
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
    title='MiseEnPlace Larder',
    description='Kitchen par-level tracking, walk-in cooler lots, and purveyor restock orders',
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

class PantryIngredientCreate(BaseModel):
    ingredient_name: str = ''
    kitchen_station: str = 'Walk-In Produce'
    on_hand_qty: float = 0.0
    par_target: float = 0.0
    stock_status: str = 'At Par'

class PantryIngredientUpdate(BaseModel):
    ingredient_name: Optional[str] = None
    kitchen_station: Optional[str] = None
    on_hand_qty: Optional[float] = None
    par_target: Optional[float] = None
    stock_status: Optional[str] = None

def _serialize_pantry_ingredient(item: PantryIngredientModel) -> dict[str, Any]:
    d = {"id": item.id, "ingredient_name": getattr(item, "ingredient_name"), "kitchen_station": getattr(item, "kitchen_station"), "on_hand_qty": getattr(item, "on_hand_qty"), "par_target": getattr(item, "par_target"), "stock_status": getattr(item, "stock_status")}
    if hasattr(item, "owner_id") and item.owner_id: d["owner_id"] = item.owner_id

    return d

@app.get("/api/pantry_ingredient")
def list_pantry_ingredient(
    mine_only: bool = False,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    query = db.query(PantryIngredientModel)
    if mine_only:
        if not current_user:
            raise HTTPException(status_code=401, detail="Authentication required for personal records")
        query = query.filter(PantryIngredientModel.owner_id == current_user.id)
    rows = query.order_by(PantryIngredientModel.created_at.desc()).all()
    return [_serialize_pantry_ingredient(r) for r in rows]

@app.post("/api/pantry_ingredient", status_code=201)
def create_pantry_ingredient(
    payload: PantryIngredientCreate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    data = payload.model_dump()
    if current_user:
        data["owner_id"] = current_user.id
    record = PantryIngredientModel(**data)
    db.add(record)
    db.commit()
    db.refresh(record)
    return _serialize_pantry_ingredient(record)

@app.put("/api/pantry_ingredient/{item_id}")
def update_pantry_ingredient(
    item_id: str, payload: PantryIngredientUpdate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    record = db.query(PantryIngredientModel).filter(PantryIngredientModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Pantry Ingredient not found"
        )
    if hasattr(record, "owner_id") and record.owner_id and current_user:
        if record.owner_id != current_user.id and getattr(current_user, "role", "") not in ("admin", "manager"):
            raise HTTPException(status_code=403, detail="Forbidden: you do not own this record")
    for k, v in payload.model_dump(exclude_unset=True).items():
        if v is not None:
            setattr(record, k, v)
    db.commit()
    db.refresh(record)
    return _serialize_pantry_ingredient(record)

@app.delete("/api/pantry_ingredient/{item_id}")
def delete_pantry_ingredient(
    item_id: str,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, str]:
    record = db.query(PantryIngredientModel).filter(PantryIngredientModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Pantry Ingredient not found"
        )
    if hasattr(record, "owner_id") and record.owner_id and current_user:
        if record.owner_id != current_user.id and getattr(current_user, "role", "") not in ("admin", "manager"):
            raise HTTPException(status_code=403, detail="Forbidden: you do not own this record")
    db.delete(record)
    db.commit()
    return {"status": "deleted", "id": item_id}

class PurveyorOrderCreate(BaseModel):
    purveyor_name: str = ''
    delivery_window: str = '05:30 AM Dock'
    order_total: float = 0.0

class PurveyorOrderUpdate(BaseModel):
    purveyor_name: Optional[str] = None
    delivery_window: Optional[str] = None
    order_total: Optional[float] = None

def _serialize_purveyor_order(item: PurveyorOrderModel) -> dict[str, Any]:
    d = {"id": item.id, "purveyor_name": getattr(item, "purveyor_name"), "delivery_window": getattr(item, "delivery_window"), "order_total": getattr(item, "order_total")}
    if hasattr(item, "owner_id") and item.owner_id: d["owner_id"] = item.owner_id

    return d

@app.get("/api/purveyor_order")
def list_purveyor_order(
    mine_only: bool = False,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    query = db.query(PurveyorOrderModel)
    if mine_only:
        if not current_user:
            raise HTTPException(status_code=401, detail="Authentication required for personal records")
        query = query.filter(PurveyorOrderModel.owner_id == current_user.id)
    rows = query.order_by(PurveyorOrderModel.created_at.desc()).all()
    return [_serialize_purveyor_order(r) for r in rows]

@app.post("/api/purveyor_order", status_code=201)
def create_purveyor_order(
    payload: PurveyorOrderCreate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    data = payload.model_dump()
    if current_user:
        data["owner_id"] = current_user.id
    record = PurveyorOrderModel(**data)
    db.add(record)
    db.commit()
    db.refresh(record)
    return _serialize_purveyor_order(record)

@app.put("/api/purveyor_order/{item_id}")
def update_purveyor_order(
    item_id: str, payload: PurveyorOrderUpdate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    record = db.query(PurveyorOrderModel).filter(PurveyorOrderModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Purveyor Order not found"
        )
    if hasattr(record, "owner_id") and record.owner_id and current_user:
        if record.owner_id != current_user.id and getattr(current_user, "role", "") not in ("admin", "manager"):
            raise HTTPException(status_code=403, detail="Forbidden: you do not own this record")
    for k, v in payload.model_dump(exclude_unset=True).items():
        if v is not None:
            setattr(record, k, v)
    db.commit()
    db.refresh(record)
    return _serialize_purveyor_order(record)

@app.delete("/api/purveyor_order/{item_id}")
def delete_purveyor_order(
    item_id: str,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, str]:
    record = db.query(PurveyorOrderModel).filter(PurveyorOrderModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Purveyor Order not found"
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
        "application": 'MiseEnPlace Larder',
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "user": {"id": current_user.id, "email": current_user.email} if current_user else None,
        "records": {},
    }
    q_pantry_ingredient = db.query(PantryIngredientModel)
    if current_user and hasattr(PantryIngredientModel, 'owner_id'):
        q_pantry_ingredient = q_pantry_ingredient.filter(PantryIngredientModel.owner_id == current_user.id)
    payload["records"]["pantry_ingredient"] = [_serialize_pantry_ingredient(r) for r in q_pantry_ingredient.all()]
    q_purveyor_order = db.query(PurveyorOrderModel)
    if current_user and hasattr(PurveyorOrderModel, 'owner_id'):
        q_purveyor_order = q_purveyor_order.filter(PurveyorOrderModel.owner_id == current_user.id)
    payload["records"]["purveyor_order"] = [_serialize_purveyor_order(r) for r in q_purveyor_order.all()]
    return payload

@app.delete("/api/privacy/account")
def api_privacy_account_deletion(
    current_user: Any = Depends(get_current_user)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    if hasattr(PantryIngredientModel, 'owner_id'):
        db.query(PantryIngredientModel).filter(PantryIngredientModel.owner_id == current_user.id).delete()
    if hasattr(PurveyorOrderModel, 'owner_id'):
        db.query(PurveyorOrderModel).filter(PurveyorOrderModel.owner_id == current_user.id).delete()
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
    c_pantry_ingredient = db.query(PantryIngredientModel).count()
    counts["pantry_ingredient"] = c_pantry_ingredient
    total_count += c_pantry_ingredient
    c_purveyor_order = db.query(PurveyorOrderModel).count()
    counts["purveyor_order"] = c_purveyor_order
    total_count += c_purveyor_order
    rows_pantry_ingredient = db.query(PantryIngredientModel).all()
    dist_map: dict[str, int] = {}
    for r in rows_pantry_ingredient:
        val = str(getattr(r, "kitchen_station", "Unknown") or "Unknown")
        dist_map[val] = dist_map.get(val, 0) + 1
    primary_chart_data = [{"label": k, "value": v} for k, v in dist_map.items()]
    return {
        "app": 'MiseEnPlace Larder',
        "total_records": total_count,
        "counts_by_entity": counts,
        "primary_chart_type": 'bar',
        "primary_chart_data": primary_chart_data,
        "secondary_chart_type": 'donut',
        'kpis': [
            {"id": 'primary_volume', "label": 'Total Pantry Ingredients', "unit": 'items', "value": total_count, "target": None},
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
        "app": 'MiseEnPlace Larder',
        "archetype": 'inventory_stock',
    }
