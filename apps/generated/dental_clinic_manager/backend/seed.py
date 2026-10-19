"""Optional sample seed data loader for Dental Clinic Manager."""

import json
from sqlalchemy.orm import Session
from database import Base, SessionLocal, engine
from models import AppointmentModel, PatientModel, InvoiceModel, UserModel
from auth import hash_password

SAMPLE_SEED_DATA = json.loads(r'''{
  "patient_visit": [
    {
      "id": "vis-101",
      "patient_full_name": "Arthur Pendelton",
      "appointment_slot": "09:15 AM",
      "attending_clinician": "Dr. Henrik Lindqvist (Cardiology)",
      "visit_stage": "With Physician",
      "chief_complaint": "Quarterly hypertension follow-up & ECG review"
    },
    {
      "id": "vis-102",
      "patient_full_name": "Nadia Al-Mansoor",
      "appointment_slot": "09:30 AM",
      "attending_clinician": "Dr. Amara Okafor (Internal Med)",
      "visit_stage": "Vitals & Triage (Room B)",
      "chief_complaint": "Persistent seasonal cough and spirometry check"
    },
    {
      "id": "vis-103",
      "patient_full_name": "Lucas Meyer",
      "appointment_slot": "09:45 AM",
      "attending_clinician": "NP Sofia Reyes (Primary Care)",
      "visit_stage": "Checked In - Waiting",
      "chief_complaint": "Annual preventive wellness lab review"
    }
  ],
  "exam_room": [
    {
      "id": "rm-1",
      "room_code": "Exam Suite N-204",
      "wing_floor": "Cardio Diagnostics",
      "sanitation_state": "Occupied"
    },
    {
      "id": "rm-2",
      "room_code": "Exam Suite N-108",
      "wing_floor": "North Primary Wing",
      "sanitation_state": "Ready for Patient"
    }
  ],
  "appointment": [
    {
      "id": "appointment_1",
      "patient_name": "Patient Name #1",
      "start_time": "2026-10-11T09:30:00Z",
      "duration_minutes": 15,
      "status": "Active"
    },
    {
      "id": "appointment_2",
      "patient_name": "Patient Name #2",
      "start_time": "2026-10-12T09:30:00Z",
      "duration_minutes": 30,
      "status": "Pending"
    },
    {
      "id": "appointment_3",
      "patient_name": "Patient Name #3",
      "start_time": "2026-10-13T09:30:00Z",
      "duration_minutes": 45,
      "status": "Completed"
    },
    {
      "id": "appointment_4",
      "patient_name": "Patient Name #4",
      "start_time": "2026-10-14T09:30:00Z",
      "duration_minutes": 60,
      "status": "Review"
    }
  ],
  "patient": [
    {
      "id": "patient_1",
      "full_name": "Full Name #1",
      "email": "user1@dentistflow.com",
      "phone": "Phone #1"
    },
    {
      "id": "patient_2",
      "full_name": "Full Name #2",
      "email": "user2@dentistflow.com",
      "phone": "Phone #2"
    },
    {
      "id": "patient_3",
      "full_name": "Full Name #3",
      "email": "user3@dentistflow.com",
      "phone": "Phone #3"
    },
    {
      "id": "patient_4",
      "full_name": "Full Name #4",
      "email": "user4@dentistflow.com",
      "phone": "Phone #4"
    }
  ],
  "invoice": [
    {
      "id": "invoice_1",
      "amount": "Total Amount #1",
      "payment_status": "Active"
    },
    {
      "id": "invoice_2",
      "amount": "Total Amount #2",
      "payment_status": "Pending"
    },
    {
      "id": "invoice_3",
      "amount": "Total Amount #3",
      "payment_status": "Completed"
    },
    {
      "id": "invoice_4",
      "amount": "Total Amount #4",
      "payment_status": "Review"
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

    records_appointment = SAMPLE_SEED_DATA.get("appointment", [])
    existing_appointment = db.query(AppointmentModel).count()
    count_appointment = 0
    if existing_appointment == 0:
        for row in records_appointment:
            allowed = ['patient_name', 'start_time', 'duration_minutes', 'status']
            payload = {k: v for k, v in row.items() if k in allowed or k == 'id'}
            if 'owner_id' not in payload:
                payload['owner_id'] = 'usr-member'
            db.add(AppointmentModel(**payload))
            count_appointment += 1
    inserted["appointment"] = count_appointment
    records_patient = SAMPLE_SEED_DATA.get("patient", [])
    existing_patient = db.query(PatientModel).count()
    count_patient = 0
    if existing_patient == 0:
        for row in records_patient:
            allowed = ['full_name', 'email', 'phone']
            payload = {k: v for k, v in row.items() if k in allowed or k == 'id'}
            if 'owner_id' not in payload:
                payload['owner_id'] = 'usr-member'
            db.add(PatientModel(**payload))
            count_patient += 1
    inserted["patient"] = count_patient
    records_invoice = SAMPLE_SEED_DATA.get("invoice", [])
    existing_invoice = db.query(InvoiceModel).count()
    count_invoice = 0
    if existing_invoice == 0:
        for row in records_invoice:
            allowed = ['amount', 'payment_status']
            payload = {k: v for k, v in row.items() if k in allowed or k == 'id'}
            if 'owner_id' not in payload:
                payload['owner_id'] = 'usr-member'
            db.add(InvoiceModel(**payload))
            count_invoice += 1
    inserted["invoice"] = count_invoice
    db.commit()
    return inserted


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        result = seed_database(session)
        print("Seeded sample records:", result)
