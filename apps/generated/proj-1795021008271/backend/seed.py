"""Optional sample seed data loader for Jewellery Shop Develop Software Solution Automation & Verification Pipeline."""

import json
from sqlalchemy.orm import Session
from database import Base, SessionLocal, engine
from models import PieceModel, PieceLogModel, UserModel
from auth import hash_password

SAMPLE_SEED_DATA = json.loads(r'''{
  "piece": [
    {
      "id": "piece-01",
      "title": "18K Gold Solitaire Diamond Ring (1.25 ct)",
      "status": "In Showcase",
      "priority": "High",
      "metric_value": 4850
    },
    {
      "id": "piece-02",
      "title": "Platinum Emerald Cut Tennis Bracelet",
      "status": "In Vault",
      "priority": "High",
      "metric_value": 8200
    },
    {
      "id": "piece-03",
      "title": "Rose Gold Pav\u00e9 Diamond Pendant",
      "status": "In Showcase",
      "priority": "Normal",
      "metric_value": 2450
    },
    {
      "id": "piece-04",
      "title": "Vintage Sapphire & Diamond Halo Ring",
      "status": "Reserved",
      "priority": "Normal",
      "metric_value": 6300
    },
    {
      "id": "piece-05",
      "title": "24K Solid Gold Cuban Link Chain (48.5g)",
      "status": "In Showcase",
      "priority": "High",
      "metric_value": 3950
    },
    {
      "id": "piece-06",
      "title": "Tahitian South Sea Pearl Drop Earrings",
      "status": "Low Stock",
      "priority": "Normal",
      "metric_value": 1850
    }
  ],
  "piece_log": [
    {
      "id": "log-01",
      "note": "GIA gemological certification verified for 1.25ct Solitaire Diamond Ring.",
      "logged_on": "2026-10-18",
      "piece_id": "piece-01"
    },
    {
      "id": "log-02",
      "note": "Biometric vault transfer audit completed for Platinum Tennis Bracelet.",
      "logged_on": "2026-10-19",
      "piece_id": "piece-02"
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

    records_piece = SAMPLE_SEED_DATA.get("piece", [])
    existing_piece = db.query(PieceModel).count()
    count_piece = 0
    if existing_piece == 0:
        for row in records_piece:
            allowed = ['title', 'status', 'priority', 'metric_value']
            payload = {k: v for k, v in row.items() if k in allowed or k == 'id'}
            if 'owner_id' not in payload:
                payload['owner_id'] = 'usr-member'
            db.add(PieceModel(**payload))
            count_piece += 1
    inserted["piece"] = count_piece
    records_piece_log = SAMPLE_SEED_DATA.get("piece_log", [])
    existing_piece_log = db.query(PieceLogModel).count()
    count_piece_log = 0
    if existing_piece_log == 0:
        for row in records_piece_log:
            allowed = ['note', 'logged_on', 'piece_id']
            payload = {k: v for k, v in row.items() if k in allowed or k == 'id'}
            if 'owner_id' not in payload:
                payload['owner_id'] = 'usr-member'
            db.add(PieceLogModel(**payload))
            count_piece_log += 1
    inserted["piece_log"] = count_piece_log
    db.commit()
    return inserted


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        result = seed_database(session)
        print("Seeded sample records:", result)
