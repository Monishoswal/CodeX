"""Optional sample seed data loader for Sales CRM."""

import json
from sqlalchemy.orm import Session
from database import Base, SessionLocal, engine
from models import SalesDealModel, DealActivityModel, UserModel
from auth import hash_password

SAMPLE_SEED_DATA = json.loads(r'''{
  "sales_deal": [
    {
      "id": "deal-101",
      "deal_name": "Acme Cloud Infrastructure Migration",
      "account_name": "Acme Industrial Holdings",
      "deal_value": 85000.0,
      "stage": "Proposal Sent",
      "contact_email": "r.chen@acme-holdings.example",
      "close_date": "2026-11-15"
    },
    {
      "id": "deal-102",
      "deal_name": "Globex Security Audit & SOC Platform",
      "account_name": "Globex Systems International",
      "deal_value": 42000.0,
      "stage": "Qualified",
      "contact_email": "s.miller@globex.example",
      "close_date": "2026-11-30"
    },
    {
      "id": "deal-103",
      "deal_name": "Stark Enterprise Telemetry Suite",
      "account_name": "Stark Logistics Group",
      "deal_value": 120000.0,
      "stage": "Contract Review",
      "contact_email": "p.potts@starklogistics.example",
      "close_date": "2026-10-31"
    },
    {
      "id": "deal-104",
      "deal_name": "Initech Automated Billing Integration",
      "account_name": "Initech Software Corp",
      "deal_value": 28000.0,
      "stage": "Prospect",
      "contact_email": "b.gibbons@initech.example",
      "close_date": "2026-12-10"
    }
  ],
  "deal_activity": [
    {
      "id": "act-1",
      "activity_type": "Product Demo",
      "summary": "Demonstrated multi-tenant pipeline controls to VP of Engineering.",
      "deal_id": "deal-101",
      "is_completed": true
    },
    {
      "id": "act-2",
      "activity_type": "Legal Follow-up",
      "summary": "Shared data security compliance pack and redlined SLA terms.",
      "deal_id": "deal-103",
      "is_completed": false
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

    records_sales_deal = SAMPLE_SEED_DATA.get("sales_deal", [])
    existing_sales_deal = db.query(SalesDealModel).count()
    count_sales_deal = 0
    if existing_sales_deal == 0:
        for row in records_sales_deal:
            allowed = ['deal_name', 'account_name', 'deal_value', 'stage', 'contact_email', 'close_date']
            payload = {k: v for k, v in row.items() if k in allowed or k == 'id'}
            if 'owner_id' not in payload:
                payload['owner_id'] = 'usr-member'
            db.add(SalesDealModel(**payload))
            count_sales_deal += 1
    inserted["sales_deal"] = count_sales_deal
    records_deal_activity = SAMPLE_SEED_DATA.get("deal_activity", [])
    existing_deal_activity = db.query(DealActivityModel).count()
    count_deal_activity = 0
    if existing_deal_activity == 0:
        for row in records_deal_activity:
            allowed = ['activity_type', 'summary', 'deal_id', 'is_completed']
            payload = {k: v for k, v in row.items() if k in allowed or k == 'id'}
            if 'owner_id' not in payload:
                payload['owner_id'] = 'usr-member'
            db.add(DealActivityModel(**payload))
            count_deal_activity += 1
    inserted["deal_activity"] = count_deal_activity
    db.commit()
    return inserted


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        result = seed_database(session)
        print("Seeded sample records:", result)
