# Jeweellery Software Develop Jewellery Software Automation & Verification Pipeline

> Dedicated record management, live operational records, and visual status metrics

## Product & Domain Summary
- **Product Kind**: Jeweellery Record Workspace
- **Archetype**: `ops_monitoring`
- **Primary Object**: `record`
- **Target Audience**: Specialized practitioners and operations leads (Everyday workstation operations, monitoring, and tracking)
- **Navigation Pattern**: `sidebar`
- **Home Page**: `record-dashboard` (`stat_tiles_with_charts`)

## Design Direction (`editorial_calm`)
- **Color Mode**: `light` | **Primary**: `#245436` | **Surface**: `#FBF9F5`
- **Typography**: Heading `Fraunces` · Body `Source Sans 3` · Mono `JetBrains Mono`
- **Shape & Density**: Radius `soft` · Density `spacious`
- **Rationale**: Warm paper-like surfaces and editorial serif headings create a calm, restorative atmosphere suited to daily habit rituals and deep learning.

## Domain Entities
- **Records** (`record`): `title` (string), `status` (enum), `priority` (enum), `metric_value` (integer)
- **Record Logs** (`record_log`): `note` (string), `logged_on` (date), `record_id` (string)

## Application Screens
- **Record Overview & KPIs** (`/record-dashboard`) — Layout: `stat_tiles_with_charts`
- **Record Directory Table** (`/record-directory`) — Layout: `data_table_with_filters`

## API Endpoints
- `GET /api/record`
- `POST /api/record`
- `PUT /api/record/{item_id}`
- `DELETE /api/record/{item_id}`
- `GET /api/record_log`
- `POST /api/record_log`
- `PUT /api/record_log/{item_id}`
- `DELETE /api/record_log/{item_id}`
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
- `POST /api/automations/run`

## SQLAlchemy Models
- `RecordModel`
- `RecordLogModel`
- `AutomationExecutionModel`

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
