# Shift Attendance & Payroll Hours Pipeline

> Specialized hours tracking, operational records, and visual status metrics

## Product & Domain Summary
- **Product Kind**: Shift Hours Management Workspace
- **Archetype**: `generic_crud`
- **Primary Object**: `hours`
- **Target Audience**: Specialized practitioners and operations coordinators (Everyday workstation operations and tracking)
- **Navigation Pattern**: `sidebar`
- **Home Page**: `hours-dashboard` (`stat_tiles_with_charts`)

## Design Direction (`console_dark`)
- **Color Mode**: `dark` | **Primary**: `#334155` | **Surface**: `#0B0F17`
- **Typography**: Heading `Space Grotesk` · Body `Inter` · Mono `JetBrains Mono`
- **Shape & Density**: Radius `sharp` · Density `compact`
- **Rationale**: Dark slate aesthetic for dense operational monitoring.

## Domain Entities
- **Hourss** (`hours`): `title` (string), `status` (enum), `priority` (enum), `metric_score` (integer)
- **Hours Logs** (`hours_log`): `note` (string), `logged_on` (date), `hours_id` (string)

## Application Screens
- **Hours Overview & KPIs** (`/hours-dashboard`) — Layout: `stat_tiles_with_charts`
- **Hours Table Directory** (`/hours-directory`) — Layout: `data_table_with_filters`

## API Endpoints
- `GET /api/hours`
- `POST /api/hours`
- `PUT /api/hours/{item_id}`
- `DELETE /api/hours/{item_id}`
- `GET /api/hours_log`
- `POST /api/hours_log`
- `PUT /api/hours_log/{item_id}`
- `DELETE /api/hours_log/{item_id}`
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
- `HoursModel`
- `HoursLogModel`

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
