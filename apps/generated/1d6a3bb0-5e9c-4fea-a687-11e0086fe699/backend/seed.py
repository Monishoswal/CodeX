"""Optional sample seed data loader for Jeweellery Software Develop Jewellery Software Automation & Verification Pipeline."""

import json
from sqlalchemy.orm import Session
from database import Base, SessionLocal, engine
from models import RecordModel, RecordLogModel, UserModel
from auth import hash_password

SAMPLE_SEED_DATA = json.loads(r'''{
  "record": [
    {
      "id": "record-01",
      "title": "Record Alpha Spec",
      "status": "Active",
      "priority": "High",
      "metric_value": 75
    },
    {
      "id": "record-02",
      "title": "Record Beta Unit",
      "status": "In Progress",
      "priority": "Normal",
      "metric_value": 45
    },
    {
      "id": "record-03",
      "title": "Record Production Record",
      "status": "Verified",
      "priority": "High",
      "metric_value": 110
    },
    {
      "id": "record-04",
      "title": "Record Legacy Archive",
      "status": "Archived",
      "priority": "Low",
      "metric_value": 20
    }
  ],
  "record_log": [
    {
      "id": "log-01",
      "note": "Initial record verification completed with zero warnings.",
      "logged_on": "2026-10-18",
      "record_id": "record-01"
    },
    {
      "id": "log-02",
      "note": "Telemetry metric updated to nominal threshold.",
      "logged_on": "2026-10-19",
      "record_id": "record-02"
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

    records_record = SAMPLE_SEED_DATA.get("record", [])
    existing_record = db.query(RecordModel).count()
    count_record = 0
    if existing_record == 0:
        for row in records_record:
            allowed = ['title', 'status', 'priority', 'metric_value']
            payload = {k: v for k, v in row.items() if k in allowed or k == 'id'}
            if 'owner_id' not in payload:
                payload['owner_id'] = 'usr-member'
            db.add(RecordModel(**payload))
            count_record += 1
    inserted["record"] = count_record
    records_record_log = SAMPLE_SEED_DATA.get("record_log", [])
    existing_record_log = db.query(RecordLogModel).count()
    count_record_log = 0
    if existing_record_log == 0:
        for row in records_record_log:
            allowed = ['note', 'logged_on', 'record_id']
            payload = {k: v for k, v in row.items() if k in allowed or k == 'id'}
            if 'owner_id' not in payload:
                payload['owner_id'] = 'usr-member'
            db.add(RecordLogModel(**payload))
            count_record_log += 1
    inserted["record_log"] = count_record_log
    db.commit()
    return inserted


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        result = seed_database(session)
        print("Seeded sample records:", result)
