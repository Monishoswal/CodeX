"""Optional sample seed data loader for Habit Tracker & Streak Consistency Engine."""

import json
from sqlalchemy.orm import Session
from database import Base, SessionLocal, engine
from models import FitnessModel, FitnessLogModel, UserModel
from auth import hash_password

SAMPLE_SEED_DATA = json.loads(r'''{
  "fitness": [
    {
      "id": "fitness-01",
      "title": "Fitness Alpha Spec",
      "status": "Active",
      "priority": "High",
      "metric_value": 75
    },
    {
      "id": "fitness-02",
      "title": "Fitness Beta Unit",
      "status": "In Progress",
      "priority": "Normal",
      "metric_value": 45
    },
    {
      "id": "fitness-03",
      "title": "Fitness Production Record",
      "status": "Verified",
      "priority": "High",
      "metric_value": 110
    },
    {
      "id": "fitness-04",
      "title": "Fitness Legacy Archive",
      "status": "Archived",
      "priority": "Low",
      "metric_value": 20
    }
  ],
  "fitness_log": [
    {
      "id": "log-01",
      "note": "Initial fitness verification completed with zero warnings.",
      "logged_on": "2026-10-18",
      "fitness_id": "fitness-01"
    },
    {
      "id": "log-02",
      "note": "Telemetry metric updated to nominal threshold.",
      "logged_on": "2026-10-19",
      "fitness_id": "fitness-02"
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

    records_fitness = SAMPLE_SEED_DATA.get("fitness", [])
    existing_fitness = db.query(FitnessModel).count()
    count_fitness = 0
    if existing_fitness == 0:
        for row in records_fitness:
            allowed = ['title', 'status', 'priority', 'metric_value']
            payload = {k: v for k, v in row.items() if k in allowed or k == 'id'}
            if 'owner_id' not in payload:
                payload['owner_id'] = 'usr-member'
            db.add(FitnessModel(**payload))
            count_fitness += 1
    inserted["fitness"] = count_fitness
    records_fitness_log = SAMPLE_SEED_DATA.get("fitness_log", [])
    existing_fitness_log = db.query(FitnessLogModel).count()
    count_fitness_log = 0
    if existing_fitness_log == 0:
        for row in records_fitness_log:
            allowed = ['note', 'logged_on', 'fitness_id']
            payload = {k: v for k, v in row.items() if k in allowed or k == 'id'}
            if 'owner_id' not in payload:
                payload['owner_id'] = 'usr-member'
            db.add(FitnessLogModel(**payload))
            count_fitness_log += 1
    inserted["fitness_log"] = count_fitness_log
    db.commit()
    return inserted


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        result = seed_database(session)
        print("Seeded sample records:", result)
