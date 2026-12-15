"""Optional sample seed data loader for DescribePipeline Pro."""

import json
from sqlalchemy.orm import Session
from database import Base, SessionLocal, engine
from models import PipelineModel, PipelineLogModel, UserModel
from auth import hash_password

SAMPLE_SEED_DATA = json.loads(r'''{
  "pipeline": [
    {
      "id": "pipeline-01",
      "title": "Initial Pipeline Project Alpha",
      "status": "Active",
      "priority": "High",
      "metric_score": 45
    },
    {
      "id": "pipeline-02",
      "title": "Secondary Pipeline Beta Review",
      "status": "In Progress",
      "priority": "Normal",
      "metric_score": 30
    }
  ],
  "pipeline_log": [
    {
      "id": "log-01",
      "note": "Initial operational milestone completed with zero validation warnings.",
      "logged_on": "2026-10-12",
      "pipeline_id": "pipeline-01"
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

    records_pipeline = SAMPLE_SEED_DATA.get("pipeline", [])
    existing_pipeline = db.query(PipelineModel).count()
    count_pipeline = 0
    if existing_pipeline == 0:
        for row in records_pipeline:
            allowed = ['title', 'status', 'priority', 'metric_score']
            payload = {k: v for k, v in row.items() if k in allowed or k == 'id'}
            if 'owner_id' not in payload:
                payload['owner_id'] = 'usr-member'
            db.add(PipelineModel(**payload))
            count_pipeline += 1
    inserted["pipeline"] = count_pipeline
    records_pipeline_log = SAMPLE_SEED_DATA.get("pipeline_log", [])
    existing_pipeline_log = db.query(PipelineLogModel).count()
    count_pipeline_log = 0
    if existing_pipeline_log == 0:
        for row in records_pipeline_log:
            allowed = ['note', 'logged_on', 'pipeline_id']
            payload = {k: v for k, v in row.items() if k in allowed or k == 'id'}
            if 'owner_id' not in payload:
                payload['owner_id'] = 'usr-member'
            db.add(PipelineLogModel(**payload))
            count_pipeline_log += 1
    inserted["pipeline_log"] = count_pipeline_log
    db.commit()
    return inserted


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        result = seed_database(session)
        print("Seeded sample records:", result)
