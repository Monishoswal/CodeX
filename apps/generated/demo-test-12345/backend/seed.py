"""Optional sample seed data loader for Real-time Solar Panel Energy Output Monitor with Battery Degradation Alerts."""

import json
from sqlalchemy.orm import Session
from database import Base, SessionLocal, engine
from models import SolarModel, SolarLogModel, UserModel
from auth import hash_password

SAMPLE_SEED_DATA = json.loads(r'''{
  "solar": [
    {
      "id": "solar-01",
      "title": "Solar Alpha Spec",
      "status": "Active",
      "priority": "High",
      "metric_value": 75
    },
    {
      "id": "solar-02",
      "title": "Solar Beta Unit",
      "status": "In Progress",
      "priority": "Normal",
      "metric_value": 45
    },
    {
      "id": "solar-03",
      "title": "Solar Production Record",
      "status": "Verified",
      "priority": "High",
      "metric_value": 110
    },
    {
      "id": "solar-04",
      "title": "Solar Legacy Archive",
      "status": "Archived",
      "priority": "Low",
      "metric_value": 20
    }
  ],
  "solar_log": [
    {
      "id": "log-01",
      "note": "Initial solar verification completed with zero warnings.",
      "logged_on": "2026-10-18",
      "solar_id": "solar-01"
    },
    {
      "id": "log-02",
      "note": "Telemetry metric updated to nominal threshold.",
      "logged_on": "2026-10-19",
      "solar_id": "solar-02"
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

    records_solar = SAMPLE_SEED_DATA.get("solar", [])
    existing_solar = db.query(SolarModel).count()
    count_solar = 0
    if existing_solar == 0:
        for row in records_solar:
            allowed = ['title', 'status', 'priority', 'metric_value']
            payload = {k: v for k, v in row.items() if k in allowed or k == 'id'}
            if 'owner_id' not in payload:
                payload['owner_id'] = 'usr-member'
            db.add(SolarModel(**payload))
            count_solar += 1
    inserted["solar"] = count_solar
    records_solar_log = SAMPLE_SEED_DATA.get("solar_log", [])
    existing_solar_log = db.query(SolarLogModel).count()
    count_solar_log = 0
    if existing_solar_log == 0:
        for row in records_solar_log:
            allowed = ['note', 'logged_on', 'solar_id']
            payload = {k: v for k, v in row.items() if k in allowed or k == 'id'}
            if 'owner_id' not in payload:
                payload['owner_id'] = 'usr-member'
            db.add(SolarLogModel(**payload))
            count_solar_log += 1
    inserted["solar_log"] = count_solar_log
    db.commit()
    return inserted


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        result = seed_database(session)
        print("Seeded sample records:", result)
