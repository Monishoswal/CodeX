"""Optional sample seed data loader for Shift Attendance & Payroll Hours Pipeline."""

import json
from sqlalchemy.orm import Session
from database import Base, SessionLocal, engine
from models import HoursModel, HoursLogModel, UserModel
from auth import hash_password

SAMPLE_SEED_DATA = json.loads(r'''{
  "hours": [
    {
      "id": "hours-01",
      "title": "Initial Hours Project Alpha",
      "status": "Active",
      "priority": "High",
      "metric_score": 45
    },
    {
      "id": "hours-02",
      "title": "Secondary Hours Beta Review",
      "status": "In Progress",
      "priority": "Normal",
      "metric_score": 30
    }
  ],
  "hours_log": [
    {
      "id": "log-01",
      "note": "Initial operational milestone completed with zero validation warnings.",
      "logged_on": "2026-10-12",
      "hours_id": "hours-01"
    }
  ]
}''')


def seed_database(db: Session) -> dict[str, int]:
    """Inserts domain sample records if tables are currently empty."""
    inserted: dict[str, int] = {}
    if db.query(UserModel).count() == 0:
        admin_u = UserModel(
            id="usr-admin",
            email="admin@workspace.example",
            password_hash=hash_password("Password123!"),
            display_name="Admin Director",
            role="admin",
        )
        member_u = UserModel(
            id="usr-member",
            email="member@workspace.example",
            password_hash=hash_password("Password123!"),
            display_name="Active Member",
            role="member",
        )
        db.add_all([admin_u, member_u])
        db.commit()
        inserted["users"] = 2

    records_hours = SAMPLE_SEED_DATA.get("hours", [])
    existing_hours = db.query(HoursModel).count()
    count_hours = 0
    if existing_hours == 0:
        for row in records_hours:
            allowed = ['title', 'status', 'priority', 'metric_score']
            payload = {k: v for k, v in row.items() if k in allowed or k == 'id'}
            if 'owner_id' not in payload:
                payload['owner_id'] = 'usr-member'
            db.add(HoursModel(**payload))
            count_hours += 1
    inserted["hours"] = count_hours
    records_hours_log = SAMPLE_SEED_DATA.get("hours_log", [])
    existing_hours_log = db.query(HoursLogModel).count()
    count_hours_log = 0
    if existing_hours_log == 0:
        for row in records_hours_log:
            allowed = ['note', 'logged_on', 'hours_id']
            payload = {k: v for k, v in row.items() if k in allowed or k == 'id'}
            if 'owner_id' not in payload:
                payload['owner_id'] = 'usr-member'
            db.add(HoursLogModel(**payload))
            count_hours_log += 1
    inserted["hours_log"] = count_hours_log
    db.commit()
    return inserted


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        result = seed_database(session)
        print("Seeded sample records:", result)
