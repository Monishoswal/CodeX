# Dental Clinic Manager

> Calm, efficient practice management for modern dental clinics.

## Product & Domain Summary
- **Product Kind**: Dental Clinic Practice Management System
- **Archetype**: `booking_scheduler`
- **Primary Object**: `Appointment`
- **Target Audience**: Dental receptionists and office managers (Busy front desk, high-traffic environment, frequent phone interruptions)
- **Navigation Pattern**: `sidebar`
- **Home Page**: `daily_schedule` (`calendar_week_agenda`)

## Design Direction (`clinical_clean`)
- **Color Mode**: `light` | **Primary**: `#86198F` | **Surface**: `#F9FBFC`
- **Typography**: Heading `Public Sans` · Body `Public Sans` · Mono `IBM Plex Mono`
- **Shape & Density**: Radius `soft` · Density `comfortable`
- **Rationale**: High-legibility Public Sans typography, cool hygienic surfaces, and calm plum-orchid clinical badges give triage nurses instant clarity across exam rooms.

## Domain Entities
- **Appointments** (`appointment`): `patient_name` (string), `start_time` (datetime), `duration_minutes` (integer), `status` (enum)
- **Patients** (`patient`): `full_name` (string), `email` (email), `phone` (string)
- **Invoices** (`invoice`): `amount` (currency), `payment_status` (enum)

## Application Screens
- **Daily Schedule** (`/schedule`) — Layout: `calendar_week_agenda`
- **Billing Center** (`/billing`) — Layout: `data_table_with_filters`

## API Endpoints
- `GET /api/appointment`
- `POST /api/appointment`
- `PUT /api/appointment/{item_id}`
- `DELETE /api/appointment/{item_id}`
- `GET /api/patient`
- `POST /api/patient`
- `PUT /api/patient/{item_id}`
- `DELETE /api/patient/{item_id}`
- `GET /api/invoice`
- `POST /api/invoice`
- `PUT /api/invoice/{item_id}`
- `DELETE /api/invoice/{item_id}`
- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/auth/logout`
- `GET /api/auth/me`
- `POST /api/auth/reset-password`
- `GET /api/auth/status`
- `GET /api/privacy/export`
- `DELETE /api/privacy/account`
- `GET /api/security/threat-model`
- `GET /api/analytics/summary`
- `POST /api/seed`
- `GET /api/health`

## SQLAlchemy Models
- `AppointmentModel`
- `PatientModel`
- `InvoiceModel`

## Local Execution

### 1. Instant Standalone UI
Open `standalone_app.html` directly in any browser (zero external CDN dependencies).

### 2. Backend API (`FastAPI` + `SQLite`)
```bash
cd backend
pip install -r requirements.txt
python seed.py
uvicorn main:app --reload --port 8000
```

### 3. React + Vite Frontend
```bash
cd frontend
npm install
npm run dev
```
