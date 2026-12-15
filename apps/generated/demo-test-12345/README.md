# Real-time Solar Panel Energy Output Monitor with Battery Degradation Alerts

> Dedicated solar management, live operational records, and visual status metrics

## Product & Domain Summary
- **Product Kind**: Realtime Solar Workspace
- **Archetype**: `ops_monitoring`
- **Primary Object**: `solar`
- **Target Audience**: Specialized practitioners and operations leads (Everyday workstation operations, monitoring, and tracking)
- **Navigation Pattern**: `sidebar`
- **Home Page**: `solar-dashboard` (`stat_tiles_with_charts`)

## Design Direction (`console_dark`)
- **Color Mode**: `dark` | **Primary**: `#22D3EE` | **Surface**: `#0B0F17`
- **Typography**: Heading `Space Grotesk` · Body `Inter` · Mono `JetBrains Mono`
- **Shape & Density**: Radius `round` · Density `comfortable`
- **Rationale**: Domain-authentic console_dark direction calibrated for solar operations.

## Domain Entities
- **Solars** (`solar`): `title` (string), `status` (enum), `priority` (enum), `metric_value` (integer)
- **Solar Logs** (`solar_log`): `note` (string), `logged_on` (date), `solar_id` (string)

## Application Screens
- **Solar Overview & KPIs** (`/solar-dashboard`) — Layout: `stat_tiles_with_charts`
- **Solar Directory Table** (`/solar-directory`) — Layout: `data_table_with_filters`

## API Endpoints
- `GET /api/solar`
- `POST /api/solar`
- `PUT /api/solar/{item_id}`
- `DELETE /api/solar/{item_id}`
- `GET /api/solar_log`
- `POST /api/solar_log`
- `PUT /api/solar_log/{item_id}`
- `DELETE /api/solar_log/{item_id}`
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
- `SolarModel`
- `SolarLogModel`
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
