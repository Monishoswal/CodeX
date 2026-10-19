# Supermarket App Automation & Verification Pipeline

> Specialized dashboard tracking, operational records, and visual status metrics

## Product & Domain Summary
- **Product Kind**: Supermarket Dashboard Management Workspace
- **Archetype**: `generic_crud`
- **Primary Object**: `dashboard`
- **Target Audience**: Specialized practitioners and operations coordinators (Everyday workstation operations and tracking)
- **Navigation Pattern**: `sidebar`
- **Home Page**: `dashboard-dashboard` (`stat_tiles_with_charts`)

## Design Direction (`ledger_precision`)
- **Color Mode**: `light` | **Primary**: `#1E293B` | **Surface**: `#F8FAFC`
- **Typography**: Heading `IBM Plex Sans` · Body `IBM Plex Sans` · Mono `IBM Plex Mono`
- **Shape & Density**: Radius `soft` · Density `comfortable`
- **Rationale**: Clean modern design direction customized for dashboard operations.

## Domain Entities
- **Dashboards** (`dashboard`): `title` (string), `status` (enum), `priority` (enum), `metric_score` (integer)
- **Dashboard Logs** (`dashboard_log`): `note` (string), `logged_on` (date), `dashboard_id` (string)

## Application Screens
- **Dashboard Overview & KPIs** (`/dashboard-dashboard`) — Layout: `stat_tiles_with_charts`
- **Dashboard Table Directory** (`/dashboard-directory`) — Layout: `data_table_with_filters`

## API Endpoints
- `GET /api/dashboard`
- `POST /api/dashboard`
- `PUT /api/dashboard/{item_id}`
- `DELETE /api/dashboard/{item_id}`
- `GET /api/dashboard_log`
- `POST /api/dashboard_log`
- `PUT /api/dashboard_log/{item_id}`
- `DELETE /api/dashboard_log/{item_id}`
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
- `DashboardModel`
- `DashboardLogModel`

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
