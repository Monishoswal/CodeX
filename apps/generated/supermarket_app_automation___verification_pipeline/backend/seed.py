"""Optional sample seed data loader for Supermarket App Automation & Verification Pipeline."""

import json
from sqlalchemy.orm import Session
from database import Base, SessionLocal, engine
from models import DashboardModel, DashboardLogModel, UserModel
from auth import hash_password

SAMPLE_SEED_DATA = json.loads(r'''{
  "dashboard": [
    {
      "id": "dashboard-01",
      "title": "Initial Dashboard Project Alpha",
      "status": "Active",
      "priority": "High",
      "metric_score": 45
    },
    {
      "id": "dashboard-02",
      "title": "Secondary Dashboard Beta Review",
      "status": "In Progress",
      "priority": "Normal",
      "metric_score": 30
    }
  ],
  "dashboard_log": [
    {
      "id": "log-01",
      "note": "Initial operational milestone completed with zero validation warnings.",
      "logged_on": "2026-10-12",
      "dashboard_id": "dashboard-01"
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

    records_dashboard = SAMPLE_SEED_DATA.get("dashboard", [])
    existing_dashboard = db.query(DashboardModel).count()
    count_dashboard = 0
    if existing_dashboard == 0:
        for row in records_dashboard:
            allowed = ['title', 'status', 'priority', 'metric_score']
            payload = {k: v for k, v in row.items() if k in allowed or k == 'id'}
            if 'owner_id' not in payload:
                payload['owner_id'] = 'usr-member'
            db.add(DashboardModel(**payload))
            count_dashboard += 1
    inserted["dashboard"] = count_dashboard
    records_dashboard_log = SAMPLE_SEED_DATA.get("dashboard_log", [])
    existing_dashboard_log = db.query(DashboardLogModel).count()
    count_dashboard_log = 0
    if existing_dashboard_log == 0:
        for row in records_dashboard_log:
            allowed = ['note', 'logged_on', 'dashboard_id']
            payload = {k: v for k, v in row.items() if k in allowed or k == 'id'}
            if 'owner_id' not in payload:
                payload['owner_id'] = 'usr-member'
            db.add(DashboardLogModel(**payload))
            count_dashboard_log += 1
    inserted["dashboard_log"] = count_dashboard_log
    db.commit()
    return inserted


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        result = seed_database(session)
        print("Seeded sample records:", result)
