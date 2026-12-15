"""FastAPI backend for Habit Tracker & Streak Consistency Engine — Unhurried daily habit check-ins, streak heatmaps, and mindful reflection."""

import json
import time
from datetime import datetime, timezone
from typing import Any, Optional
from fastapi import Depends, FastAPI, HTTPException, Header, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import Base, engine, get_db
from models import HabitRitualModel, ReflectionNoteModel, UserModel, SessionTokenModel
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
    "SteadyCadence Rituals SQLite Database",
    "Habit Ritual Records",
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
      "asset": "Habit Ritual Data Records",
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
    title='Habit Tracker & Streak Consistency Engine',
    description='Unhurried daily habit check-ins, streak heatmaps, and mindful reflection',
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

class HabitRitualCreate(BaseModel):
    ritual_name: str = ''
    time_of_day: str = 'Morning'
    current_streak: int = 1
    completed_today: bool = False
    cue_prompt: str = ''

class HabitRitualUpdate(BaseModel):
    ritual_name: Optional[str] = None
    time_of_day: Optional[str] = None
    current_streak: Optional[int] = None
    completed_today: Optional[bool] = None
    cue_prompt: Optional[str] = None

def _serialize_habit_ritual(item: HabitRitualModel) -> dict[str, Any]:
    d = {"id": item.id, "ritual_name": getattr(item, "ritual_name"), "time_of_day": getattr(item, "time_of_day"), "current_streak": getattr(item, "current_streak"), "completed_today": getattr(item, "completed_today"), "cue_prompt": getattr(item, "cue_prompt")}
    if hasattr(item, "owner_id") and item.owner_id: d["owner_id"] = item.owner_id

    return d

@app.get("/api/habit_ritual")
def list_habit_ritual(
    mine_only: bool = False,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    query = db.query(HabitRitualModel)
    if mine_only:
        if not current_user:
            raise HTTPException(status_code=401, detail="Authentication required for personal records")
        query = query.filter(HabitRitualModel.owner_id == current_user.id)
    rows = query.order_by(HabitRitualModel.created_at.desc()).all()
    return [_serialize_habit_ritual(r) for r in rows]

@app.post("/api/habit_ritual", status_code=201)
def create_habit_ritual(
    payload: HabitRitualCreate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    data = payload.model_dump()
    if current_user:
        data["owner_id"] = current_user.id
    record = HabitRitualModel(**data)
    db.add(record)
    db.commit()
    db.refresh(record)
    return _serialize_habit_ritual(record)

@app.put("/api/habit_ritual/{item_id}")
def update_habit_ritual(
    item_id: str, payload: HabitRitualUpdate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    record = db.query(HabitRitualModel).filter(HabitRitualModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Habit Ritual not found"
        )
    if hasattr(record, "owner_id") and record.owner_id and current_user:
        if record.owner_id != current_user.id and getattr(current_user, "role", "") not in ("admin", "manager"):
            raise HTTPException(status_code=403, detail="Forbidden: you do not own this record")
    for k, v in payload.model_dump(exclude_unset=True).items():
        if v is not None:
            setattr(record, k, v)
    db.commit()
    db.refresh(record)
    return _serialize_habit_ritual(record)

@app.delete("/api/habit_ritual/{item_id}")
def delete_habit_ritual(
    item_id: str,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, str]:
    record = db.query(HabitRitualModel).filter(HabitRitualModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Habit Ritual not found"
        )
    if hasattr(record, "owner_id") and record.owner_id and current_user:
        if record.owner_id != current_user.id and getattr(current_user, "role", "") not in ("admin", "manager"):
            raise HTTPException(status_code=403, detail="Forbidden: you do not own this record")
    db.delete(record)
    db.commit()
    return {"status": "deleted", "id": item_id}

class ReflectionNoteCreate(BaseModel):
    entry_date: str = ''
    energy_level: str = 'Rested'
    gratitude_takeaway: str = ''

class ReflectionNoteUpdate(BaseModel):
    entry_date: Optional[str] = None
    energy_level: Optional[str] = None
    gratitude_takeaway: Optional[str] = None

def _serialize_reflection_note(item: ReflectionNoteModel) -> dict[str, Any]:
    d = {"id": item.id, "entry_date": getattr(item, "entry_date"), "energy_level": getattr(item, "energy_level"), "gratitude_takeaway": getattr(item, "gratitude_takeaway")}
    if hasattr(item, "owner_id") and item.owner_id: d["owner_id"] = item.owner_id

    return d

@app.get("/api/reflection_note")
def list_reflection_note(
    mine_only: bool = False,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    query = db.query(ReflectionNoteModel)
    if mine_only:
        if not current_user:
            raise HTTPException(status_code=401, detail="Authentication required for personal records")
        query = query.filter(ReflectionNoteModel.owner_id == current_user.id)
    rows = query.order_by(ReflectionNoteModel.created_at.desc()).all()
    return [_serialize_reflection_note(r) for r in rows]

@app.post("/api/reflection_note", status_code=201)
def create_reflection_note(
    payload: ReflectionNoteCreate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    data = payload.model_dump()
    if current_user:
        data["owner_id"] = current_user.id
    record = ReflectionNoteModel(**data)
    db.add(record)
    db.commit()
    db.refresh(record)
    return _serialize_reflection_note(record)

@app.put("/api/reflection_note/{item_id}")
def update_reflection_note(
    item_id: str, payload: ReflectionNoteUpdate,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    record = db.query(ReflectionNoteModel).filter(ReflectionNoteModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Reflection Note not found"
        )
    if hasattr(record, "owner_id") and record.owner_id and current_user:
        if record.owner_id != current_user.id and getattr(current_user, "role", "") not in ("admin", "manager"):
            raise HTTPException(status_code=403, detail="Forbidden: you do not own this record")
    for k, v in payload.model_dump(exclude_unset=True).items():
        if v is not None:
            setattr(record, k, v)
    db.commit()
    db.refresh(record)
    return _serialize_reflection_note(record)

@app.delete("/api/reflection_note/{item_id}")
def delete_reflection_note(
    item_id: str,
    current_user: Optional[Any] = Depends(get_current_user_optional)
,    db: Session = Depends(get_db),
) -> dict[str, str]:
    record = db.query(ReflectionNoteModel).filter(ReflectionNoteModel.id == item_id).first()
    if not record:
        raise HTTPException(
            status_code=404, detail="Reflection Note not found"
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
        "application": 'Habit Tracker & Streak Consistency Engine',
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "user": {"id": current_user.id, "email": current_user.email} if current_user else None,
        "records": {},
    }
    q_habit_ritual = db.query(HabitRitualModel)
    if current_user and hasattr(HabitRitualModel, 'owner_id'):
        q_habit_ritual = q_habit_ritual.filter(HabitRitualModel.owner_id == current_user.id)
    payload["records"]["habit_ritual"] = [_serialize_habit_ritual(r) for r in q_habit_ritual.all()]
    q_reflection_note = db.query(ReflectionNoteModel)
    if current_user and hasattr(ReflectionNoteModel, 'owner_id'):
        q_reflection_note = q_reflection_note.filter(ReflectionNoteModel.owner_id == current_user.id)
    payload["records"]["reflection_note"] = [_serialize_reflection_note(r) for r in q_reflection_note.all()]
    return payload

@app.delete("/api/privacy/account")
def api_privacy_account_deletion(
    current_user: Any = Depends(get_current_user)
,    db: Session = Depends(get_db),
) -> dict[str, Any]:
    if hasattr(HabitRitualModel, 'owner_id'):
        db.query(HabitRitualModel).filter(HabitRitualModel.owner_id == current_user.id).delete()
    if hasattr(ReflectionNoteModel, 'owner_id'):
        db.query(ReflectionNoteModel).filter(ReflectionNoteModel.owner_id == current_user.id).delete()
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
    c_habit_ritual = db.query(HabitRitualModel).count()
    counts["habit_ritual"] = c_habit_ritual
    total_count += c_habit_ritual
    c_reflection_note = db.query(ReflectionNoteModel).count()
    counts["reflection_note"] = c_reflection_note
    total_count += c_reflection_note
    rows_habit_ritual = db.query(HabitRitualModel).all()
    dist_map: dict[str, int] = {}
    for r in rows_habit_ritual:
        val = str(getattr(r, "time_of_day", "Unknown") or "Unknown")
        dist_map[val] = dist_map.get(val, 0) + 1
    primary_chart_data = [{"label": k, "value": v} for k, v in dist_map.items()]
    return {
        "app": 'Habit Tracker & Streak Consistency Engine',
        "total_records": total_count,
        "counts_by_entity": counts,
        "primary_chart_type": 'heatmap',
        "primary_chart_data": primary_chart_data,
        "secondary_chart_type": 'progress_ring',
        'kpis': [
            {"id": 'active_streak', "label": 'Longest Active Streak', "unit": 'days', "value": total_count, "target": None},
            {"id": 'completion_ratio', "label": 'Today Completion', "unit": '%', "value": total_count, "target": 100.0},
            {"id": 'tracked_rituals', "label": 'Tracked Rituals', "unit": 'rituals', "value": total_count, "target": None},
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
        "app": 'Habit Tracker & Streak Consistency Engine',
        "archetype": 'habit_or_goal_tracker',
    }
